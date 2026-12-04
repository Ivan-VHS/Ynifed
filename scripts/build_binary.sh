#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

python -m pip install --upgrade pyinstaller
pyinstaller --clean --noconfirm --onefile --paths src --name ynifed ynifed_launcher.py
./dist/ynifed --version
