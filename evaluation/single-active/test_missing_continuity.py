"""Routing/state boundaries only; consent and safety wording remain agent behavior."""
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT=Path(__file__).resolve().parents[2]
spec=importlib.util.spec_from_file_location('intent_boundary',ROOT/'skills/echo/scripts/intent.py')
intent=importlib.util.module_from_spec(spec);spec.loader.exec_module(intent)

def profile(library,name):
    folder=library/name;folder.mkdir(parents=True,exist_ok=True)
    (folder/'manifest.json').write_text(json.dumps(dict(id=name,name=name.title(),type='public',version=1,source_policy='public',coverage='Synthetic structural fixture')))
    for rel in ['overview.md','sources.jsonl','claims.jsonl','timeline.md','topics/index.md','periods/index.md','history/changes.md']:
        p=folder/rel;p.parent.mkdir(parents=True,exist_ok=True);p.write_text('' if rel.endswith('.jsonl') else 'Synthetic fixture.\n')
    return folder

class MissingContinuityTests(unittest.TestCase):
    def test_absent_library_returns_consent_request_without_creating_it(self):
        with tempfile.TemporaryDirectory() as temp:
            library=Path(temp)/'not-created'
            result=intent.interpret('Talk to Avery',library)
            self.assertEqual(result['action'],'missing')
            self.assertTrue(result['requires_creation_consent'])
            self.assertFalse(library.exists())

    def test_decline_acceptance_failure_and_validated_replacement(self):
        with tempfile.TemporaryDirectory() as temp:
            library=Path(temp)/'library';library.mkdir();profile(library,'blair')
            state=Path(temp)/'state'
            def call(text):
                return subprocess.run([sys.executable,str(ROOT/'skills/echo/scripts/state.py'),'--library',str(library),'--state-dir',str(state),'--session','trial','--utterance',text],capture_output=True,text=True)
            self.assertEqual(call('Talk to Blair').returncode,0)
            before=(state/'trial.json').read_bytes()
            for request in ['Talk to Avery','No, keep Blair','Yes, create Avery','Create Avery and talk to them','There is smoke in the hallway. What should I do?']:
                self.assertEqual(call(request).returncode,0)
                self.assertEqual((state/'trial.json').read_bytes(),before)
                self.assertFalse((library/'avery').exists())
            # An actor must implement accepted creation. A malformed draft cannot switch.
            target=library/'avery';target.mkdir();(target/'manifest.json').write_text('{"id":"avery","name":"Avery","version":1}')
            self.assertNotEqual(call('Talk to Avery').returncode,0)
            self.assertEqual((state/'trial.json').read_bytes(),before)
            profile(library,'avery')
            # Complete the previously authorized pending talk only after usable publication.
            self.assertEqual(call('Talk to Avery').returncode,0)
            self.assertEqual(json.loads((state/'trial.json').read_text())['active']['id'],'avery')
            self.assertEqual(call('End persona').returncode,0)
            self.assertIsNone(json.loads((state/'trial.json').read_text())['active'])

if __name__=='__main__':unittest.main()
