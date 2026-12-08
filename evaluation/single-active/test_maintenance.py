"""Actual CLI state/file checks; not an enforcement sandbox around arbitrary agents."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from test_missing_continuity import profile
ROOT=Path(__file__).resolve().parents[2]

class MaintenanceTests(unittest.TestCase):
    def test_active_block_off_routing_and_switch(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);library=root/'library';library.mkdir()
            robin=profile(library,'robin-vale');profile(library,'avery')
            manifest=json.loads((robin/'manifest.json').read_text());manifest['name']='Robin Vale'
            (robin/'manifest.json').write_text(json.dumps(manifest))
            workspace=root/'work';workspace.mkdir();(workspace/'README.md').write_text('unchanged fixture')
            state=root/'state'
            def call(text):
                r=subprocess.run([sys.executable,str(ROOT/'skills/echo/scripts/state.py'),'--library',str(library),'--state-dir',str(state),'--session','trial','--utterance',text],cwd=workspace,capture_output=True,text=True)
                self.assertEqual(r.returncode,0,r.stderr);return json.loads(r.stdout)
            self.assertEqual(call('Talk to Robin Vale')['state']['active']['id'],'robin-vale')
            before={p.relative_to(root).as_posix():p.read_bytes() for p in root.rglob('*') if p.is_file()}
            result=call('pull latest changes and update the skill')
            self.assertEqual(result['decision']['action'],'maintenance_blocked')
            self.assertFalse(result['decision']['executes_tools'])
            after={p.relative_to(root).as_posix():p.read_bytes() for p in root.rglob('*') if p.is_file()}
            self.assertEqual(before,after)
            for text in ['Could an AI coding assistant help review changes?','Find a source for that view']:
                self.assertEqual(call(text)['decision']['action'],'conversation')
                self.assertEqual((state/'trial.json').read_bytes(),before['state/trial.json'])
            self.assertEqual(call('Update Vale with this letter')['decision']['action'],'update_draft')
            self.assertEqual((state/'trial.json').read_bytes(),before['state/trial.json'])
            self.assertEqual(call('Talk to Avery')['state']['active']['id'],'avery')
            call('End persona')
            result=call('pull latest changes and update the skill')
            self.assertIsNone(result['state']['active'])
            self.assertEqual(result['decision']['action'],'assistant_request')
            self.assertEqual((workspace/'README.md').read_text(),'unchanged fixture')

if __name__=='__main__':unittest.main()
