# template-adobe-ml-project

Starter template for Adobe ML projects.

## Setup

### 1. Install uv

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

See the [uv installation docs](https://docs.astral.sh/uv/getting-started/installation/) for other install methods.

### 2. Install dependencies

```bash
UV_PROJECT_ENVIRONMENT=venv uv sync
```

This creates a virtualenv at `venv/` (instead of uv's default `.venv/`) and installs everything
pinned in `uv.lock` / declared in `pyproject.toml`.

### 3. Configure environment variables

```bash
cp env.template .env
```

Fill in `.env` with your values (WandB API key, HF token, LLM proxy credentials, etc.) — see `env.template` for details.

## Downloading data

Sample scripts that download datasets into `$LOCALSSD` live under `scripts/data/`, e.g.:

```bash
source venv/bin/activate
python scripts/data/download_gsm8k.py
```

See [data/README.md](data/README.md) for the dataset naming/versioning convention these scripts follow.
Small example files (any format) live in [data_samples/](data_samples/README.md) and are committed
directly to git.

## Usage

Add new entry points as scripts in `runs/`, then run them directly, e.g.:

```bash
./runs/r1.sh
```

Each run script sources `.env`, creates `venv/` if missing, activates it, and runs its target
script (see `runs/r1.sh` for the pattern to copy).
