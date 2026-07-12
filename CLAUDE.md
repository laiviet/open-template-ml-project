# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Repository purpose

This is a starter template for Adobe ML projects, not a finished project. Besides `.gitignore`,
`env.template` (environment variable conventions), and `pyproject.toml` (dependencies, managed with
[UV](https://docs.astral.sh/uv/)), code is split across `src/` (reusable, importable code) and
`scripts/` (entry points you run top to bottom). There are no lint or test commands yet.

`pyproject.toml` has `[tool.uv] package = false` — this project is a collection of scripts/utils,
not a distributable package, so `uv sync` manages the venv/dependencies without trying to build
and install `src/` itself. This also means `src/` is not on Python's import path automatically;
any script that imports from it must add it manually (see `scripts/hello_world.py`):

```python
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
from utils_llm import get_llm_client  # noqa: E402
```

## Commands

```bash
UV_PROJECT_ENVIRONMENT=venv uv sync            # install/update deps into venv/ (not uv's default .venv/)
UV_PROJECT_ENVIRONMENT=venv uv add <package>   # add a dependency (also updates uv.lock)
UV_PROJECT_ENVIRONMENT=venv uv remove <package>
cp env.template .env                           # then fill in WandB/HF/LLM proxy values
./runs/r1.sh                                   # run the hello-world example end to end
```

`UV_PROJECT_ENVIRONMENT=venv` is required on every `uv` command in this repo — without it uv
creates the hidden default `.venv/` instead, which the `runs/` scripts don't look at.

## Architecture

### `src/` vs `scripts/`

- `src/` holds reusable code — functions/classes imported by more than one entry point, or that
  wrap something non-trivial (e.g. `src/utils_llm.py`). Nothing in `src/` should execute on its
  own.
- `scripts/` holds entry points — something you run start to finish to do one thing (train a
  model, download a dataset, call the LLM proxy). `scripts/data/` specifically holds dataset
  download scripts (e.g. `scripts/data/download_gsm8k.py`).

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

To add a new run, copy `runs/r1.sh` to `runs/r2.sh` and change the last line to point at the new
script.

### Data handling: `data/` vs `data_samples/` vs `$LOCALSSD`

Dataset content is never committed to git. The repo only ever tracks two things about a dataset:
the download script and a manifest.

- **`$LOCALSSD`** — where actual data lives (raw downloads, processed splits, checkpoints,
  anything ≥1GB), mirroring the path `$LOCALSSD/data/<dataset_name>/v<version>/...`.
- **`data/<dataset_name>/v<version>/MANIFEST.md`** — the git-tracked manifest for that dataset
  version: source, date created, size/row count, checksum, and what changed from the previous
  version. Treat each version as immutable — cut a new version rather than mutating one in place.
- **`scripts/data/`** — the download script that fetches a dataset onto `$LOCALSSD` (e.g.
  `download_gsm8k.py`, which calls `huggingface_hub.snapshot_download` into
  `$LOCALSSD/data/gsm8k/v1`).
- **`data_samples/`** — the one exception to "no data in git": a handful of small (few-KB) example
  files in any format, committed directly, just to illustrate a dataset's shape or serve as
  test/example fixtures.

Read data paths from `$LOCALSSD`-derived env vars rather than hardcoding absolute paths, so code
works across machines.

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

Current dependencies (`pyproject.toml`): `torch`, `transformers`, `huggingface-hub`, `wandb`,
`openai` (used against `LLM_PROXY_BASE_URL`, see above), `python-dotenv`, `tqdm`, `pillow`, `timm`,
`torchvision`, `boto3`.

## Notes for future work in this repo

- The `.gitignore` is a standard Python template (byte-compiled files, venvs, build artifacts,
  Jupyter checkpoints, etc.) — extend it rather than replacing it wholesale as the project grows.
- Since this repo is a template, avoid committing project-specific secrets or data; `.env`,
  `.venv`/`venv/`, and common cache directories are already excluded.
