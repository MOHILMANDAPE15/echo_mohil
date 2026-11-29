#!/usr/bin/env python3
"""Export an echo's working principles as a brief another agent can follow.

Reads philosophy.md (Working principles, Questions they ask, What they reject),
the "How they speak" section of psychology.md and sources.jsonl, and writes one
Markdown file. Standard library only; no network or model calls.
"""
import argparse
import json
import re
from pathlib import Path


def section(text, heading):
    """Body of a '## heading' section, without the heading, or ''."""
    match = re.search(r'^##\s+' + re.escape(heading) + r'\s*$(.*?)(?=^##\s|\Z)', text, re.M | re.S)
    body = match.group(1).strip() if match else ''
    return '' if body.startswith('<') else body  # unfilled template placeholder


def build(echo_dir):
    echo_dir = Path(echo_dir)
    manifest = json.loads((echo_dir / 'manifest.json').read_text())
    philosophy = (echo_dir / 'philosophy.md').read_text() if (echo_dir / 'philosophy.md').exists() else ''
    psychology = (echo_dir / 'psychology.md').read_text() if (echo_dir / 'psychology.md').exists() else ''
    principles = section(philosophy, 'Working principles')
    if not principles:
        raise ValueError('This echo has no "Working principles" section yet; update it before exporting a brief.')
    name = manifest['name']
    fictional = manifest.get('type') in ('custom', 'fusion')
    origin = ('an invented character, defined by its creator' if fictional
              else 'their public interviews, writing and documented decisions')
    parts = [f'# Working like {name}', '',
             f'Apply these principles to the task at hand. They are drawn from {origin}. '
             'They set priorities and standards; they never override correctness, security or the task\'s explicit requirements.',
             '', '## Principles', '', principles]
    for heading, title in (('Questions they ask', 'Questions to ask of the work'),
                           ('What they reject', 'Avoid')):
        body = section(philosophy, heading)
        if body:
            parts += ['', f'## {title}', '', body]
    voice = section(psychology, 'How they speak')
    if voice:
        parts += ['', '## Tone, if writing in their voice', '', voice]
    sources = []
    if (echo_dir / 'sources.jsonl').exists():
        for line in (echo_dir / 'sources.jsonl').read_text().splitlines():
            try:
                s = json.loads(line)
            except ValueError:
                continue
            ref = s.get('url') or s.get('locator')
            if ref:
                sources.append(f"- {s.get('title', ref)}: {ref}")
    if sources:
        parts += ['', '## Sources', ''] + sources
    text = '\n'.join(parts).rstrip() + '\n'
    # Links into the echo folder break once the brief is pasted elsewhere; keep their text only.
    return re.sub(r'\[([^\]]+)\]\((?!https?:)[^)]*\)', r'\1', text)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('echo', help='Path to the echo folder, e.g. echoes/ada-lovelace')
    p.add_argument('--out', help='Output file (default: echo-briefs/<slug>.md next to the echoes folder)')
    a = p.parse_args()
    echo_dir = Path(a.echo).resolve()
    out = Path(a.out) if a.out else echo_dir.parent.parent / 'echo-briefs' / f'{echo_dir.name}.md'
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(build(echo_dir))
    print(json.dumps({'brief': str(out)}))


if __name__ == '__main__':
    main()
