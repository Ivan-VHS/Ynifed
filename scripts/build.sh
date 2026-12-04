#!/usr/bin/env bash
set -eo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
PYTHON="python"
if command -v python3 >/dev/null 2>&1; then PYTHON="python3"; fi

"$PYTHON" -m compileall -q src tests
"$PYTHON" -m unittest discover -s tests -v
"$PYTHON" -m ynifed --help >/dev/null

echo "Reaper source contracts checked statically by the unittest stage."

echo "YNIFED_BUILD:PASS"
