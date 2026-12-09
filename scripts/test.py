#!/usr/bin/env python3
"""Run every test suite and validate samples. Cross-platform alternative to scripts/test.sh."""
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]


def main():
    suites = sorted({p.parent for p in (ROOT / 'evaluation').rglob('test_*.py')}, key=lambda p: p.relative_to(ROOT).as_posix())
    status = 0
    for suite in suites:
        label = suite.relative_to(ROOT).as_posix()
        print(f'{label:<30}', end='', flush=True)
        run = subprocess.run([sys.executable, '-B', '-m', 'unittest', 'discover', '-s', str(suite)],
                             cwd=ROOT, capture_output=True, text=True, encoding='utf-8', errors='replace')
        output = (run.stdout + run.stderr).strip()
        if run.returncode == 0:
            print(output.splitlines()[-1] if output else 'OK')
        else:
            print('FAILED')
            if output:
                print(output)
            status = 1
    check = subprocess.run([sys.executable, str(ROOT / 'skills/echo/scripts/validate_library.py'), 'samples'],
                           cwd=ROOT, capture_output=True, text=True, encoding='utf-8', errors='replace')
    if check.returncode == 0:
        print(f'{"samples":<30}valid')
    else:
        print(f'{"samples":<30}FAILED')
        print((check.stdout + check.stderr).strip())
        status = 1
    return status


if __name__ == '__main__':
    sys.exit(main())
