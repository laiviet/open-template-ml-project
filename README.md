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

Add new entry points as scripts in `runs/`, then run them directly, e.g.:

```bash
./runs/r1.sh
```

Each run script sources `.env`, creates `venv/` if missing, activates it, and runs its target
script (see `runs/r1.sh` for the pattern to copy).

## Adding dependencies

Use `uv add` rather than editing `pyproject.toml` by hand — it updates `pyproject.toml`,
re-resolves `uv.lock`, and installs into `venv/` in one step:

```bash
UV_PROJECT_ENVIRONMENT=venv uv add <package>            # latest compatible
UV_PROJECT_ENVIRONMENT=venv uv add "requests==2.32.3"    # exact pin
UV_PROJECT_ENVIRONMENT=venv uv add "requests>=2.31,<3"   # version range
UV_PROJECT_ENVIRONMENT=venv uv add "transformers[torch]" # with extras
UV_PROJECT_ENVIRONMENT=venv uv add --group dev pytest    # dev-only dependency
```

To remove one:

```bash
UV_PROJECT_ENVIRONMENT=venv uv remove <package>
```

Commit both `pyproject.toml` and `uv.lock` afterwards so everyone's `uv sync` installs the same
versions.
