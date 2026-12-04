#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
PYTHON="\${PYTHON:-python}"

"$PYTHON" -m compileall -q src tests
"$PYTHON" -m unittest discover -s tests -v
"$PYTHON" -m ynifed --help >/dev/null

echo "Reaper .rpr contracts: source-level validation completed."
echo "YNIFED_BUILD:PASS"
