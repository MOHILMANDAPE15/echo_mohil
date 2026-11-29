import importlib.util, shutil, tempfile, unittest, json
from pathlib import Path
BASE=Path(__file__).parents[2]
spec=importlib.util.spec_from_file_location('validator',BASE/'skills/echo/scripts/validate_library.py')
v=importlib.util.module_from_spec(spec);spec.loader.exec_module(v)
class ValidationTests(unittest.TestCase):
    def test_fusion_missing_composition_rejected(self):
        # Regression reproduces an independently generated fusion artifact.
        fixture=BASE/'evaluation/fixtures/fusion-missing-composition'
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)/'test-builder';shutil.copytree(fixture,root)
            self.assertIn('Missing composition.md for custom/fusion',v.validate(root))
            (root/'composition.md').write_text('Fictional composition. See evidence-linked trait selections and conflict rule in manifest.json.\n')
            self.assertEqual(v.validate(root),[])
    def test_authorized_locator_sources_accepted_without_url(self):
        fixture=BASE/'evaluation/fixtures/fusion-missing-composition'
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)/'test-builder';shutil.copytree(fixture,root)
            (root/'composition.md').write_text('Fictional trait composition. See manifest.\n')
            sources=[json.loads(line) for line in (root/'sources.jsonl').read_text().splitlines()]
            for source in sources:
                source.pop('url',None);source['locator']='authorized-local-document: selected claim'
            (root/'sources.jsonl').write_text(''.join(json.dumps(source)+'\n' for source in sources))
            self.assertEqual(v.validate(root),[])
            sources[0].pop('locator')
            (root/'sources.jsonl').write_text(''.join(json.dumps(source)+'\n' for source in sources))
            self.assertTrue(any('url or locator' in error for error in v.validate(root)))
if __name__=='__main__':unittest.main()
