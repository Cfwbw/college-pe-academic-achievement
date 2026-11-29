#!/usr/bin/env python3
"""Relabel saved exact-rank proportions and add cumulative fields.

No model training, SHAP calculation or bootstrap. Original files are read only.
"""
from __future__ import annotations

import argparse
import csv
from decimal import Decimal
import hashlib
import json
from pathlib import Path

INPUT = Path(__file__).with_name('archived_rank_input.csv')
EXPECTED_DIGEST = 'c15c425c9e63526d059fdc3d81c29ebbd14872ccac1f0af6e02db00fe5307d4f'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    output = args.output.resolve()
    digest = hashlib.sha256(INPUT.read_bytes()).hexdigest()
    if digest != EXPECTED_DIGEST:
        raise ValueError('Archived input changed; review the source before use.')
    with INPUT.open(encoding='utf-8-sig', newline='') as stream:
        reader = csv.DictReader(stream)
        fields = reader.fieldnames
        rows = list(reader)
    rename = {f'top{k}_freq': f'exact_rank{k}_freq' for k in (1, 2, 3)}
    output_fields = [rename.get(f, f) for f in fields] + [f'cumulative_top{k}_freq' for k in (1, 2, 3)]
    expected = {'PSC': ('0.565', '1.000'), 'SE': ('0.320', '1.000'), 'EPA': ('0.115', '1.000'),
                'AGE': ('0.000', '0.000'), 'PHLE': ('0.000', '0.000'), 'GENDER': ('0.000', '0.000')}
    converted = []
    for row in rows:
        result = {rename.get(k, k): value for k, value in row.items()}
        values = [Decimal(row[f'top{k}_freq']) for k in (1, 2, 3)]
        assert all(0 <= value <= 1 for value in values) and sum(values) <= 1
        for k in (1, 2, 3):
            result[f'cumulative_top{k}_freq'] = str(sum(values[:k]))
        first, third = expected[row['feature']]
        assert Decimal(result['cumulative_top1_freq']) == Decimal(first)
        assert Decimal(result['cumulative_top3_freq']) == Decimal(third)
        converted.append(result)
    assert len(converted) == 6 and {r['feature'] for r in converted} == set(expected)
    output.mkdir(parents=True, exist_ok=False)
    target = output / 'archived_rank_summary_explicit_fields.csv'
    with target.open('w', encoding='utf-8-sig', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=output_fields)
        writer.writeheader()
        writer.writerows(converted)
    manifest = {'status': 'deterministic_archive_reconciliation_complete', 'source_csv': str(INPUT),
                'source_sha256': digest, 'output_sha256': hashlib.sha256(target.read_bytes()).hexdigest(),
                'script_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                'n_summary_rows': 6, 'original_bootstrap_iterations': 200,
                'operation': 'Rename original rank==k fields; cumulative_topk is the sum of exact_rank1 through exact_rankk',
                'ranking_rule': 'Original dense ranking retained', 'original_file_changed': False,
                'new_models_or_SHAP_or_bootstrap_run': False,
                'current_paper_top1_and_top3_values_match': True}
    assert hashlib.sha256(INPUT.read_bytes()).hexdigest() == digest
    (output / 'run_manifest.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps({'status': manifest['status'], 'output': str(output)}, ensure_ascii=False))


if __name__ == '__main__':
    main()
