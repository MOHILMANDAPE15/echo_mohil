# Setup and upgrading

## Install

**Plugin install (recommended):**

```text
/plugin install echo --marketplace romene-dev/echo
```

Or in two steps: `/plugin marketplace add romene-dev/echo`, then `/plugin install echo@echo`. Update later with `claude plugin update echo`.

**Into one project**, with Python 3.10+:

```bash
git clone https://github.com/romene-dev/echo.git
python3 echo/scripts/install_project.py --host claude --project /path/to/your/project
```

Use `--host codex` if your agent reads skills from `.agents/skills/`. The installer copies the skill to `.claude/skills/echo/` (or `.agents/skills/echo/`) and creates three folders in your project:

| Folder | What's in it | Commit it? |
| --- | --- | --- |
| `echoes/` | Your saved echoes | Your choice |
| `chat-state/` | Which echo is active in each chat | No |
| `echo-drafts/` | Echoes you're still shaping | No |

It never overwrites an installed skill. After a plugin install, the skill offers to create these folders the first time you use it.

**Skill installer:**

```text
$skill-installer install https://github.com/romene-dev/echo/tree/main/skills/echo
```

## First run

Start a new chat (a newly installed skill usually loads only in a new session), then type `/echo help` (or `$echo help`, depending on your agent). Once the skill is loaded in a chat, just ask naturally; you don't need to repeat the prefix.

If the command isn't recognized, ask your agent: "Read the installed echo skill's SKILL.md and show me my options."

## Updating

End any active echo first ("End echo"). Then:

- **Plugin:** `claude plugin update echo`
- **Project install:** pull the repo, then ask your agent to update the installed skill. It backs up the old copy to `echo-backups/` and never touches `echoes/`, `chat-state/` or `echo-drafts/`.

After an update, the agent checks the [changelog](../CHANGELOG.md). If a change would improve echoes you already saved, it names them and asks whether to refresh them. Nothing changes unless you say yes, and a backup is made first.

## Upgrading from `/persona`

Earlier versions installed the skill as `persona` (`/persona`) and stored data in `persona-library/`. Rerun the installer with `--replace-legacy`:

```bash
python3 echo/scripts/install_project.py --host claude --project /path/to/your/project --replace-legacy
```

It moves the old skill folder to `echo-backups/`, installs Echo, and keeps using your existing `persona-library/` and `persona-drafts/`. Nothing is renamed or moved without your consent. The old phrasings ("End persona", "Create an avatar of...") still work.

## Troubleshooting

- **The plugin install command isn't recognized:** update your agent, or use the two-step marketplace commands above.
- **Two copies of the skill:** a manual copy in `.claude/skills/echo/` shadows the plugin. Remove one.
- **The skill can't find your echoes:** tell it where they are ("Use ./echoes for my echoes").
