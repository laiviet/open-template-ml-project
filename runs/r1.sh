#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
ENV_FILE="$ROOT_DIR/.env"
VENV_DIR="$ROOT_DIR/venv"

if [[ -f "$ENV_FILE" ]]; then
    set -a
    source "$ENV_FILE"
    set +a
else
    echo "Warning: $ENV_FILE not found. Copy env.template to .env and fill it in." >&2
fi

if [[ ! -f "$VENV_DIR/bin/activate" ]]; then
    echo "Creating venv at $VENV_DIR..." >&2
    UV_PROJECT_ENVIRONMENT="$VENV_DIR" uv sync --project "$ROOT_DIR"
fi

source "$VENV_DIR/bin/activate"
python "$ROOT_DIR/scripts/hello_world.py"
