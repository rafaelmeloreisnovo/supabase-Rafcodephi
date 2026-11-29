# SPDX-License-Identifier: Apache-2.0
"""Map migration names to known overlay sources; no database or network access."""
import argparse
import json
import re
from pathlib import Path


def reconcile(migrations, rules):
    if not isinstance(rules, dict) or any(
        not isinstance(k, str) or not re.fullmatch(r'[a-zA-Z0-9_]{1,200}', k)
        or not isinstance(v, str) or not re.fullmatch(r'[a-zA-Z0-9_.-]{1,180}\.sql', v)
        or v.startswith('.') for k, v in rules.items()
    ):
        raise ValueError('invalid rule mapping')
    if not isinstance(migrations, list):
        raise ValueError('migrations must be a list')
    rows, seen = [], set()
    for item in migrations:
        if not isinstance(item, dict):
            raise ValueError('invalid migration record')
        version, name = item.get('version'), item.get('name')
        if not isinstance(version, str) or not re.fullmatch(r'[0-9]{14}', version):
            raise ValueError('invalid migration version')
        if not isinstance(name, str) or not re.fullmatch(r'[a-zA-Z0-9_]{1,200}', name):
            raise ValueError('invalid migration name')
        if version in seen:
            raise ValueError('duplicate migration version')
        seen.add(version)
        source = rules.get(name)
        rows.append({'version': version, 'name': name,
                     'source_candidate': 'rafcodephi/governance/sql/' + source if source else None,
                     'state': 'NAME_MATCH_ONLY' if source else 'TOKEN_VAZIO_SOURCE_REF',
                     'ddl_equivalence': 'NOT_TESTED', 'claim_allowed': False})
    rows.sort(key=lambda row: row['version'])
    return {'schema': 'rafcodephi.migration_crosswalk.v1', 'total': len(rows),
            'name_matches': sum(row['source_candidate'] is not None for row in rows),
            'rows': rows, 'claim_allowed': False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('inventory', type=Path, help='Local authorized JSON migration inventory')
    parser.add_argument('rules', type=Path, help='Local reviewed mapping of names to SQL filenames')
    args = parser.parse_args()
    data = json.loads(args.inventory.read_text(encoding='utf-8'))
    print(json.dumps(reconcile(data['migrations'], json.loads(args.rules.read_text(encoding='utf-8'))), indent=2, ensure_ascii=False))


if __name__ == '__main__':
    main()
