# Desktop Inventory Skill

An agent skill and a Python collector for documenting desktop software on **Linux, macOS and Windows**. It inventories applications, package-manager installations, selected plug-ins, browser extensions and a reviewed subset of browser preferences, with explicit source coverage and validation.

Use it to prepare a machine migration, refresh a dotfiles inventory, audit a workstation or compare a setup over time. The agent handles discovery and ambiguous installation evidence; the collector produces repeatable JSON and a dated report.

**Python 3.11+ · standard library only · no package installation required**

[Agent instructions](SKILL.md) · [Platform coverage](references/platforms.md) · [Validation contract](references/validation.md) · [Browser and plug-in scope](references/browsers-and-plugins.md) · [Synthetic output](examples/synthetic/README.md)

## What it produces

Every accepted backup directory contains:

```text
my-backup/
├── inventory.json   # Versioned, deterministic source records
└── README.md        # Backup date/time, SHA-256, source status and counts
```

The JSON records installation source, package/app identity, version and scope where the source provides them. Native package records distinguish confirmed user choices, plausible candidates and unknown origin. Proven OS defaults are recorded separately as exclusions.

The README records the local backup date, completion timestamp with timezone, snapshot checksum and a table of every configured source. Timestamps stay outside the JSON so unchanged software produces no inventory diff. A verification run compares the current machine to the saved JSON and checks the README's date/checksum without modifying either file.

This is a **software inventory and selected-settings backup**. It does not store application binaries, documents, passwords, browsing history, full browser profiles or every extension's internal configuration. It does not reinstall software or provide an automatic restore command. Source records can overlap; their counts are not a unique application total.

The checked-in example is entirely fictional. No maintainer machine inventory is included.

## Quick start without an agent

Clone the skill and write personal output outside its source directory.

### Linux and macOS

```sh
git clone https://github.com/sametcn99/desktop-inventory-skill.git
cd desktop-inventory-skill
python3 --version
python3 -B scripts/collect.py --output ../my-desktop-backup/inventory.json
python3 -B scripts/collect.py --check --output ../my-desktop-backup/inventory.json
```

### Windows PowerShell

```powershell
git clone https://github.com/sametcn99/desktop-inventory-skill.git
Set-Location desktop-inventory-skill
py -3.11 --version
py -3.11 -B scripts/collect.py --output ..\my-desktop-backup\inventory.json
py -3.11 -B scripts/collect.py --check --output ..\my-desktop-backup\inventory.json
```

Use an already installed Python 3.11 or newer (`python`, `python3`, or the appropriate `py -3.x` selector). The collector does not install Python or missing inventory tools. Run as the desktop user whose setup you intend to capture; administrator/root execution changes the account being inspected and is unnecessary for normal use.

