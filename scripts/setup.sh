#!/usr/bin/env sh
set -eu

SCRIPT_DIR=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
REPO_ROOT=$(dirname -- "$SCRIPT_DIR")
cd "$REPO_ROOT"

PYTHON_BIN=${CAMUNDA_QUEST_PYTHON:-python3}
if ! command -v "$PYTHON_BIN" >/dev/null 2>&1; then
  echo "Python 3.11 or newer was not found." >&2
  exit 1
fi

"$PYTHON_BIN" -c 'import sys; raise SystemExit(0 if sys.version_info >= (3, 11) else 1)' || {
  echo "Camunda Quest Academy requires Python 3.11 or newer." >&2
  exit 1
}

"$PYTHON_BIN" -m venv .venv
.venv/bin/python -m pip install --upgrade pip
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m pip install -r requirements-dev.txt

if [ ! -f .env ]; then
  cp .env.example .env
fi

.venv/bin/python -m app.scripts.init_db
.venv/bin/python -m app.seed.load

echo "Setup complete. Start with: .venv/bin/python -m uvicorn app.main:app"
