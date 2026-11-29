"""brief.py turns an echo's working principles into a portable brief."""
import importlib.util, json, shutil, tempfile, unittest
from pathlib import Path

BASE = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location('brief', BASE / 'skills/echo/scripts/brief.py')
brief = importlib.util.module_from_spec(spec); spec.loader.exec_module(brief)


class BriefTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(); root = Path(self.tmp.name) / 'echoes' / 'rhea'
        root.mkdir(parents=True)
        (root / 'manifest.json').write_text(json.dumps({'id': 'rhea', 'name': 'Rhea', 'type': 'custom'}))
        (root / 'philosophy.md').write_text('# Documented philosophy\n\nx\n\n## Working principles\n\n- **Measure first.** When it applies: tuning. How they check it: what did you measure? See [site](https://example.com) and [talk](evidences/x/talk.md). Evidence: c1.\n\n## Questions they ask\n\n- What did you measure?\n\n## What they reject\n\n<placeholder>\n')
        (root / 'psychology.md').write_text('## How they speak\n\n- Short.\n')
        (root / 'sources.jsonl').write_text(json.dumps({'title': 'Brief from user', 'locator': 'user description'}) + '\n')
        self.root = root

    def tearDown(self):
        self.tmp.cleanup()

    def test_brief_contains_principles_questions_and_sources_but_not_placeholders(self):
        text = brief.build(self.root)
        self.assertIn('# Working like Rhea', text)
        self.assertIn('Measure first', text)
        self.assertIn('What did you measure?', text)
        self.assertIn('- [ ] What did you measure?', text)  # checklist built from the check clause
        self.assertIn('user description', text)
        self.assertNotIn('<placeholder>', text)
        self.assertIn('invented character', text)
        self.assertIn('## When principles conflict with the task', text)
        self.assertNotIn('Tone, when writing', text)     # voice only with --with-voice
        self.assertNotIn('Evidence:', text)
        self.assertNotIn('](evidences/', text)          # local links flattened
        self.assertIn('[site](https://example.com)', text)  # web links kept

    def test_missing_principles_is_a_clear_error(self):
        (self.root / 'philosophy.md').write_text('# Documented philosophy\n\nx\n')
        with self.assertRaises(ValueError):
            brief.build(self.root)


if __name__ == '__main__':
    unittest.main()
