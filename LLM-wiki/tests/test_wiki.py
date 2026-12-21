import importlib.util
import subprocess
import tempfile
import unittest
from pathlib import Path

spec=importlib.util.spec_from_file_location('wiki',Path(__file__).resolve().parents[1]/'scripts/wiki.py')
w=importlib.util.module_from_spec(spec); spec.loader.exec_module(w)

class WikiTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name)/'work'; self.src=Path(self.tmp.name)/'source'; self.src.mkdir()
        self.git('init','-q'); self.git('config','user.email','test@example.invalid'); self.git('config','user.name','Test')
        (self.src/'a.py').write_text('def login():\n    return True\n'); self.git('add','a.py'); self.git('commit','-qm','fixture'); self.sha=self.git('rev-parse','HEAD').strip()
        w.bootstrap(self.root)
        w.write_json(self.root/'wiki/sources.json',{'sources':[{'id':'S-1','repo':'fixture','commit':self.sha,'path':'a.py'}]})
        self.article=self.root/'wiki/components/auth.md'; self.article.parent.mkdir()
        (self.root/'wiki/index.md').write_text('# Index\n[Auth](components/auth.md)\n')
    def git(self,*args): return subprocess.check_output(['git','-C',str(self.src),*args],text=True)
    def claim(self,status='VERIFIED',cite='S-1:1-2'):
        self.article.write_text(f'# Auth\nObject-ID: auth\n- C-auth-1 | {status} | {cite} | Defines login.\n')
    def test_bootstrap_preserves(self):
        self.claim(); old=self.article.read_bytes(); w.bootstrap(self.root); self.assertEqual(old,self.article.read_bytes())
    def test_discover(self): self.assertEqual(w.discover(self.src,self.sha)['files'][0]['path'],'a.py')
    def test_lint(self): self.claim(); self.assertEqual(w.lint(self.root,self.src)[0],[])
    def test_range(self): self.claim(cite='S-1:1-99'); self.assertTrue(w.lint(self.root,self.src)[0])
    def test_missing_evidence(self): self.claim(cite='-'); self.assertTrue(w.lint(self.root,self.src)[0])
    def test_unknown(self): self.claim('UNKNOWN','-'); self.assertEqual(w.lint(self.root,self.src)[0],[])
    def test_duplicate(self): self.claim(); self.article.write_text(self.article.read_text()+'- C-auth-1 | VERIFIED | S-1:1-2 | Duplicate.\n'); self.assertTrue(w.lint(self.root,self.src)[0])
    def test_broken_link(self): self.claim(); self.article.write_text(self.article.read_text()+'[broken](missing.md)\n'); self.assertTrue(w.lint(self.root,self.src)[0])
    def test_index(self): self.claim(); (self.root/'wiki/index.md').write_text('# Index'); self.assertTrue(w.lint(self.root,self.src)[0])
    def test_publish(self):
        self.claim(); m=w.publish(self.root,'draft-1',self.src); self.assertEqual(m['status'],'DRAFT_READY_FOR_REVIEW'); self.assertEqual(w.publish_check(self.root,'draft-1',self.src),[])
        with self.assertRaises(FileExistsError): w.publish(self.root,'draft-1',self.src)
        self.claim('STALE'); self.assertTrue(w.publish_check(self.root,'draft-1',self.src))
    def test_no_verified(self):
        self.claim('UNKNOWN','-')
        with self.assertRaises(ValueError): w.publish(self.root,'draft-1',self.src)
    def test_tamper(self):
        self.claim(); w.publish(self.root,'draft-1',self.src); p=self.root/'docs/draft-1/components.md'; p.write_text(p.read_text()+'extra'); self.assertTrue(w.publish_check(self.root,'draft-1',self.src))
    def test_impact(self):
        self.claim(); w.publish(self.root,'draft-1',self.src); (self.src/'a.py').write_text('def login():\n    return False\n'); self.git('add','a.py'); self.git('commit','-qm','change'); new=self.git('rev-parse','HEAD').strip(); result=w.impact(self.root,self.src,self.sha,new); self.assertEqual(result['affected_claims'],['C-auth-1']); self.assertEqual(result['affected_documents'],['draft-1/components.md'])
    def test_path_escape(self):
        with self.assertRaises(ValueError): w.inside(self.root,'../other')
    def test_symlink(self):
        (self.root/'wiki/link').symlink_to(self.src,target_is_directory=True)
        with self.assertRaises(ValueError): w.inside(self.root,'wiki/link/a.py')
    def test_committed_not_worktree(self):
        self.claim(); (self.src/'a.py').write_text(''); self.assertEqual(w.lint(self.root,self.src)[0],[])


    def test_educational_missing_outputs(self):
        self.claim();p=w.profile_for('mukoozm');m=w.publish(self.root,'draft-edu',self.src,profile=p)
        self.assertEqual(m['status'],'DRAFT_INCOMPLETE');self.assertIn('overview',m['missing_outputs'])
        self.assertEqual(len(list((self.root/'docs/draft-edu').glob('*.md'))),8)
        self.assertEqual(w.publish_check(self.root,'draft-edu',self.src,profile=p),[])
        self.assertTrue(w.review_check(self.root,'draft-edu',self.src,profile=p))
    def test_mark_stale_and_uncovered(self):
        self.claim();(self.src/'a.py').write_text('def login():\n    return False\n');(self.src/'new.py').write_text('x=1');self.git('add','.');self.git('commit','-qm','change');new=self.git('rev-parse','HEAD').strip()
        result=w.mark_stale(self.root,self.src,self.sha,new);self.assertIn('new.py',result['uncovered_paths']);self.assertIn('| STALE |',self.article.read_text())
    def test_educational_type_validation(self):
        self.claim();self.article.rename(self.root/'wiki/components/old.md');p=self.root/'wiki/decisions/a.md';p.parent.mkdir();p.write_text('# X\nObject-ID: x\n- C-x | VERIFIED | S-1:1-2 | A\n')
        errors,_=w.lint(self.root,self.src,profile=w.profile_for('mukoozm'));self.assertTrue(any('invalid article type' in e for e in errors))
    def test_complete_review_record(self):
        self.claim();profile=w.profile_for('mukoozm')
        for typ,name in w.CATEGORIES.items():
            if name not in profile['required_outputs'] or typ=='components':continue
            p=self.root/'wiki'/typ/'a.md';p.parent.mkdir();p.write_text(f'# X\nObject-ID: {typ}\n- C-{typ} | VERIFIED | S-1:1-2 | Defines login.\n');index=self.root/'wiki/index.md';index.write_text(index.read_text()+f'\n[X]({typ}/a.md)\n')
        m=w.publish(self.root,'draft-full',self.src,profile=profile);self.assertEqual(m['missing_outputs'],[]);self.assertEqual(m['missing_artifacts'],['component-diagram.puml']);self.assertTrue(w.review_check(self.root,'draft-full',self.src,profile=profile))
        (self.root/'docs/draft-full/component-diagram.puml').write_text("@startuml\n' C-auth-1\ncomponent Auth\n@enduml\n")
        m=w.manifest(self.root,'draft-full',self.src,profile=profile);self.assertEqual(m['missing_artifacts'],[])
        report={'author':'student','reviewer':'teacher','snapshot':m['snapshot'],'files':m['files'],'verdict':'PASS','checked_claims':[c for f in m['files'] for c in f['claims']],'notes':'Synthetic record, not real semantic review.'}
        w.write_json(self.root/'reports/review-draft-full.json',report);self.assertEqual(w.review_check(self.root,'draft-full',self.src,profile=profile),[]);report['reviewer']='student';w.write_json(self.root/'reports/review-draft-full.json',report);self.assertTrue(w.review_check(self.root,'draft-full',self.src,profile=profile))

if __name__=='__main__': unittest.main()
