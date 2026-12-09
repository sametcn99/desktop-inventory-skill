# Synthetic inventory example

Every ID, version and setting in this directory is fictional. Nothing was collected from a computer.
The example deliberately includes `ok`, empty `ok`, `absent`, `not_applicable` and `unsupported`
sources so readers can see how incomplete coverage appears. An actual `--strict` run would reject
its unsupported source; it is not a model of an accepted exhaustive backup.

The date is fixed for reproducibility. `generate_synthetic.py` uses validation and README-rendering
helpers only; it never calls a package manager or reads a user profile. Regenerate with
`python3 -B examples/generate_synthetic.py`, or check with `--check`, from the repository root.

See the [main README](../../README.md) for real collection workflows.

<!-- inventory-report:start -->
Last backup date — **2026-12-09**

Backup completed at: `2026-12-09T12:00:00+00:00`

Snapshot: [inventory.json](<inventory.json>)
SHA-256: `69e8dc8f175d12d171e430e14e4d38feb6d17960504e3b481558daf8b8904b50`

Coverage: **incomplete**

| Source | Status | Records |
| --- | --- | ---: |
| apt | ok | 2 |
| browsers | ok | 1 |
| editor-extensions | ok | 1 |
| example-unimplemented-manager | unsupported | 0 |
| flatpak | ok | 0 |
| snap | absent | 0 |
| windows-registry | not_applicable | 0 |

Counts describe source records; overlapping sources are not unique application totals.
Unknown installation origin is retained; this is an inventory, not a full data restore.
<!-- inventory-report:end -->
