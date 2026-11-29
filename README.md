<p align="center">
  <img src="assets/echo.svg" alt="Echo: conversations grounded in how people actually think and speak" width="100%">
</p>

<p align="center">
  <a href="LICENSE"><img alt="License: MIT" src="https://img.shields.io/badge/license-MIT-5eead4?style=flat-square"></a>
  <a href="https://github.com/romene-dev/echo/actions/workflows/tests.yml"><img alt="Tests" src="https://img.shields.io/github/actions/workflow/status/romene-dev/echo/tests.yml?style=flat-square&label=tests"></a>
  <img alt="Works with Claude Code and Codex" src="https://img.shields.io/badge/works%20with-Claude%20Code%20%7C%20Codex-a78bfa?style=flat-square">
</p>

**Echo** is an agent skill for Claude Code and Codex. Name a public figure and your agent researches their own interviews, writing and decisions, then builds an *echo*: a conversational simulation that reasons from what they actually believe and answers the way they actually talk. You can also invent a character from scratch.

**An echo is an AI simulation, never the real person.** Every echo says so when it starts, keeps its sources on file, and never claims endorsement, private memories or certainty about what someone would say.

<p align="center">
  <img src="assets/demo.svg" alt="An echo of Ada Lovelace answering from her 1843 notes, and a custom hype-friend echo cheering a bug fix" width="100%">
</p>

## Install

**Claude Code** (one command):

```text
/plugin install echo --marketplace romene-dev/echo
```

<details>
<summary>Other ways to install</summary>

**Claude Code, two steps:**

```text
/plugin marketplace add romene-dev/echo
/plugin install echo@echo
```

**Into one project** (Claude Code or Codex). This copies the skill into the project and creates the folders your echoes live in:

```bash
git clone https://github.com/romene-dev/echo.git
python3 echo/scripts/install_project.py --host claude --project /path/to/your/project
```

Use `--host codex` for Codex. Requires Python 3.10+.

**Codex skill installer:**

```text
$skill-installer install https://github.com/romene-dev/echo/tree/main/skills/echo
```

Restart your agent after installing so it picks up the skill. Upgrading from an older `/persona` version? See [setup](docs/setup.md).

</details>

## Use

Type `/echo` (or `$echo` in Codex), then just talk:

```text
Create an echo of Ada Lovelace
Talk to Ada Lovelace
What would you build if you had a modern computer?
Show me your sources for that
End echo
```

More things you can say:

| Say | What happens |
| --- | --- |
| **Create an echo of [name]** | Researches public sources, including how they speak. Add "using only these links" to restrict it. |
| **Create an echo** + any description | Invents a custom character, e.g. "create an old sailor, gruff but fair". Keep adding detail; say "Talk to [name]" to start. |
| **Talk to [name]** | Starts that echo, or switches to it. One echo is active at a time. |
| **Modernize** / **Return to their world** | Lets a historical echo discuss today's world, or brings it back to its own era. |
| **Update [name]** | Adds new evidence through a draft you review before saving. |
| **List echoes** / **Who am I talking to?** | Shows your echoes (and unsaved drafts) or the active one. |
| **End echo** / **Delete [name]** | Back to the normal assistant / remove an echo (recoverably). |

## What makes it different

- **It sounds like them.** Creation studies unscripted interviews for answer length, how they assert things, whether they ask questions back and how they handle rivals. Replies follow that profile instead of a polite assistant voice.
- **It holds their views, not yours.** Unpopular or contested positions stay as the person stated them, with dates and context. No bland consensus answers.
- **Everything is sourced.** Each belief and habit links to a dated source: their own words, documented actions, or clearly labeled third-party reports. Ask for sources any time.
- **It knows its limits.** Echoes start in their own era and say plainly what the evidence doesn't cover instead of filling gaps with stereotypes.
- **Chat never rewrites it.** Talking to an echo can't quietly change who it is. Lasting changes go through an explicit update you approve.

## How an echo is stored

Each echo is a folder of plain Markdown in your project. Nothing is sent anywhere.

```text
echoes/
  ada-lovelace/
    philosophy.md     values, beliefs and how they reason
    psychology.md     decision patterns, plus "How they speak"
    emotions.md       feelings they described or others reported
    experiences.md    key events, linked to evidence
    evidences/
      communication/  interviews and letters, with dates and links
      work/           what they built and did
```

Want to see a finished one first? The [samples](samples/README.md) folder shows two complete, clearly labeled echoes. They are samples only and are never installed for you.

## Fine print

- Echoes of real people are built from public material, or private material you are authorized to use. Echo never asks for passwords or private accounts.
- Echoes keep short excerpts and summaries, not copies of whole articles or transcripts.
- Video works through captions or transcripts. Audio transcription and voice are not supported yet.
- Passing tests confirm structure and routing, not that an echo perfectly captures a person.

## Learn more

[Beginner guide](docs/guide.md) · [Setup and upgrading](docs/setup.md) · [Specification](docs/specification.md) · [Testing](docs/verification.md) · [Changelog](CHANGELOG.md) · [Contributing](CONTRIBUTING.md)

## License

[MIT](LICENSE)
