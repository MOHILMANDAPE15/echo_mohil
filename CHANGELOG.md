# Changelog

## 1.0.0 (2026-11-30)

First public release.

- **Echo.** Create an echo of a public figure from their own words, or invent a custom character. Talk, switch, update, end and delete with plain requests. Commands: `/echo` in Claude Code, `$echo` in Codex.
- **Natural voice.** Creation researches how the person actually talks from unscripted interviews: answer length, how they assert things, whether they ask questions back, how they handle rivals and criticism. Replies follow that profile instead of a generic assistant voice, with no tacked-on questions, numbered lists in speech or option menus.
- **Evidence first.** Four summary files (philosophy, psychology, emotions, experiences) link to dated, attributed evidence records. Unpopular views are kept as stated; gaps are stated rather than filled.
- **World modes.** Echoes start in their own era. "Modernize" lets them discuss today's world; "return to their world" brings them back.
- **Safe editing.** Creation and updates are drafts you finish explicitly. Ordinary conversation never rewrites a saved echo. Deletion is recoverable.
- **Install anywhere.** Claude Code plugin (`/plugin install echo --marketplace romene-dev/echo`), a project installer for Claude Code and Codex, and the Codex skill installer.
- **Samples.** Two labeled sample echoes in `samples/`, never installed automatically.

### Upgrading from the private `/persona` versions

Rerun the installer with `--replace-legacy`. It backs up the old `persona` skill to `echo-backups/`, installs Echo and keeps using your existing `persona-library/`. Old phrasings ("End persona", "Create an avatar of...") still work. Echoes saved before this release have no speaking-style section; after updating, the agent offers to refresh them, and nothing changes unless you agree.
