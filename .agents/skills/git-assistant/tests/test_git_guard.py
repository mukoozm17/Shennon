import importlib.util
import json
import os
import subprocess
import tempfile
import unittest
from pathlib import Path

spec=importlib.util.spec_from_file_location('guard',Path(__file__).resolve().parents[1]/'scripts/git_guard.py')
g=importlib.util.module_from_spec(spec);spec.loader.exec_module(g)
P={'participant_id':'alice','github_login':'alice','workspace':'alice/','role':'student'}
A={'participant_id':'admin','github_login':'admin','workspace':'admin/','role':'administrator'}
GP={'max_blob_bytes':1024*1024,'max_commits':100,'remote':'origin','main_branch':'main','admin_branch_prefixes':['work/'],'allowed_ssh_urls':['git@github.com:owner/test.git']}
class GuardTests(unittest.TestCase):
    def setUp(self):
        t=tempfile.TemporaryDirectory();self.addCleanup(t.cleanup);self.r=Path(t.name)
        self.git('init','-q','-b','main');self.git('config','user.name','Test');self.git('config','user.email','test@example.invalid');self.git('config','commit.gpgsign','false')
        self.file('alice/a.md','start');self.file('bob/b.md','start');self.file('AGENTS.md','policy');self.git('add','.');self.git('commit','-qm','base');self.base=self.head()
        self.git('remote','add','origin','git@github.com:owner/test.git');self.git('update-ref','refs/remotes/origin/main',self.base)
    def git(self,*args):return subprocess.check_output(['git','-C',str(self.r),*args],stderr=subprocess.STDOUT,text=True).strip()
    def file(self,p,c):p=self.r/p;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(c);return p
    def head(self):return self.git('rev-parse','HEAD')
    def commit(self,p,c):self.file(p,c);self.git('add','--',p);self.git('commit','-qm','change');return self.head()
    def test_own_stage(self):
        self.file('alice/a.md','own');self.git('add','alice/a.md');self.assertEqual(g.check_index(self.r,P,GP),['alice/a.md'])
    def test_foreign_stage(self):
        self.file('bob/b.md','other');self.git('add','bob/b.md')
        with self.assertRaises(g.Blocked):g.check_index(self.r,P,GP)
    def test_foreign_unstaged_is_not_index(self):
        self.file('alice/a.md','own');self.git('add','alice/a.md');self.file('bob/b.md','dirty');self.assertEqual(g.check_index(self.r,P,GP),['alice/a.md'])
    def test_partial_staging_reads_index(self):
        self.file('alice/a.md','safe');self.git('add','alice/a.md');self.file('alice/a.md','gh'+'p_'+'A'*30);self.assertEqual(g.check_index(self.r,P,GP),['alice/a.md'])
    def test_secret_staged_even_if_worktree_clean(self):
        self.file('alice/a.md','gh'+'p_'+'A'*30);self.git('add','alice/a.md');self.file('alice/a.md','clean')
        with self.assertRaises(g.Blocked):g.check_index(self.r,P,GP)
    def test_secret_path(self):
        self.file('alice/.env','dummy');self.git('add','alice/.env')
        with self.assertRaises(g.Blocked):g.check_index(self.r,P,GP)
    def test_symlink(self):
        (self.r/'alice/link').symlink_to('../bob/b.md');self.git('add','alice/link')
        with self.assertRaises(g.Blocked):g.check_index(self.r,P,GP)
    def test_rename_checks_both_paths(self):
        self.git('mv','bob/b.md','alice/b.md')
        with self.assertRaises(g.Blocked):g.check_index(self.r,P,GP)
    def test_root_forbidden_admin_explicit(self):
        self.file('AGENTS.md','new');self.git('add','AGENTS.md')
        with self.assertRaises(g.Blocked):g.check_index(self.r,P,GP)
        self.assertEqual(g.check_index(self.r,A,GP),['AGENTS.md'])
    def test_path_traversal(self):
        for p in ['alice/../bob/x','alice//x','alice/./x','/alice/a','alice/a\nb','alice/.git/x','alice2/x']:
            with self.subTest(p=p),self.assertRaises(g.Blocked):g.validate_paths([p],P)
    def test_history_checks_reverted_foreign_change(self):
        self.commit('bob/b.md','foreign');end=self.commit('bob/b.md','start')
        with self.assertRaises(g.Blocked):g.check_range(self.r,self.base,end,P,GP)
    def test_history_checks_transient_secret(self):
        self.commit('alice/a.md','gh'+'p_'+'A'*30);end=self.commit('alice/a.md','start')
        with self.assertRaises(g.Blocked):g.check_range(self.r,self.base,end,P,GP)
    def test_history_valid(self):
        end=self.commit('alice/a.md','new');self.assertEqual(g.check_range(self.r,self.base,end,P,GP)['commits'],1)
    def test_history_nonfastforward(self):
        end=self.commit('alice/a.md','new')
        with self.assertRaises(g.Blocked):g.check_range(self.r,end,self.base,P,GP)
    def test_ref_restrictions(self):
        self.assertTrue(g.ref_allowed('refs/heads/main',P,GP));self.assertTrue(g.ref_allowed('refs/heads/student/alice/x',P,GP));self.assertFalse(g.ref_allowed('refs/heads/student/bob/x',P,GP));self.assertFalse(g.ref_allowed('refs/tags/v1',P,GP))
    def test_push_delete_and_multi(self):
        for lines in [[f'refs/heads/main {g.ZERO} refs/heads/main {self.base}'],[f'refs/heads/main {self.base} refs/heads/main {self.base}']*2]:
            with self.assertRaises(g.Blocked):g.check_push(self.r,'origin',lines,P,GP,identity=False)
    def test_push_nothing_to_send(self):
        result = g.check_push(self.r,'origin',[],P,GP,identity=False)
        self.assertEqual(result['commits'],0)
        self.assertEqual(result['paths'],[])

    def test_push_approved_ref(self):
        end=self.commit('alice/a.md','new');self.assertEqual(g.check_push(self.r,'origin',[f'refs/heads/main {end} refs/heads/main {self.base}'],P,GP,identity=False)['commits'],1)
    def test_push_wrong_remote(self):
        self.git('remote','set-url','origin','git@github.com:wrong/test.git')
        with self.assertRaises(g.Blocked):g.check_remote(self.r,GP,'origin')
    def diverge(self,same=False):
        self.git('switch','-qc','other');remote=self.commit('alice/a.md' if same else 'bob/b.md','remote');self.git('update-ref','refs/remotes/origin/main',remote);self.git('switch','-q','main');local=self.commit('alice/a.md','local');return remote,local
    def test_sync_dirty(self):
        self.file('alice/a.md','dirty');self.assertEqual(g.plan_sync(self.r,P,GP)['action'],'STOP_PRESERVE_WORK')
    def test_sync_disjoint_merge(self):
        remote,local=self.diverge();self.assertEqual(g.plan_sync(self.r,P,GP)['action'],'MERGE_AFTER_EXPLICIT_CONFIRMATION');self.git('merge','--no-ff','--no-commit',remote);self.assertEqual(g.check_index(self.r,P,GP),['alice/a.md']);self.git('commit','-qm','merge');result=g.check_range(self.r,remote,self.head(),P,GP);self.assertEqual(result['paths'],['alice/a.md']);self.assertEqual(result['commits'],2)
    def test_sync_overlap(self):
        self.diverge(True);self.assertEqual(g.plan_sync(self.r,P,GP)['action'],'STOP_OVERLAP_REVIEW')
    def test_sync_equal_ahead_behind(self):
        self.assertEqual(g.plan_sync(self.r,P,GP)['relation'],'EQUAL');local=self.commit('alice/a.md','local');self.assertEqual(g.plan_sync(self.r,P,GP)['action'],'LOCAL_COMMITS_NOT_SENT');self.git('switch','-qc','other');remote=self.commit('bob/b.md','remote');self.git('update-ref','refs/remotes/origin/main',remote);self.git('switch','-q','main');self.assertEqual(g.plan_sync(self.r,P,GP)['action'],'FAST_FORWARD')
    def test_missing_binding(self):
        with self.assertRaises(g.Blocked):g.bound(self.r,[P])
        self.git('config','--local','git-assistant.participant','alice');self.assertEqual(g.bound(self.r,[P]),P)
    def test_unresolved_identity(self):
        with self.assertRaises(g.Blocked):g.participant([{'participant_id':'unknown','github_login':None}],'unknown')
    def test_actor_case(self):self.assertEqual(g.actor([P],'ALICE'),P)
    def test_worktree_symlink_parent(self):
        (self.r/'alice/escape').symlink_to(self.r/'bob',target_is_directory=True)
        with self.assertRaises(g.Blocked):g.validate_real_paths(self.r,['alice/escape/b.md'],P)
    def test_remote_bad_refspec(self):
        self.git('config','--replace-all','remote.origin.fetch','+refs/heads/other:refs/remotes/origin/main')
        with self.assertRaises(g.Blocked):g.check_remote(self.r,GP,'origin')
    def test_new_branch_checks_baseline(self):
        self.git('switch','-qc','student/alice/demo');end=self.commit('alice/a.md','new');ref='refs/heads/student/alice/demo'
        self.assertEqual(g.check_push(self.r,'origin',[f'{ref} {end} {ref} {g.ZERO}'],P,GP,identity=False)['commits'],1)
    def test_max_size(self):
        self.file('alice/big.md','a'*100);self.git('add','alice/big.md')
        with self.assertRaises(g.Blocked):g.check_index(self.r,P,{**GP,'max_blob_bytes':10})
if __name__=='__main__':unittest.main()
