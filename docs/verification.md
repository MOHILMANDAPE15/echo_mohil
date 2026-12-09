# Testing

Run everything from the repository root:

```bash
sh scripts/test.sh
```

Or on Windows PowerShell (or any OS with Python 3.10+):

```bash
python scripts/test.py
```

This runs every suite under `evaluation/` and validates the samples. CI runs `sh scripts/test.sh` on Ubuntu and Windows across Python 3.10 and 3.12. Core helpers use only the standard library. Optional PDF extraction uses `pypdf` (see `requirements-optional.txt`); without it, those intake tests skip.

Check a library of saved echoes:

```bash
python3 skills/echo/scripts/validate_library.py /path/to/your/project/echoes
```

## What the tests cover, and what they don't

| Covered | How |
| --- | --- |
| Request routing (create, talk, switch, end, delete, maintenance) | `evaluation/single-active/` |
| Drafts, publishing, versioning, recoverable delete | `evaluation/drafts/`, `evaluation/full-lifecycle/` |
| Storage schema and migration | `evaluation/schema-v2/`, `evaluation/tests/` |
| World modes | `evaluation/world-modes/` |
| Source intake (captions, PDFs, images) | `evaluation/source-intake/` |
| Installer, legacy upgrade, samples kept separate | `evaluation/onboarding/`, `evaluation/tests/` |

Tests check structure and routing. They can't prove an echo sounds like a person. For conversation quality, run the same questions against two versions in separate agent contexts, keep both transcripts, and judge evidence fidelity and naturalness separately. The [evaluation record](../evaluation/README.md) lists past runs.

## Writing regressions

When a real failure shows up, test the underlying behavior plus a contrasting case. Never hardcode an expected sentence or an answer for a specific person.
