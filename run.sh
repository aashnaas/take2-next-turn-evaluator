#!/usr/bin/env bash
# One-command local setup: creates the virtualenv on first run, installs dependencies,
# checks for API keys, and starts the app at http://localhost:8501
set -euo pipefail
cd "$(dirname "$0")"

PY="${PYTHON:-python3}"
if [ ! -d .venv ]; then
  echo "Creating virtualenv (.venv)…"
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
