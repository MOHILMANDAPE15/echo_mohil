import importlib.util, json, tempfile, unittest, subprocess, sys, shutil
from pathlib import Path
spec=importlib.util.spec_from_file_location('state',Path(__file__).parents[2]/'skills/echo/scripts/state.py')
s=importlib.util.module_from_spec(spec);spec.loader.exec_module(s)

def complete_fixture(root):
    """Full structural fixture; earlier manifest-only fixtures are archived."""
    manifest=json.loads((root/'manifest.json').read_text())
    manifest.setdefault('name',manifest['id'])
    manifest.update(type='public',source_policy='public',coverage='Structural test fixture, no attributed beliefs')
    (root/'manifest.json').write_text(json.dumps(manifest))
    for relative in ('overview.md','sources.jsonl','claims.jsonl','timeline.md','topics/index.md','periods/index.md','history/changes.md'):
        target=root/relative;target.parent.mkdir(parents=True,exist_ok=True)
        if not target.exists():target.write_text('' if relative.endswith('.jsonl') else 'Structural test fixture.\n')

class StateTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.root=Path(self.tmp.name)
        for name in ('one','two'):
            (self.root/name).mkdir();(self.root/name/'manifest.json').write_text(json.dumps({'id':name,'version':1}))
            complete_fixture((self.root/name/'manifest.json').parent)
        self.state={'session_id':'test','active':None,'adaptations':{}}
    def tearDown(self): self.tmp.cleanup()
    def test_switch_off_do_not_mutate_library(self):
        before={str(p):p.read_bytes() for p in self.root.rglob('*.json')}
        s.transition(self.state,'use',self.root,'one');s.transition(self.state,'prefer',self.root,key='tone',value='gentle')
        s.transition(self.state,'use',self.root,'two');self.assertEqual(self.state['adaptations'],{})
        s.transition(self.state,'off',self.root);self.assertIsNone(self.state['active'])
        self.assertEqual(before,{str(p):p.read_bytes() for p in self.root.rglob('*.json')})
    def test_version_pin_requires_snapshot(self):
        s.transition(self.state,'use',self.root,'one')
        (self.root/'one/manifest.json').write_text('{"id":"one","version":2}')
        complete_fixture((self.root/'one/manifest.json').parent)
        with self.assertRaises(ValueError):s.transition(self.state,'resolve',self.root)
        snap=self.root/'.versions/one/1';snap.mkdir(parents=True);(snap/'manifest.json').write_text('{"id":"one","version":1}')
        complete_fixture((snap/'manifest.json').parent)
        self.assertEqual(s.transition(self.state,'resolve',self.root),str(snap.resolve()))
    def test_corrupt_snapshot_identity_rejected(self):
        s.transition(self.state,'use',self.root,'one')
        (self.root/'one/manifest.json').write_text('{"id":"one","version":2}')
        complete_fixture((self.root/'one/manifest.json').parent)
        snap=self.root/'.versions/one/1';snap.mkdir(parents=True)
        (snap/'manifest.json').write_text('{"id":"two","version":1}')
        complete_fixture((snap/'manifest.json').parent)
        with self.assertRaises(ValueError):s.transition(self.state,'resolve',self.root)
    def test_corrupt_snapshot_version_rejected(self):
        s.transition(self.state,'use',self.root,'one')
        (self.root/'one/manifest.json').write_text('{"id":"one","version":2}')
        complete_fixture((self.root/'one/manifest.json').parent)
        snap=self.root/'.versions/one/1';snap.mkdir(parents=True)
        (snap/'manifest.json').write_text('{"id":"one","version":8}')
        complete_fixture((snap/'manifest.json').parent)
        with self.assertRaises(ValueError):s.transition(self.state,'resolve',self.root)
    def test_activation_identity_mismatch_rejected(self):
        (self.root/'one/manifest.json').write_text('{"id":"two","version":1}')
        complete_fixture((self.root/'one/manifest.json').parent)
        with self.assertRaises(ValueError):s.transition(self.state,'use',self.root,'one')
    def test_identity_preference_rejected(self):
        s.transition(self.state,'use',self.root,'one')
        with self.assertRaises(ValueError):s.transition(self.state,'prefer',self.root,key='belief',value='reverse')
    def test_removed_persona_not_resurrected(self):
        s.transition(self.state,'use',self.root,'one');shutil.rmtree(self.root/'one')
        with self.assertRaises(ValueError):s.transition(self.state,'resolve',self.root)
    def test_cli_chat_state_isolation(self):
        script=Path(__file__).parents[2]/'skills/echo/scripts/state.py'
        with tempfile.TemporaryDirectory() as d:
            def run(session,*args):
                return subprocess.run([sys.executable,str(script),'--library',str(self.root),'--state-dir',d,'--session',session,*args],capture_output=True,text=True,check=True)
            run('chat-a','use','--persona','one')
            run('chat-a','prefer','--key','tone','--value','gentle')
            other=json.loads(run('chat-b','show').stdout)['state']
            self.assertIsNone(other['active']);self.assertEqual(other['adaptations'],{})
            first=json.loads(run('chat-a','show').stdout)['state']
            self.assertEqual(first['active']['id'],'one');self.assertEqual(first['adaptations']['tone'],'gentle')
    def test_path_traversal_rejected(self):
        with self.assertRaises(ValueError):s.slug('../other-chat')
if __name__=='__main__':unittest.main()
