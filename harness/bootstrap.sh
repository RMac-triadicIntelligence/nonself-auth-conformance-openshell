#!/usr/bin/env bash
# Zero-assumption setup for the harness. Safe to rerun. Installs nothing system-wide.
set -euo pipefail
cd "$(dirname "$0")"
PY=${PYTHON:-python3}
command -v "$PY" >/dev/null || { echo "python3 not found. Install Python 3.10+ first."; exit 1; }
"$PY" -m venv .venv
. .venv/bin/activate
python -m pip install --quiet --upgrade pip
python -m pip install --quiet -r requirements.txt
python envcheck.py
echo
echo "Next:  . .venv/bin/activate && python run_all.py reference && python mutate.py"
