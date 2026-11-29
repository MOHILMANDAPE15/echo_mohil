# Contributing

Thanks for helping improve Echo. Issues and pull requests are welcome.

## Layout

| Path | What lives there |
| --- | --- |
| `skills/echo/SKILL.md` | The skill's entry point. Keep it short and route to references. |
| `skills/echo/references/` | Detailed instructions per task (creation, voice, conversation, updates). |
| `skills/echo/scripts/` | Small standard-library Python helpers (routing, state, validation, drafts). |
| `skills/echo/templates/` | Starting forms for echo files. |
| `evaluation/` | Tests, synthetic fixtures and recorded evaluation runs. |
| `samples/` | Two labeled sample echoes. Never installed automatically. |

## Ground rules

- **No hardcoding people.** Improve the general method, never add rules, phrases or answers for a specific person. A test fails if a sample person's name appears in the skill.
- **Fictional fixtures only** in tests. No real user data, credentials, private chats or personal machine paths in commits.
- **Evidence standards apply to everything:** dates, locators, attribution and uncertainty for every source-backed claim, with the same scrutiny for popular and unpopular views.
- **Be honest about verification.** Separate mechanical tests from judgments about reply quality, and don't claim host behavior you haven't observed.

## Before opening a pull request

```bash
sh scripts/test.sh
```

If you change conversation behavior, run a short before/after conversation with the same questions and include both transcripts. If you change the plugin manifests, run `claude plugin validate .` too.

By contributing, you agree your contribution is licensed under the [MIT License](LICENSE).
