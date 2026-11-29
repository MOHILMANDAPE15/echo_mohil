# Changelog

## 1.0.0 (2026-11-30)

First public release.

- **Echo.** Build an echo of a great engineer, designer, athlete or founder from their own words, or invent a custom character, then put it to work. Commands: `/echo` in Claude Code, `$echo` in Codex.
- **Work mode.** "Ask [name] to review this", "How would [name] plan this?", "Ask [name] to coach me", and panels of several echoes. Reviews point at exact lines or elements; correctness and your requirements always come first.
- **Briefs.** "[Name]'s principles as a brief" writes their working principles, questions and anti-patterns to `echo-briefs/` for other agents, plans or CLAUDE.md.
- **Working principles.** Every echo stores the rules the person actually works by, linked to dated sources.
- **Natural voice.** Creation researches how the person actually talks from unscripted interviews: answer length, how they assert things, whether they ask questions back, how they handle rivals and criticism. Replies follow that profile instead of a generic assistant voice, with no tacked-on questions, numbered lists in speech or option menus.
- **Evidence first.** Four summary files (philosophy, psychology, emotions, experiences) link to dated, attributed evidence records. Unpopular views are kept as stated; gaps are stated rather than filled.
- **World modes.** Echoes start in their own era. "Modernize" lets them discuss today's world; "return to their world" brings them back.
- **Safe editing.** Creation and updates are drafts you finish explicitly. Ordinary conversation never rewrites a saved echo. Deletion is recoverable.
- **Install anywhere.** Claude Code plugin (`/plugin install echo --marketplace romene-dev/echo`), a project installer for Claude Code and Codex, and the Codex skill installer.
- **No disclaimers in the way.** Echoes start straight in character; a sincere "are you real?" always gets a truthful answer.
- **Samples.** Two labeled sample echoes in `samples/`, never installed automatically.

### Upgrading from the private `/persona` versions

Rerun the installer with `--replace-legacy`. It backs up the old `persona` skill to `echo-backups/`, installs Echo and keeps using your existing `persona-library/`. Old phrasings ("End persona", "Create an avatar of...") still work. Echoes saved before this release have no speaking-style section; after updating, the agent offers to refresh them, and nothing changes unless you agree.
