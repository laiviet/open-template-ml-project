![logo](assets/logo.png)

# Contributing to this repo

This guide walks through setting up and using this repo, assuming you've never used `uv` (a
Python package/environment manager) before. Follow the steps in order.

## 1. Install uv

`uv` replaces `pip` + `venv` for this project — it installs Python packages and manages the
virtual environment (an isolated folder of installed packages, so this project's dependencies
don't clash with anything else on your machine).

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

See the [uv installation docs](https://docs.astral.sh/uv/getting-started/installation/) if you're
not on macOS/Linux or the command above doesn't work.

## 2. Install dependencies

From the repo root, run:

```bash
UV_PROJECT_ENVIRONMENT=venv uv sync
```

This reads `pyproject.toml` and `uv.lock`, creates a virtual environment in a folder called
`venv/`, and installs every dependency the project needs into it. You only need to do this
once (and again any time dependencies change).

We set `UV_PROJECT_ENVIRONMENT=venv` so the folder is named `venv/` — by default uv would name it
`.venv/` (a hidden folder), but this repo's scripts expect `venv/`.

### Adding a new dependency

If your code needs a package that isn't installed yet, don't edit `pyproject.toml` by hand — use
`uv add`, which updates `pyproject.toml`, re-resolves `uv.lock`, and installs the package into
`venv/`, all in one step:

```bash
UV_PROJECT_ENVIRONMENT=venv uv add <package>            # latest compatible version
UV_PROJECT_ENVIRONMENT=venv uv add "requests==2.32.3"    # exact version
UV_PROJECT_ENVIRONMENT=venv uv add "requests>=2.31,<3"   # version range
UV_PROJECT_ENVIRONMENT=venv uv add "transformers[torch]" # with extras
UV_PROJECT_ENVIRONMENT=venv uv add --group dev pytest    # only needed for development/testing
```

To remove a dependency:

```bash
UV_PROJECT_ENVIRONMENT=venv uv remove <package>
```

After adding or removing a dependency, commit both `pyproject.toml` and `uv.lock` so everyone else
gets the same versions when they run `uv sync`.

## 3. Configure environment variables

Copy the template file and fill in your own values:

```bash
cp env.template .env
```

Open `.env` in an editor and fill in your WandB API key, Hugging Face token, LLM proxy
credentials, etc. — see the comments in `env.template` for what each variable is for. `.env` is
gitignored, so your personal credentials never get committed.

## 4. Running things

Code that you want to run lives in `scripts/` (e.g. `scripts/hello_world.py`), and the way you
*run* it is through a small shell script in `runs/` (e.g. `runs/r1.sh`). Each run script:

1. Loads your `.env` file so the script has access to your credentials/config.
2. Creates the `venv/` virtual environment if it doesn't exist yet.
3. Activates that virtual environment.
4. Runs the target Python script.

To try the example:

```bash
./runs/r1.sh
```

### Adding your own run

1. Add your Python code under `scripts/` (or `src/` if it's a reusable utility, like
   `src/utils_llm.py`).
2. Copy `runs/r1.sh` to a new file, e.g. `runs/r2.sh`, and change the last line to point at your
   new script.
3. Make it executable and run it:

```bash
chmod +x runs/r2.sh
./runs/r2.sh
```

## 5. Where to put code: `scripts/` vs `src/`

- `src/` is for **reusable code** — functions/classes imported by more than one script, or that
  wrap something non-trivial (e.g. `src/utils_llm.py` builds the LLM proxy client). Nothing in
  `src/` should run on its own; it should just define things other code imports.
- `scripts/` (and `scripts/data/`) is for **entry points** — a script you actually run, top to
  bottom, to do one thing (train a model, download a dataset, run the hello-world example). These
  import whatever they need from `src/`.

This project is intentionally not an installable Python package (`[tool.uv] package = false` in
`pyproject.toml`), so `src/` isn't on Python's import path automatically. Scripts that need it add
it themselves, e.g. `scripts/hello_world.py`:

```python
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from utils_llm import get_llm_client
```

Copy this pattern in any new script that needs to import from `src/`.

## 6. Data handling philosophy

**Never commit dataset content to git.** Git is for code; it isn't built for large binary files,
and every clone of this repo would have to download every version of every dataset ever added,
forever. Instead:

- Actual data — raw downloads, processed splits, model checkpoints, anything ≥1GB — lives on
  `$LOCALSSD` (see `env.template`), not in the repo.
- The repo only tracks two things about a dataset: the **download script** (under
  `scripts/data/`, e.g. `scripts/data/download_gsm8k.py`) that fetches it, and a **manifest**
  (`data/<dataset_name>/v<version>/MANIFEST.md`) that describes it — source, date, size,
  checksum. The manifest is what makes a dataset reproducible without shipping its bytes.
- Treat each dataset version as immutable. If the data changes, cut a new version (`v2`, `v3`,
  ...) rather than overwriting `v1` in place — anything already using `v1` (a training run, a
  paper, a teammate's experiment) should keep working unchanged.

See [data/README.md](data/README.md) for the exact naming convention and manifest format.

The one exception is [data_samples/](data_samples/README.md), for a handful of small (few-KB)
example files in any format — enough to show a dataset's shape or serve as test/example fixtures,
not real data.
