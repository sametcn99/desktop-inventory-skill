# Contributing

Keep changes testable without installing applications or reading a contributor's private profile. Bugs involving a real package manager should include its OS/version, the source status, and a minimal fictional fixture reproducing the failure. Do not attach browser profiles, raw tool logs with credentials, or personal inventory dumps.

## Local validation

Use Python 3.11+; the collector and tests use the standard library.

```sh
python3 -B -m unittest discover -s tests -v
python3 -B examples/generate_synthetic.py --check
```

On Windows, substitute your installed Python command, such as `py -3.11`. The CI matrix runs these fixture checks on three OSes. A fixture pass is not evidence that every native package manager was tested live.

## Adding an adapter

1. Identify a read-only local registry or installed-items query in primary documentation. Avoid elevated queries, installs, repository refreshes, MSI repair queries and arbitrary application execution.
2. Preserve source-specific identity, version and scope. Separate installation evidence from user/default attribution; keep unknowns visible. Do not deduplicate across managers by display name.
3. Distinguish absent, empty, unsupported and failed sources. Handle permission failures, timeouts, malformed JSON and changing metadata explicitly.
4. Select non-secret fields. Never forward whole configs, repository URLs, uninstall commands, account data, browser storage or raw stderr into the snapshot.
5. Add fixtures for ordinary records, scope/version variants, malformed input and access/query failure. Extend publication tests if your change affects accepted output.
6. Update `references/platforms.md`, applicable browser/validation documentation, the README coverage table and examples when the public contract changes.

## Output and examples

Keep the inventory format deterministic. Schema changes must preserve the migration review guard. Never weaken the failed-source overwrite protection to make a collection pass.

`examples/generate_synthetic.py` is an offline fixture generator: it calls validation/rendering helpers, not source collectors. To intentionally update the fictional example, run it without `--check`, inspect the diff, then verify it again. No real package list or browser profile belongs in `examples/`.

Changes to browser allowlists need a regression fixture with representative sensitive neighboring fields. An extension's presence is not proof of enabled state, and an install receipt is not proof of a human user's choice.
