# data_samples/

A few small example data files, committed directly to git (unlike `data/`, which only tracks
manifests — see [data/README.md](../data/README.md)).

Use this folder for tiny, illustrative samples: a handful of rows/records in whatever format fits
(CSV, JSON, JSONL, parquet, images, etc.) — enough to show the shape of a dataset or to use as
fixtures in tests/examples, not a real dataset. Keep files small (a few KB, not MB+); anything
larger belongs on `$LOCALSSD` per the data handling philosophy in
[CONTRIBUTE.md](../CONTRIBUTE.md).