Read the source statuses and limitations after the first run. A nonzero exit is a diagnostic, not a reason to discard the previous backup. See [failure handling](#failure-handling-and-troubleshooting).

## Use it as an agent skill

The repository root contains `SKILL.md`, its bundled scripts, references and tests. Keep those directories together when installing or copying the skill.

The simplest approach works without any automatic skill discovery: give your agent the local path to `SKILL.md` and a destination repository. For example:

> Read `/path/to/desktop-inventory-skill/SKILL.md`. Inventory this user's desktop applications, package-manager installs, plug-ins and browser extensions into `/path/to/my-dotfiles/desktop-inventory`. Discover nonstandard profiles and install methods first. Exclude only proven OS defaults, report coverage gaps, and verify the resulting backup. Do not commit or push.

If your agent supports a project skill directory, clone/copy this repository into a directory named `backup-desktop-inventory` inside that directory. For agents configured to discover `.agents/skills`, an example is:

```sh
# Run inside the repository that should expose the skill to your agent.
git clone https://github.com/sametcn99/desktop-inventory-skill.git .agents/skills/backup-desktop-inventory
```

This creates a nested Git checkout; it is not automatically vendored into the parent repository. If you want a tracked copy, deliberately vendor the skill files or use a Git submodule. Do not accidentally commit a nested checkout as though its full contents were tracked.

For a user-wide installation, use your agent's configured user skill directory and the same folder name. Discovery locations and named invocation syntax differ by agent; point directly to `SKILL.md` when needed. The declared skill name is `backup-desktop-inventory`.

When running from the destination repository, resolve the script through the installed skill location:

```sh
python3 -B /absolute/path/to/backup-desktop-inventory/scripts/collect.py \
  --output desktop-inventory/inventory.json
```

The default output is relative to the **current working directory**, not the script directory. Use `--output` to make the destination unambiguous.

### Useful agent requests

- **First backup:** “Use the skill to discover my installation methods, produce a candidate inventory, and explain uncertain user/default classifications.”
- **Refresh:** “Refresh the existing inventory with its documented roots and exclusions; investigate removals before replacing it.”
- **Audit:** “Verify the saved inventory against the current machine without writing files, and report differences.”
- **Migration planning:** “Use the inventory to identify reinstall sources and unsupported settings. Separate installed software from portable-file candidates.”
- **Missing extension/tool:** “Find why this installed item is absent; add the appropriate read-only adapter or profile root and a regression fixture.”
- **Sharing:** “Review the output for sensitive values and source limitations before committing. Do not upload raw browser or plug-in configuration.”

## Coverage

| Area | Implemented sources | Important boundary |
| --- | --- | --- |
| Linux packages | Pacman, APT/dpkg, DNF5/DNF, RPM fallback | Explicit/manual marks alone do not distinguish OS provisioning from user installation |
| Linux application formats | Flatpak, Snap, AppImage, desktop entries, standalone opt directories | Apps can be preinstalled; portable files and orphan launchers are candidates |
| macOS | Homebrew formulae/casks, application bundles, optional existing `mas` | Bundle ID/version and receipt presence do not prove who installed an app |
| Windows | Both HKCU/HKLM uninstall registry views, current-user AppX/MSIX, Scoop, Chocolatey | Machine registrations overlap; other accounts and OEM defaults require separate evidence |
| Optional Windows enrichment | WinGet export with `--online-metadata` | Catalog matching can omit unmatched apps; registry/AppX observations remain the foundation |
| Global tools | npm, pnpm, Bun, pipx, uv, Python user packages, Cargo, Go, mise, Nix, .NET, RubyGems | Active/custom runtime roots and declarative configurations need discovery |
| Browsers | Common Chromium- and Firefox-family profiles on all three OSes; Linux Flatpak/Snap profiles | Nonstandard brands, channels and profile roots may require explicit paths |
| Editors | VS Code-family default/named profiles, Neovim lazy-lock, Zed | Remote/container/portable editor data is not automatically exhaustive |
| Agent/shell plug-ins | Codex, Claude Code, OpenCode, optional Omarchy, GNOME, KDE, Nautilus | App-specific plug-ins outside these registries require an adapter or reviewed supplement |

Detected methods without a complete adapter are reported as `unsupported`, including APK, Zypper, XBPS, Gentoo, rpm-ostree, Guix, MacPorts, Conda, Yarn, asdf, FreeBSD pkg and Safari extension tooling. Their presence checks are hints, not exhaustive discovery. The skill instructs the agent to inspect registries even when the CLI is missing.

See [platforms.md](references/platforms.md) for queries, native scopes, independent cross-checks and primary documentation links. Omarchy integration is optional; it is not a dependency of the skill.

## Common scenarios

### Refresh an existing backup

Use exactly the same baseline and root options as the previous run:

```sh
python3 -B scripts/collect.py --output ../my-dotfiles/desktop-inventory/inventory.json
python3 -B scripts/collect.py --check --output ../my-dotfiles/desktop-inventory/inventory.json
```

Before accepting changed scope or large removals, generate into a new candidate directory and inspect the differences. Use `--accept-removals` only after that review. It does not override failed source protection.

### Require all detected adapters to succeed

```sh
python3 -B scripts/collect.py --strict --output ../candidate/inventory.json
python3 -B scripts/collect.py --strict --check --output ../candidate/inventory.json
```

Strict mode fails for detected `unsupported` and `failed` sources. It cannot prove the absence of unknown installation methods or unscanned directories.

### Exclude actual OS defaults with evidence

An explicit/manual package mark is insufficient: installers and provisioning can set it too. Supply a reviewed baseline for the same machine image/distribution/version. Start from [the fictional baseline shape](examples/baseline.example.json), replacing its evidence and IDs with verified data before using it.

```sh
python3 -B scripts/collect.py \
  --baseline ../my-dotfiles/desktop-baseline.json \
  --output ../my-dotfiles/desktop-inventory/inventory.json
```

The baseline has `defaults` and `user` maps keyed by source name. Explicit reviewed `user` choices override matching defaults. Unknown items remain visible. Never use today's whole installed list as a clean-OS baseline. The [baseline contract](references/validation.md#baseline-format) describes scope, precedence and matching requirements.

### Custom browsers and multiple profiles

Conventional profiles are discovered automatically. Supply a browser data root or direct profile when it lives elsewhere:

```sh
python3 -B scripts/collect.py \
  --browser-root "$HOME/custom-browser-data" \
  --browser-root "$HOME/custom-firefox-profile" \
  --output ../custom-browser-backup/inventory.json
```

On Windows PowerShell, quote paths containing spaces:

```powershell
py -3.11 -B scripts/collect.py `
  --browser-root 'D:\Portable Browser\User Data' `
  --output '..\custom-browser-backup\inventory.json'
```

Use the browser's version/support page to verify the actual profile path. Repeat these options during `--check`. Extension presence without registration does not establish enabled state. The saved browser settings are a strict allowlist; see [browser boundaries](references/browsers-and-plugins.md).

### AppImages, portable applications and custom macOS folders

```sh
# Existing directories only; substitute paths on your machine.
python3 -B scripts/collect.py \
  --appimage-root /mnt/portable/AppImages \
  --portable-root /mnt/portable/tools \
  --output ../portable-backup/inventory.json

# macOS: additional .app bundle location.
python3 -B scripts/collect.py \
  --application-root "$HOME/Work Applications" \
  --output ../mac-backup/inventory.json
```

AppImage discovery verifies file magic. Portable discovery observes executable formats without launching discovered applications. A copied/downloaded file is not automatically a confirmed installation. Missing explicit roots fail argument validation.

### Windows catalog IDs through WinGet

```powershell
py -3.11 -B scripts/collect.py `
  --online-metadata `
  --output '..\windows-backup\inventory.json'
```

This opt-in step may contact configured WinGet sources. It never auto-accepts source agreements. Unmatched applications still need registry/AppX records; WinGet is not a universal installed-app registry. The raw export is temporary and only selected fields enter the inventory.

### A deliberately excluded filesystem subtree

```sh
python3 -B scripts/collect.py \
  --exclude-root /path/to/out-of-scope-directory \
  --output ../scoped-backup/inventory.json
```

Use an existing, reviewed path outside the intended desktop inventory. The exclusion applies to recursive filesystem scans and is recorded in snapshot scope; it does not suppress package/browser registry errors. Document why it is out of scope. Do not use it merely to hide a relevant permission error.

### Diagnostics without replacing a good backup

```sh
python3 -B scripts/collect.py \
  --allow-partial \
  --output ../new-diagnostic-directory/inventory.json
```

The diagnostic directory must be otherwise empty. Failed probes cannot overwrite an accepted snapshot or its README, even by choosing a different JSON filename in the same directory. The diagnostic report marks incomplete coverage. Keep it separate from accepted backups; `--check` cannot certify a failed-source snapshot.

### Multiple machines, accounts, WSL and containers

Use separate output directories, for example `backups/workstation-linux/`, `backups/laptop-macos/` and `backups/windows-user/`. Run inside each intended environment/account. A WSL inventory describes its Linux environment; it does not replace a native Windows inventory. Other user accounts, VMs, remote editors and containers need separate authorized runs.

### Review before migrating from an older format

Generate a fresh candidate, compare installed IDs and classifications against the old snapshot, and inspect each source status. Then rerun against the final destination with `--accept-removals`. Format changes are intentionally blocked by default to avoid silently replacing older evidence.

### Missing plug-in manager or application format

The agent should inspect the installed application's documented registry, add a read-only adapter with fixtures, or create a dated supplemental inventory stating its source, fields, scope and limitations. A supplement does not make an automated unsupported probe pass. Avoid exporting arbitrary app configuration just to capture one setting.

## Command reference

Run `python3 -B scripts/collect.py --help` for the parser's help.

| Option | Purpose |
| --- | --- |
| `--output PATH` | JSON destination; default `./desktop-inventory/inventory.json`; README is in the same directory |
| `--baseline PATH` | Reviewed source-specific default/user IDs and evidence |
| `--browser-root PATH` | Additional browser root/profile; repeatable |
| `--appimage-root PATH` | Additional Linux AppImage search root; repeatable |
| `--portable-root PATH` | Explicit portable-executable root; repeatable |
| `--application-root PATH` | Additional macOS application-bundle root; repeatable |
| `--exclude-root PATH` | Reviewed recursive-scan exclusion; repeatable |
| `--online-metadata` | Enable optional WinGet source matching |
| `--check` | Recollect, compare and verify README without writes |
| `--strict` | Reject detected unsupported or failed sources |
| `--allow-partial` | Write failed-probe diagnostics to a new, otherwise empty output directory |
| `--accept-removals` | Accept reviewed migration/scope change/source loss or a count decrease over 20% |

## Failure handling and troubleshooting

| Result or symptom | Meaning and next step |
| --- | --- |
| `ok` with zero records | The configured probe completed and found none; still review its scope |
| `absent` | Known command/path not found; look for installed data or a custom location |
| `not_applicable` | Different platform or disabled opt-in feature |
| `unsupported` | A detected method needs an adapter or explicit coverage gap; strict mode rejects it |
| `failed` | Access, timeout, command, parser or consistency failure; the previous backup is protected |
| Inventory differs | Compare a new candidate with the saved JSON; do not immediately accept removals |
| Source disappeared / count dropped | Investigate CLI availability, permissions, profiles and actual uninstalls before accepting |
| Browser metadata changed during read | Retry once the profile is stable; do not kill the browser or export its raw profile |
| Protected filesystem subtree | Determine whether it belongs in scope; use an explicit documented exclusion only if appropriate |
| Missing .NET SDK | A runtime can exist without an SDK; the collector falls back to global-tool store metadata |
| pnpm global bin PATH check | Conventional pnpm bins are supplied only to the query subprocess; no `pnpm setup` or shell changes occur |
| README checksum mismatch | Inventory/report may be out of sync; inspect both and rebuild only from a validated candidate |
| `.inventory.lock` already exists | Another writer may be active; confirm it has stopped before removing a stale lock |
| Unexpected tool output/version | Check official docs/local help, add a fixture, and adapt the parser; never reinterpret parse failure as an empty list |

Exit code `0` means the requested operation passed its configured checks. It is not a guarantee of exhaustive coverage. Code `1` indicates collection/validation/mismatch failure; invalid CLI arguments use argparse's exit code `2`. `--allow-partial` can successfully write a clearly incomplete diagnostic report, and non-strict mode can retain unsupported-source reports; always read the statuses.

## Data handling and publication boundaries

The collector uses local queries by default, avoids elevation and package installation, suppresses raw source error contents, and extracts selected fields instead of copying complete configurations. Its validation checks identities, source counts, duplicates, suspicious credential/private-URL fields and full home paths. Those checks are safeguards, not a guarantee that arbitrary custom fields are safe to publish.

Publication uses an exclusive lock and same-directory file replacements with rollback on ordinary failures. JSON and README cannot be crash-atomic as a pair; the checksum catches an interrupted mismatch. The [validation reference](references/validation.md) describes the exact guarantees and limitations.

Store personal inventories in your chosen backup/dotfiles location. This repository ignores common generated-output paths, but `.gitignore` cannot recognize every custom filename or sensitive value. Review your diff before publishing any inventory. An inventory can reveal installed workplace software even without containing credentials.

## Development and tests

```sh
python3 -B -m unittest discover -s tests -v
python3 -B examples/generate_synthetic.py --check
```

The fixture tests exercise parsing, browser roots, baseline classification, privacy boundaries, failure handling, output protection and read-only verification behavior. The CI workflow runs fixtures on Linux, macOS and Windows with Python 3.11 and 3.14. It does **not** read runner-installed applications or validate real end-user software environments. Initial live collection was checked on Linux; Windows/macOS native adapters still need real-world integration feedback.

To add a source, keep reads isolated, use machine-readable output when available, retain scope/version evidence, and distinguish empty data from missing/failed queries. Add malformed/permission/multi-scope fixtures and update the coverage reference. Do not install tools, refresh repositories, execute discovered applications or expand browser fields silently. See [CONTRIBUTING.md](CONTRIBUTING.md).

```text
SKILL.md                  Agent workflow and constraints
scripts/                  Collector, adapters, validation and publication
references/               Platform research and detailed contracts
tests/                    Isolated regression fixtures
examples/                 Fictional output and a baseline template
.github/workflows/        Cross-platform fixture CI
```

This standalone repository began as a copy of the skill in [sametcn99/dotfiles](https://github.com/sametcn99/dotfiles). The dotfiles copy remains independent; this repository does not synchronize or upload anyone's machine inventory.

## License

[MIT](LICENSE).
