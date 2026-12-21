import importlib.util, json, shutil, subprocess, tempfile, unittest
from pathlib import Path
spec=importlib.util.spec_from_file_location('guard',Path(__file__).resolve().parents[1]/'scripts/git_guard.py');g=importlib.util.module_from_spec(spec);spec.loader.exec_module(g)
GP={'remote':'origin','main_branch':'main'}
class GitTests(unittest.TestCase):
    def setUp(self):
        t=tempfile.TemporaryDirectory();self.addCleanup(t.cleanup);self.d=Path(t.name);self.remote=self.d/'remote.git';self.a=self.d/'alice';self.b=self.d/'bob'
        self.cmd(self.d,'init','--bare','-q','-b','main',str(self.remote));self.cmd(self.d,'clone','-q',str(self.remote),str(self.a));self.config(self.a);self.write(self.a,'alice/a.md','A');self.write(self.a,'bob/b.md','B');self.commit(self.a);self.cmd(self.a,'push','-q','origin','main');self.cmd(self.d,'clone','-q',str(self.remote),str(self.b));self.config(self.b)
    def cmd(self,r,*args):return subprocess.check_output(['git','-C',str(r),*args],stderr=subprocess.STDOUT,text=True).strip()
    def config(self,r):self.cmd(r,'config','user.email','student@example.invalid');self.cmd(r,'config','user.name','Student');self.cmd(r,'config','commit.gpgsign','false')
    def write(self,r,p,s):f=r/p;f.parent.mkdir(parents=True,exist_ok=True);f.write_text(s)
    def commit(self,r):self.cmd(r,'add','.');self.cmd(r,'commit','-qm','work')
    def test_no_binding(self):
        self.assertIsNone(g.context(self.a,[],self.a));self.write(self.a,'alice/a.md','new');self.cmd(self.a,'add','alice/a.md');self.assertEqual(g.check_index(self.a),['alice/a.md'])
    def test_noop(self):self.assertEqual(g.check_push(self.a,'origin',[])['note'],'nothing to push')
    def test_other_workspace_warning_not_block(self):
        p={'role':'student','workspace':'alice/'};self.write(self.a,'bob/b.md','new');self.cmd(self.a,'add','bob/b.md');self.assertTrue(g.warnings(g.check_index(self.a),p));self.commit(self.a)
    def test_equal(self):self.assertEqual(g.sync(self.a,None,GP)['action'],'NONE')
    def test_fastforward(self):self.write(self.b,'bob/b.md','B2');self.commit(self.b);self.cmd(self.b,'push','origin','main');self.assertEqual(g.sync(self.a,None,GP)['action'],'FAST_FORWARD');self.assertEqual((self.a/'bob/b.md').read_text(),'B2')
    def test_divergence_disjoint(self):
        self.write(self.a,'alice/a.md','A2');self.commit(self.a);self.write(self.b,'bob/b.md','B2');self.commit(self.b);self.cmd(self.b,'push','origin','main');self.assertEqual(g.sync(self.a,None,GP)['action'],'MERGE_DISJOINT');self.assertEqual((self.a/'alice/a.md').read_text(),'A2');self.assertEqual((self.a/'bob/b.md').read_text(),'B2');self.cmd(self.a,'push','origin','main');self.assertEqual(g.sync(self.b,None,GP)['action'],'FAST_FORWARD')
    def test_overlap_preserved(self):
        self.write(self.a,'alice/a.md','local');self.commit(self.a);head=self.cmd(self.a,'rev-parse','HEAD');self.write(self.b,'alice/a.md','remote');self.commit(self.b);self.cmd(self.b,'push','origin','main');
        with self.assertRaises(g.Blocked):g.sync(self.a,None,GP)
        self.assertEqual(self.cmd(self.a,'rev-parse','HEAD'),head);self.assertEqual((self.a/'alice/a.md').read_text(),'local')
    def test_dirty_preserved(self):
        self.write(self.a,'alice/a.md','unsaved');self.write(self.b,'bob/b.md','remote');self.commit(self.b);self.cmd(self.b,'push','origin','main');
        with self.assertRaises(g.Blocked):g.sync(self.a,None,GP)
        self.assertEqual((self.a/'alice/a.md').read_text(),'unsaved')
    def test_nonfastforward(self):
        old=self.cmd(self.a,'rev-parse','HEAD');self.write(self.a,'alice/a.md','new');self.commit(self.a);new=self.cmd(self.a,'rev-parse','HEAD');
        with self.assertRaises(g.Blocked):g.check_push(self.a,'origin',[f'refs/heads/main {old} refs/heads/main {new}'])
    def test_delete_main(self):
        old=self.cmd(self.a,'rev-parse','HEAD')
        with self.assertRaises(g.Blocked):g.check_push(self.a,'origin',[f'(delete) {g.ZERO} refs/heads/main {old}'])
    def test_hooks_without_registry_or_binding(self):
        source=Path(__file__).resolve().parents[4];dest=self.a/'.agents/skills/git-assistant/scripts';dest.mkdir(parents=True);shutil.copy(source/'.agents/skills/git-assistant/scripts/git_guard.py',dest);shutil.copytree(source/'.githooks',self.a/'.githooks');self.cmd(self.a,'config','core.hooksPath','.githooks');self.write(self.a,'alice/a.md','hooked');self.commit(self.a);self.cmd(self.a,'push','origin','main');self.cmd(self.a,'push','origin','main')
if __name__=='__main__':unittest.main()
