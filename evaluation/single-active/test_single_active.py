import importlib.util,json,tempfile,unittest
from pathlib import Path
BASE=Path(__file__).resolve().parents[2]
sp=importlib.util.spec_from_file_location('state',BASE/'skills/echo/scripts/state.py');m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m)

def complete_fixture(root):
    """Full structural fixture; earlier manifest-only fixtures are archived."""
    manifest=json.loads((root/'manifest.json').read_text())
    manifest.setdefault('name',manifest['id'])
    manifest.update(type='public',source_policy='public',coverage='Structural test fixture, no attributed beliefs')
    (root/'manifest.json').write_text(json.dumps(manifest))
    for relative in ('overview.md','sources.jsonl','claims.jsonl','timeline.md','topics/index.md','periods/index.md','history/changes.md'):
        target=root/relative;target.parent.mkdir(parents=True,exist_ok=True)
        if not target.exists():target.write_text('' if relative.endswith('.jsonl') else 'Structural test fixture.\n')

class SingleActiveTests(unittest.TestCase):
 def test_start_replaces_identity_preserves_context_and_resets_style(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d)
   for name in ['first','second']:
    (root/name).mkdir();(root/name/'manifest.json').write_text(json.dumps({'id':name,'version':1}))
    complete_fixture((root/name/'manifest.json').parent)
   state={'active':None,'adaptations':{},'context_marker':'user deadline Monday'}
   m.transition(state,'start',root,'first');m.transition(state,'prefer',root,key='tone',value='very gentle')
   m.transition(state,'start',root,'second')
   self.assertEqual(state['active'],{'id':'second','version':1});self.assertEqual(state['adaptations'],{})
   self.assertEqual(state['context_marker'],'user deadline Monday')
   with self.assertRaises(FileNotFoundError):m.transition(state,'start',root,'missing')
   self.assertEqual(state['active'],{'id':'second','version':1})
   m.transition(state,'end',root);self.assertIsNone(state['active']);self.assertTrue((root/'second/manifest.json').exists())
 def test_legacy_use_off_compatibility(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d);(root/'first').mkdir();(root/'first/manifest.json').write_text('{"id":"first","version":1}')
   complete_fixture((root/'first/manifest.json').parent)
   state={'active':None,'adaptations':{}}
   m.transition(state,'use',root,'first');self.assertEqual(state['active']['id'],'first')
   m.transition(state,'off',root);self.assertIsNone(state['active'])
if __name__=='__main__':unittest.main()
