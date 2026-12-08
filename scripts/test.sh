#!/usr/bin/env sh
# Run every test suite. Usage: sh scripts/test.sh
set -e
cd "$(dirname "$0")/.."
PYTHON=${PYTHON:-$(command -v python3 >/dev/null 2>&1 && python3 -c '' >/dev/null 2>&1 && echo python3 || echo python)}
status=0
log=$(mktemp)
for suite in $(find evaluation -name 'test_*.py' -exec dirname {} \; | sort -u); do
  printf '%-30s' "$suite"
  if "$PYTHON" -B -m unittest discover -s "$suite" >"$log" 2>&1; then
    tail -n 1 "$log"
  else
    echo FAILED; cat "$log"; status=1
  fi
done
"$PYTHON" skills/echo/scripts/validate_library.py samples >/dev/null && echo "samples                       valid"
exit $status
