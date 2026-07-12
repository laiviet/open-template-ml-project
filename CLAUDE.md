# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Repository purpose

This is a starter template for Adobe ML projects. Besides `.gitignore`, `env.template`
(environment variable conventions), and `pyproject.toml` (dependencies, managed with
[UV](https://docs.astral.sh/uv/)), source code lives under `src/`. There are no lint or test
commands yet.

`pyproject.toml` has `[tool.uv] package = false` — this project is a collection of scripts/utils,
not a distributable package, so `uv sync` manages the venv/dependencies without trying to build
and install `src/` itself.

When more code is added to this repository, update this file with the actual lint/test commands
and architecture notes.

### `src/utils_llm.py`

`get_llm_client()` returns an `openai.OpenAI` client configured from `LLM_PROXY_BASE_URL` /
`LLM_PROXY_API_KEY` (loaded from `.env` via `python-dotenv`). Raises `KeyError` if those env vars
aren't set — copy `env.template` to `.env` and fill them in first.

`scripts/hello_world.py` is a minimal usage example — it adds `src/` to `sys.path`, calls
`get_llm_client()`, and sends one chat completion (model overridable via `LLM_PROXY_MODEL`, default
`gpt-4o-mini`). Run with `uv run python scripts/hello_world.py`.

### `runs/`

Shell entry points for running scripts, e.g. `runs/r1.sh`, which (from the repo root, regardless
of cwd):
1. Sources `.env` — warns and continues if it doesn't exist yet (the underlying script's
   `os.environ[...]` lookups will then raise `KeyError`).
2. Creates the venv at `venv/` (not the uv default `.venv/`) via
   `UV_PROJECT_ENVIRONMENT=venv uv sync` if it doesn't exist yet.
3. Activates `venv/bin/activate` and runs `scripts/hello_world.py` with plain `python` (no
   `uv run`).

## Installation

Dependencies are managed with [UV](https://docs.astral.sh/uv/); see `CONTRIBUTE.md` for setup
steps (install uv, `uv sync`, copy `env.template` to `.env`). Run commands inside the project's
virtualenv with `uv run <command>`; add dependencies with `uv add <package>`.

Current dependencies (`pyproject.toml`): `torch`, `transformers`, `huggingface-hub`, `wandb`,
`openai` (used against `LLM_PROXY_BASE_URL`, see below), `python-dotenv`.

## Environment conventions (from `env.template`)

New projects should copy `env.template` to `.env` (already gitignored) and fill in values. Key
conventions established by the template:

- `ROOT` — where project code lives (e.g. `/home/<user>/project-name`).
- `LOCALSSD` — local SSD mount point; large files (≥1GB) and datasets must be stored here, not in
  the code root or git.
- `WANDB_*` — Weights & Biases experiment tracking config (`WANDB_BASE_URL`, `WANDB_API_KEY`,
  `WANDB_PROJECT`, optionally `WANDB_NAME`/`WANDB_ENTITY`).
- `LLM_PROXY_BASE_URL` / `LLM_PROXY_API_KEY` — used with an OpenAI-compatible client
  (`OpenAI(base_url=..., api_key=...)`) to call an internal LLM proxy rather than hitting
  provider APIs directly.
- `HF_TOKEN`, `HF_HOME`, `HF_HUB_CACHE`, `TRANSFORMERS_CACHE` — Hugging Face auth and caching,
  pointed at `LOCALSSD` to keep large model/dataset downloads off the code volume.

## Notes for future work in this repo

- The `.gitignore` is a standard Python template (byte-compiled files, venvs, build artifacts,
  Jupyter checkpoints, etc.) — extend it rather than replacing it wholesale as the project grows.
- Since this repo is a template, avoid committing project-specific secrets or data; `.env`,
  `.venv`/`venv/`, and common cache directories are already excluded.
