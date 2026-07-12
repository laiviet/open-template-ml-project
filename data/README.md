# data/

This folder does **not** hold raw data files — per `env.template`, anything ≥1GB (and in general,
any actual dataset content) belongs on `LOCALSSD`, never in git. What lives here are small,
git-trackable **manifests**: one file per dataset version describing what it is, where it lives,
and how to reproduce/verify it.

## Naming a dataset

```
<dataset_name>/v<version>/
```

- `dataset_name` — short, lowercase, `snake_case` (e.g. `product_reviews`, `image_captions_en`).
- `version` — an integer starting at `1` (`v1`, `v2`, ...). Bump the version any time the content
  changes; never overwrite or mutate an existing version in place. Treat each version as
  immutable once other people/experiments depend on it.

On `LOCALSSD`, mirror the same path, e.g.:

```
$LOCALSSD/data/<dataset_name>/v<version>/...
```

## Manifest file

For each dataset version, add `data/<dataset_name>/v<version>/MANIFEST.md` to this repo (this is
the only thing about a dataset that should be committed) containing:

- **Source** — where the data came from (URL, internal system, query used to generate it).
- **Date created**.
- **Size / row (or file) count**.
- **Checksum** — e.g. `sha256sum` of the archive or of a manifest listing per-file hashes, so
  anyone can verify their local copy on `LOCALSSD` matches what the manifest describes.
- **Changes from the previous version** (if any) — what changed and why a new version was cut.

## Referencing a dataset from code

Read the path from an environment variable or config value built from `LOCALSSD`
(e.g. `f"{os.environ['LOCALSSD']}/data/product_reviews/v3"`) rather than hardcoding an absolute
path, so the same code works across machines.
