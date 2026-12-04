#!/usr/bin/env bash
set -eo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
PYTHON="python"
if command -v python3 >/dev/null 2>&1; then PYTHON="python3"; fi

"$PYTHON" -m compileall -q src tests
"$PYTHON" -m unittest discover -s tests -v
"$PYTHON" -m ynifed --help >/dev/null

if ! "$PYTHON" -c "from reaper.parser import parse" >/dev/null 2>&1; then
  if [ "$YNIFED_REQUIRE_REAPER" = "1" ]; then
    echo "Reaper parser is required but was not found." >&2
    exit 1
  fi
  echo "Reaper source syntax stage skipped: parser not installed."
else
  echo "Reaper source syntax checked by the unittest stage."
fi

echo "YNIFED_BUILD:PASS"
