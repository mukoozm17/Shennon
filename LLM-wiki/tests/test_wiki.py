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
    def test_register_source(self):
        entry = w.register_source(self.root, self.src, 'fixture', 'a.py', 'HEAD')
        self.assertEqual(entry['id'], 'S-1')
        self.assertEqual(entry['commit'], self.sha)
        self.assertEqual(w.register_source(self.root, self.src, 'fixture', 'a.py'), entry)
        with self.assertRaises((ValueError, subprocess.SubprocessError)):
            w.register_source(self.root, self.src, 'fixture', 'missing.py')
        self.assertEqual(len(w.registry(self.root)), 1)

    def test_revision_expressions(self):
        self.assertEqual(w.commit_sha(self.src, 'HEAD'), self.sha)
        self.assertEqual(w.discover(self.src, 'HEAD')['commit'], self.sha)
        with self.assertRaises(ValueError):
            w.commit_sha(self.src, '--help')

    def test_links_and_anchors(self):
        self.claim()
        index = self.root/'wiki/index.md'
        index.write_text(index.read_text() + '\n## Привет мир\n## Привет мир\n<a id="custom"></a>\n[ok](#%D0%BF%D1%80%D0%B8%D0%B2%D0%B5%D1%82-%D0%BC%D0%B8%D1%80-1)\n[ok](#custom)\n')
        self.assertEqual(w.lint(self.root,self.src)[0], [])
        index.write_text(index.read_text() + '[bad](#missing)\n')
        self.assertTrue(any('broken anchor' in e for e in w.lint(self.root,self.src)[0]))

    def test_empty_coverage_is_incomplete(self):
        self.claim()
        profile=w.profile_for('mukoozm')
        w.publish(self.root,'draft-coverage',self.src,profile=profile)
        coverage=self.root/'docs/draft-coverage/coverage.md'
        for content in ('', '# Coverage\n'):
            coverage.write_text(content)
            result=w.manifest(self.root,'draft-coverage',self.src,profile=profile)
            self.assertIn('coverage', result['missing_outputs'])
            self.assertEqual(result['status'], 'DRAFT_INCOMPLETE')

    def test_markdown_link_forms(self):
        self.claim()
        index = self.root/'wiki/index.md'
        target = self.root/'wiki/with spaces.md'
        target.write_text('# Заголовок\n')
        original = index.read_text()
        index.write_text(original + '\n[link](<with spaces.md#%D0%B7%D0%B0%D0%B3%D0%BE%D0%BB%D0%BE%D0%B2%D0%BE%D0%BA>)\n![image](<with spaces.md>)\n[ref][item]\n[item]: <with spaces.md>\n')
        self.assertEqual(w.check_links(self.root, [index]), [])
        for bad in ('[bad](<missing file.md>)', '![bad](missing.png)', '[bad][unknown]', '[bad][item]\n[item]: missing.md'):
            index.write_text(original + '\n' + bad + '\n')
            self.assertTrue(w.check_links(self.root, [index]), bad)

    def test_broken_draft_link(self):
        self.claim()
        w.publish(self.root,'draft-link',self.src)
        path=self.root/'docs/draft-link/components.md'
        path.write_text(path.read_text()+'\n[broken](missing.md)\n')
        with self.assertRaisesRegex(ValueError, 'broken/escaping link'):
            w.manifest(self.root,'draft-link',self.src)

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
    def test_shortcut_references_in_wiki_and_draft(self):
        self.claim()
        index = self.root / 'wiki/index.md'
        original = index.read_text()
        index.write_text(original + '\n[ordinary text] [good] [good][] [label][good]\n[good]: components/auth.md#auth\n')
        self.assertEqual(w.lint(self.root, self.src)[0], [])
        index.write_text(original + '\n[bad]\n[bad]: missing.md\n')
        self.assertTrue(w.lint(self.root, self.src)[0])
        index.write_text(original + '\n[bad]\n[bad]: components/auth.md#missing\n')
        self.assertTrue(w.lint(self.root, self.src)[0])
        index.write_text(original)
        w.publish(self.root, 'draft-shortcut', self.src)
        document = self.root / 'docs/draft-shortcut/components.md'
        content = document.read_text()
        document.write_text(content + '\n[wiki] [wiki][] [link][wiki] [ordinary text]\n[wiki]: ../../wiki/components/auth.md#auth\n')
        self.assertEqual(w.check_links(self.root, [document]), [])
        document.write_text(content + '\n[bad]\n[bad]: missing.md\n')
        self.assertTrue(w.publish_check(self.root, 'draft-shortcut', self.src))
        document.write_text(content + '\n[bad]\n[bad]: ../../wiki/components/auth.md#missing\n')
        self.assertTrue(w.publish_check(self.root, 'draft-shortcut', self.src))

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
        m=w.publish(self.root,'draft-full',self.src,profile=profile);self.assertEqual(m['missing_outputs'],[]);self.assertEqual(m['missing_artifacts'],['component-diagram.mmd']);self.assertTrue(w.review_check(self.root,'draft-full',self.src,profile=profile))
        diagram = 'flowchart LR\n    %% C-auth-1\n    Auth[Auth]\n'
        (self.root/'docs/draft-full/component-diagram.mmd').write_text(diagram)
        m=w.manifest(self.root,'draft-full',self.src,profile=profile)
        self.assertEqual(m['status'],'DRAFT_INCOMPLETE')
        self.assertIn('architecture.md:embedded-mermaid',m['missing_artifacts'])
        architecture=self.root/'docs/draft-full/architecture.md'
        architecture.write_text(architecture.read_text()+'\n```mermaid\nflowchart LR\n    Different[Different]\n```\n')
        m=w.manifest(self.root,'draft-full',self.src,profile=profile)
        self.assertIn('architecture.md:embedded-mermaid',m['missing_artifacts'])
        architecture.write_text(architecture.read_text()+'\n```mermaid\n'+diagram+'```\n')
        m=w.manifest(self.root,'draft-full',self.src,profile=profile);self.assertEqual(m['missing_artifacts'],[])
        self.assertEqual(m['status'], 'DRAFT_READY_FOR_REVIEW')
        self.assertEqual(w.publish_check(self.root,'draft-full',self.src,profile=profile), [])
        diagram_path=self.root/'docs/draft-full/component-diagram.mmd'
        diagram_path.write_text('invalid Mermaid %% C-auth-1\n')
        self.assertTrue(w.publish_check(self.root,'draft-full',self.src,profile=profile))
        diagram_path.write_text(diagram)
        report={'author':'student','reviewer':'teacher','snapshot':m['snapshot'],'files':m['files'],'verdict':'PASS','checked_claims':[c for f in m['files'] for c in f['claims']],'notes':'Synthetic record, not real semantic review.'}
        w.write_json(self.root/'reports/review-draft-full.json',report);self.assertEqual(w.review_check(self.root,'draft-full',self.src,profile=profile),[]);report['reviewer']='student';w.write_json(self.root/'reports/review-draft-full.json',report);self.assertTrue(w.review_check(self.root,'draft-full',self.src,profile=profile))

if __name__=='__main__': unittest.main()
