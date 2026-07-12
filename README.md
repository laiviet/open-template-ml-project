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

## Usage

Activate the virtualenv, then use plain `python`:

```bash
source venv/bin/activate
python -c "import torch; print(torch.__version__)"
```

Or use one of the run scripts, e.g. `runs/r1.sh`, which sources `.env`, creates `venv/` if
missing, activates it, and runs `scripts/hello_world.py`.

Add new dependencies with:

```bash
uv add <package>
```
