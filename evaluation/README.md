# Tests

Run everything with `sh scripts/test.sh`.

| Folder | What it checks |
| --- | --- |
| `single-active/` | Request routing: create, talk, switch, end, delete, restore, work, briefs, panels, and look-alike sentences that must stay ordinary chat |
| `drafts/`, `full-lifecycle/` | Multi-message drafts, publishing, versioning, recoverable delete |
| `schema-v2/`, `tests/` | Storage format, validation, migration, briefs, samples kept separate from the skill |
| `world-modes/` | Their-world and modernized knowledge modes |
| `source-intake/` | Captions, PDFs, images and recordings (all fixtures are synthetic) |
| `onboarding/` | Installer, legacy upgrade, data kept outside the skill folder |

All test data is fictional or synthetic. Conversation quality is measured separately, with blind-judged transcripts: see [results](../docs/results.md).
