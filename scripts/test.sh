#!/usr/bin/env sh
# Run every test suite. Usage: sh scripts/test.sh
set -e
cd "$(dirname "$0")/.."
status=0
log=$(mktemp)
for suite in $(find evaluation -name 'test_*.py' -exec dirname {} \; | sort -u); do
  printf '%-30s' "$suite"
  if python3 -B -m unittest discover -s "$suite" >"$log" 2>&1; then
    tail -n 1 "$log"
  else
    echo FAILED; cat "$log"; status=1
  fi
done
python3 skills/echo/scripts/validate_library.py samples >/dev/null && echo "samples                       valid"
exit $status
