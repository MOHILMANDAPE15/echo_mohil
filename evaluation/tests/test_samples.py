"""Samples stay labeled, valid and separate from the reusable skill."""
import importlib.util, json, re, subprocess, sys, tempfile, unittest
from pathlib import Path

BASE = Path(__file__).resolve().parents[2]
SAMPLES = BASE / 'samples'
spec = importlib.util.spec_from_file_location('validate_library', BASE / 'skills/echo/scripts/validate_library.py')
validator = importlib.util.module_from_spec(spec); spec.loader.exec_module(validator)


def sample_folders():
    return sorted(p for p in SAMPLES.iterdir() if (p / 'manifest.json').is_file()) if SAMPLES.is_dir() else []


class SampleTests(unittest.TestCase):
    def test_samples_validate_and_are_labeled(self):
        for folder in sample_folders():
            with self.subTest(sample=folder.name):
                self.assertEqual(validator.validate(folder), [])
                manifest = json.loads((folder / 'manifest.json').read_text())
                self.assertIs(manifest.get('sample'), True)
                self.assertIn('Sample only', manifest.get('sample_notice', ''))
                self.assertIn('## How they speak', (folder / 'psychology.md').read_text())

    def test_skill_never_names_a_sample_person(self):
        """The skill must not hardcode anything about the people in the samples."""
        skill_text = '\n'.join(p.read_text(errors='ignore').casefold()
                               for root in ('skills', 'scripts')
                               for p in (BASE / root).rglob('*') if p.is_file())
        for folder in sample_folders():
            name = json.loads((folder / 'manifest.json').read_text())['name']
            for word in name.split():
                if len(word) > 3:
                    with self.subTest(word=word):
                        self.assertIsNone(re.search(r'\b' + re.escape(word.casefold()) + r'\b', skill_text))

    def test_installer_does_not_copy_samples(self):
        with tempfile.TemporaryDirectory() as tmp:
            subprocess.run([sys.executable, str(BASE / 'scripts/install_project.py'), '--host', 'claude', '--project', tmp],
                           check=True, capture_output=True)
            self.assertEqual(list((Path(tmp) / 'echoes').iterdir()), [])
            self.assertFalse(any('samples' in p.parts for p in Path(tmp).rglob('*')))


if __name__ == '__main__':
    unittest.main()
