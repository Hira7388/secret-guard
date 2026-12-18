#!/usr/bin/env bash
# Pick a working Python 3 (python3, then python) and run guard.py with the hook JSON on stdin.
# On Windows, `python3` is often a Microsoft Store stub that exists but fails to run, so test it first.
dir="$(cd "$(dirname "$0")" && pwd)"
for py in python3 python; do
  if command -v "$py" >/dev/null 2>&1 && "$py" -c "import sys; sys.exit(0 if sys.version_info[0] == 3 else 1)" >/dev/null 2>&1; then
    exec "$py" "$dir/guard.py"
  fi
done
echo "secret-guard: Python 3 not found, check skipped. (Python 3를 찾지 못해 검사를 건너뜁니다.)" >&2
exit 0
