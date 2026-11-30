#!/usr/bin/env python3
"""Check Table 7 frequencies using the notebook's shap_rank_stability.csv."""
from __future__ import annotations

import argparse
import csv
from decimal import Decimal
import hashlib
import io
import json
from pathlib import Path
from tempfile import TemporaryDirectory

NOTEBOOK_OUTPUT = Path('shap_rank_stability.csv')
ARCHIVE_INPUT = Path(__file__).with_name('archived_rank_input.csv')
ARCHIVE_DIGEST = 'c15c425c9e63526d059fdc3d81c29ebbd14872ccac1f0af6e02db00fe5307d4f'
TOP_FIELDS = [f'top{k}_freq' for k in (1, 2, 3)]
EXACT_FIELDS = [f'exact_rank{k}_freq' for k in (1, 2, 3)]
CUMULATIVE_FIELDS = [f'cumulative_top{k}_freq' for k in (1, 2, 3)]
# Table 7 reports the frequencies of ranking first and of ranking in the top three.
EXPECTED = {'PSC': ('0.565', '1.000'), 'SE': ('0.320', '1.000'), 'EPA': ('0.115', '1.000'),
            'AGE': ('0.000', '0.000'), 'PHLE': ('0.000', '0.000'), 'GENDER': ('0.000', '0.000')}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input', type=Path, help='notebook rank CSV (default: shap_rank_stability.csv in the current directory)')
    parser.add_argument('--output', type=Path, required=True, help='new output directory')
    args = parser.parse_args()
    source = args.input
    if source is None:
        source = ARCHIVE_INPUT if not NOTEBOOK_OUTPUT.exists() and ARCHIVE_INPUT.is_file() else NOTEBOOK_OUTPUT
    if not source.is_file():
        parser.error('Run the analysis notebook, then pass its shap_rank_stability.csv file with --input.')

    raw = source.read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    archived = digest == ARCHIVE_DIGEST
    reader = csv.DictReader(io.StringIO(raw.decode('utf-8-sig'), newline=''))
    fields = reader.fieldnames or []
    exact_inputs = TOP_FIELDS if archived else EXACT_FIELDS
    required = {'feature', *TOP_FIELDS, *exact_inputs}
    if len(fields) != len(set(fields)) or not required.issubset(fields):
        raise ValueError('Expected the notebook CSV with exact and cumulative frequencies for ranks 1, 2 and 3.')

    # For the checksum-identified archive, the old top{k} columns contain exact frequencies.
    labels = dict(zip(TOP_FIELDS, EXACT_FIELDS)) if archived else {}
    source_fields = [name for name in fields if archived or name not in TOP_FIELDS]
    output_fields = [labels.get(name, name) for name in source_fields] + CUMULATIVE_FIELDS
    rows = list(reader)
    if len(rows) != len(EXPECTED) or {row['feature'] for row in rows} != set(EXPECTED):
        raise ValueError('Expected one row for each of the six manuscript predictors.')

    converted = []
    for row in rows:
        feature = row['feature']
        result = {labels.get(name, name): row[name] for name in source_fields}
        cumulative = Decimal(0)
        for exact, top, field in zip(exact_inputs, TOP_FIELDS, CUMULATIVE_FIELDS):
            value = Decimal(row[exact])
            if not value.is_finite() or not 0 <= value <= 1 - cumulative:
                raise ValueError(f'Invalid exact-rank frequency for {feature}: {exact}')
            cumulative += value
            if not archived and cumulative != Decimal(row[top]):
                raise ValueError(f'{feature}: the recorded {top} differs from the sum of exact-rank frequencies.')
            result[field] = str(cumulative)
        observed = (Decimal(result[CUMULATIVE_FIELDS[0]]), cumulative)
        if observed != tuple(map(Decimal, EXPECTED[feature])):
            raise ValueError(f'Top-1 or Top-3 frequency differs from Table 7 for {feature}.')
        converted.append(result)

    output = args.output.resolve()
    if output.exists():
        raise FileExistsError(f'Use a new output directory: {output}')
    output.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=output.parent) as tmp:
        stage = Path(tmp) / 'results'
        stage.mkdir()
        name = 'archived_rank_summary_explicit_fields.csv' if archived else 'rank_summary_explicit_fields.csv'
        target = stage / name
        with target.open('w', encoding='utf-8-sig', newline='') as stream:
            writer = csv.DictWriter(stream, fieldnames=output_fields)
            writer.writeheader()
            writer.writerows(converted)
        status = 'deterministic_archive_reconciliation_complete' if archived else 'notebook_rank_verification_complete'
        manifest = {'status': status, 'source_csv': str(source.resolve()),
                    'source_sha256': digest, 'output_sha256': hashlib.sha256(target.read_bytes()).hexdigest(),
                    'script_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                    'n_summary_rows': len(converted), 'original_bootstrap_iterations': 200,
                    'operation': 'Cumulative top-k is the sum of exact-rank frequencies through k.',
                    'ranking_rule': 'Original dense ranking retained', 'original_file_changed': False,
                    'new_models_or_SHAP_or_bootstrap_run': False,
                    'current_paper_top1_and_top3_values_match': True}
        (stage / 'run_manifest.json').write_text(json.dumps(manifest, indent=2) + '\n', encoding='utf-8')
        stage.rename(output)
    print(json.dumps({'status': status, 'output': str(output)}, ensure_ascii=False))


if __name__ == '__main__':
    main()
