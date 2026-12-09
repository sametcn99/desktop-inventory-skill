#!/usr/bin/env python3
"""Generate fictional demonstration output without inspecting the host machine."""

import argparse
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from inventory_core import canonical, record_count, render_readme, validate, verify_readme


def source(data, *, status='ok', note='Fictional fixture, not a machine observation'):
    return {'status': status, 'data': data, 'count': record_count(data), 'notes': [note], 'commands': []}


def example():
    return {
        'format': 2,
        'platform': {'system': 'Linux', 'architecture': 'x86_64'},
        'scope': {
            'account': 'synthetic-demonstration-only',
            'filesystem_exclusions': [],
            'extra_roots': {'appimage_root': [], 'browser_root': [], 'portable_root': [], 'application_root': []},
            'online_metadata': False,
        },
        'sources': {
            'apt': source({
                'items': [
                    {'id': 'example-user-tool', 'version': '1.2.3', 'classification': 'user', 'evidence': 'reviewed-baseline'},
                    {'id': 'example-unverified-tool', 'version': '2.0.0', 'classification': 'candidate', 'evidence': 'installed-source'},
                ],
                'excluded_defaults': ['example-os-component'],
            }),
            'browsers': source([{
                'browser': 'example-chromium', 'scope': 'native', 'profile': 'Default',
                'extensions': [{'id': 'a' * 32, 'name': 'Fictional Extension', 'version': '1.0.0', 'enabled': True}],
                'preferences': {'autofill.profile_enabled': False, 'translate.enabled': True},
                'native_messaging_hosts': [],
            }]),
            'editor-extensions': source({'Example Editor': {'default': [{'id': 'example.publisher-tool', 'version': '3.0.0'}]}}),
            'flatpak': source([]),
            'snap': source([], status='absent'),
            'windows-registry': source([], status='not_applicable'),
            'example-unimplemented-manager': source([], status='unsupported', note='Fictional coverage gap; strict mode would reject it'),
        },
        'limitations': [
            'Entirely synthetic IDs, versions and settings; this file is not a maintainer inventory.',
            'Only a few fictional sources are shown to illustrate the schema, including incomplete coverage.',
            'Counts overlap by source and do not represent a unique application total.',
        ],
    }


INTRO = '''# Synthetic inventory example

Every ID, version and setting in this directory is fictional. Nothing was collected from a computer.
The example deliberately includes `ok`, empty `ok`, `absent`, `not_applicable` and `unsupported`
sources so readers can see how incomplete coverage appears. An actual `--strict` run would reject
its unsupported source; it is not a model of an accepted exhaustive backup.

The date is fixed for reproducibility. `generate_synthetic.py` uses validation and README-rendering
helpers only; it never calls a package manager or reads a user profile. Regenerate with
`python3 -B examples/generate_synthetic.py`, or check with `--check`, from the repository root.

See the [main README](../../README.md) for real collection workflows.
'''


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    data = example()
    validate(data)
    encoded = canonical(data)
    readme = render_readme(INTRO, data, encoded, 'inventory.json', datetime(2026, 12, 9, 12, tzinfo=timezone.utc))
    verify_readme(readme, encoded)
    for name, content in [('inventory.json', encoded), ('README.md', readme)]:
        path = ROOT / 'examples/synthetic' / name
        if args.check:
            if not path.is_file() or path.read_text(encoding='utf-8') != content:
                raise SystemExit(f'Synthetic example differs: {name}')
        else:
            path.write_text(content, encoding='utf-8', newline='\n')
    print('Synthetic example verified' if args.check else 'Synthetic example generated')


if __name__ == '__main__':
    main()
