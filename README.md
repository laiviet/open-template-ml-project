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
uv sync
```

This creates a virtualenv and installs everything pinned in `uv.lock` / declared in `pyproject.toml`.

### 3. Configure environment variables

```bash
cp env.template .env
```

Fill in `.env` with your values (WandB API key, HF token, LLM proxy credentials, etc.) — see `env.template` for details.

## Usage

Run commands inside the project's virtualenv with `uv run`:

```bash
uv run python -c "import torch; print(torch.__version__)"
```

Add new dependencies with:

```bash
uv add <package>
```
