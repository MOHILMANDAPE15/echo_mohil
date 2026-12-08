#!/usr/bin/env python3
"""Copy this reviewed skill into a chosen project without overwriting a skill."""
import argparse
import datetime
from pathlib import Path
import shutil
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('--project',required=True,type=Path)
p.add_argument('--host',required=True,choices=['codex','claude'])
p.add_argument('--replace-legacy',action='store_true',
               help='Move an older /persona install into echo-backups/ and install /echo in its place')
a=p.parse_args()
project=a.project.resolve()
if not project.is_dir():p.error('Project must already exist')
source=Path(__file__).resolve().parents[1]/'skills'/'echo'
skills=project/('.agents' if a.host=='codex' else '.claude')/'skills'
target=skills/'echo'
legacy=skills/'persona'
if target.exists():p.error('The Echo skill is already installed here; review updates explicitly')
if legacy.exists() and not a.replace_legacy:
    p.error(f'An older version is installed at {legacy} (the /persona command). '
            'Rerun with --replace-legacy to move it into echo-backups/ and install /echo. '
            'Saved echoes are not touched either way.')
backup=None
if legacy.exists():
    backup=project/'echo-backups'/f'persona-skill-{datetime.date.today().isoformat()}'
    if backup.exists():p.error(f'Backup folder already exists: {backup}')
    backup.parent.mkdir(exist_ok=True)
    shutil.move(str(legacy),str(backup))
try:
    shutil.copytree(source,target,ignore=shutil.ignore_patterns('__pycache__','*.pyc'))
except Exception:
    if backup:shutil.move(str(backup),str(legacy))  # restore the old command on failure
    raise
# User data lives in the project root, never inside the installed skill folder,
# so replacing the skill later cannot touch saved echoes, chat state or drafts.
# Projects from before the rename keep their existing folders; nothing is moved.
library='persona-library' if (project/'persona-library').is_dir() and not (project/'echoes').exists() else 'echoes'
drafts='persona-drafts' if (project/'persona-drafts').is_dir() and not (project/'echo-drafts').exists() else 'echo-drafts'
for folder in (library,'chat-state',drafts):
    (project/folder).mkdir(exist_ok=True)
print(f'Echo is installed in {target}.')
if backup:print(f'The older /persona skill was moved to {backup}. Use /echo from now on.')
print(f'Your echoes will be saved in {project / library}. Private chat state and drafts go in chat-state/ and {drafts}/.')
print(f'Keep chat-state/, {drafts}/ and echo-backups/ out of version control.')
invocation = '$echo help' if a.host == 'codex' else '/echo help'
print(f'Next step for the user: start a new chat in this project and type {invocation}.')
print()
print((target/'templates/welcome.txt').read_text(encoding='utf-8'),end='')
