#!/usr/bin/env bash
# One-command local setup: creates the virtualenv on first run, installs dependencies,
# checks for API keys, and starts the app at http://localhost:8501
set -euo pipefail
cd "$(dirname "$0")"

# Python 3.11+ is required (Streamlit 1.67). macOS's built-in python3 is 3.9, so look for a newer one.
ok() { "$1" -c 'import sys; sys.exit(sys.version_info < (3, 11))' 2>/dev/null; }

PY="${PYTHON:-}"
if [ -z "$PY" ]; then
  for cand in python3.13 python3.12 python3.11 python3; do
    if command -v "$cand" >/dev/null 2>&1 && ok "$cand"; then PY="$cand"; break; fi
  done
fi
if [ -z "$PY" ] || ! ok "$PY"; then
  echo "Python 3.11 or newer is required (found: $(python3 --version 2>&1 || echo none))."
  echo "Install it (for example: brew install python@3.12) and run ./run.sh again,"
  echo "or point to one with: PYTHON=/path/to/python3.12 ./run.sh"
  exit 1
fi

# Rebuild a virtualenv left over from an older Python (e.g. a failed first run with 3.9)
if [ -d .venv ] && ! ok .venv/bin/python; then
  echo "Existing .venv uses an older Python; recreating it…"
  rm -rf .venv
fi
if [ ! -d .venv ]; then
  echo "Creating virtualenv (.venv) with $("$PY" --version)…"
  "$PY" -m venv .venv
fi
.venv/bin/pip install -q --upgrade pip
.venv/bin/pip install -q -r requirements.txt

if [ ! -f .env ]; then
  cp .env.example .env
  echo "Created .env from .env.example. Add your GEMINI_API_KEY and OPENAI_API_KEY to it, then run ./run.sh again."
  exit 1
fi

exec .venv/bin/streamlit run app.py
