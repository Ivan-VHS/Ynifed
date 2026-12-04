#!/usr/bin/env bash
set -eo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
DB="$YNIFED_DB"
if [ -z "$DB" ]; then DB="ynifed.db"; fi
OUTPUT="$1"
if [ -z "$OUTPUT" ]; then OUTPUT="backups/ynifed-$(date -u +%Y%m%dT%H%M%SZ).db"; fi
python -m ynifed backup --db "$DB" --output "$OUTPUT"
