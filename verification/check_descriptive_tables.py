"""Verify Tables 1–3 and, for the reviewed item workbook, raw Cronbach's alpha.

Requires Python 3.10+ and, for XLSX input, openpyxl. Reads participant records in
memory and prints aggregate results. It writes no files.
Usage: python3 check_descriptive_tables.py --data PATH
"""
import argparse
import csv
import math
import statistics
from collections import Counter
from itertools import combinations, groupby
from pathlib import Path

PARENT = "parents highest level of education"
MEASURES = ["age", "SE", "PSC", "EPA", "AA"]
# Item prefixes, item counts and independently verified raw alphas (nine decimals)
# in the reviewed 58-column workbook. These values are workbook-specific.
ITEM_SCALES = {
    "SE": ("S", 8, 0.947574582),
    "PSC": ("P", 40, 0.960010937),
    "EPA": ("EPA", 3, 0.737419803),
}

# Expected values transcribed from the manuscript, Git revision 1847e28.
# Six AA summary entries are n, mean, sample SD, median, Q1 and Q3.
AA_GROUPS = {
    ("gender", "male"): (198, 88.16, 7.41, 90, 84, 93.75),
    ("gender", "female"): (172, 84.90, 7.90, 85, 80, 91),
    (PARENT, "Primary Education"): (22, 85.50, 7.16, 86.5, 81.25, 89.50),
    (PARENT, "Lower Secondary Education"): (121, 86.25, 7.45, 86, 82, 92),
    (PARENT, "Upper Secondary Education"): (103, 87.90, 7.90, 90, 82.50, 93),
    (PARENT, "Post-Secondary Education or Vocational Education"): (56, 85.36, 8.95, 86.50, 80, 92.25),
    (PARENT, "Bachelor’s Degree Education"): (60, 86.67, 7.49, 87, 80, 92),
    (PARENT, "Graduate or Postgraduate Education"): (8, 88.38, 6.76, 89, 83, 92.25),
}
SPEARMAN = {
    ("age", "SE"): .1106, ("age", "PSC"): .1375, ("age", "EPA"): .2183, ("age", "AA"): .0864,
    ("SE", "PSC"): .8266, ("SE", "EPA"): .7404, ("SE", "AA"): .8513,
    ("PSC", "EPA"): .7534, ("PSC", "AA"): .8650, ("EPA", "AA"): .8467,
}


def midranks(values):
    result = [0.0] * len(values)
    ordered = sorted(enumerate(values), key=lambda entry: entry[1])
    first_rank = 1
    for _, identical in groupby(ordered, key=lambda entry: entry[1]):
        positions = [position for position, _ in identical]
        rank = first_rank + (len(positions) - 1) / 2
        for position in positions:
            result[position] = rank
        first_rank += len(positions)
    return result


def check(label, observed, reported, digits):
    ok = all(math.isclose(actual, target, rel_tol=0, abs_tol=0.5 * 10 ** (-digits) + 1e-10)
             for actual, target in zip(observed, reported))
    print(f"{'MATCH' if ok else 'DIFFERENCE'} | {label}")
    return ok


def read_records(path):
    if path.suffix.lower() != ".xlsx":
        with path.open(encoding="utf-8-sig", newline="") as input_file:
            return list(csv.DictReader(input_file)), False

    from openpyxl import load_workbook

    workbook = load_workbook(path, read_only=True, data_only=True)
    try:
        analysis_fields = {PARENT, "gender", *MEASURES}
        item_fields = {f"{prefix}{i}" for prefix, count, _ in ITEM_SCALES.values()
                       for i in range(1, count + 1)}
        candidates = []
        for sheet in workbook.worksheets:
            rows = sheet.values
            header = next(rows, ())
            if analysis_fields.issubset(header):
                candidates.append((header, rows))
        if len(candidates) != 1:
            raise ValueError("Expected exactly one worksheet with the seven analysis fields.")
        header, rows = candidates[0]
        present_items = item_fields.intersection(header)
        if present_items and present_items != item_fields:
            raise ValueError("The analysis worksheet contains an incomplete set of scale items.")
        records = [dict(zip(header, row)) for row in rows if any(value is not None for value in row)]
        return records, bool(present_items)
    finally:
        workbook.close()


def check_reliability(records):
    checks = []
    for name, (prefix, count, reference) in ITEM_SCALES.items():
        fields = [f"{prefix}{number}" for number in range(1, count + 1)]
        complete = [[float(row[field]) for field in fields] for row in records
                    if all(row[field] is not None for field in fields)]
        item_variances = sum(statistics.variance(col) for col in zip(*complete))
        sum_variance = statistics.variance(sum(row) for row in complete)
        alpha = count / (count - 1) * (1 - item_variances / sum_variance)
        ok = len(complete) == 370 and round(alpha, 9) == reference
        print(f"{'MATCH' if ok else 'DIFFERENCE'} | {name}: {count} items, "
              f"valid n={len(complete)}, raw alpha={alpha:.9f} ({alpha:.3f})")
        checks.append(ok)
    print(f"{sum(checks)}/{len(checks)} reliability checks match the reviewed workbook.")
    return all(checks)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", required=True, type=Path, help="path to the analysis XLSX or CSV")
    args = parser.parse_args()
    data, has_item_sheet = read_records(args.data)
    checks = []
    age = [float(row["age"]) for row in data]
    checks.append(check("Table 1: n, age mean, SD and range",
                        [len(age), statistics.mean(age), statistics.stdev(age), min(age), max(age)],
                        [370, 18.82, 0.79, 17, 20], 2))
    for column in ("gender", PARENT):
        observed_counts = Counter(row[column] for row in data)
        expected_counts = {name: values[0] for (field, name), values in AA_GROUPS.items() if field == column}
        match = observed_counts == expected_counts
        print(f"{'MATCH' if match else 'DIFFERENCE'} | Table 1: {column} counts")
        checks.append(match)
    ranks = {var: midranks([float(row[var]) for row in data]) for var in MEASURES}
    for first, second in combinations(MEASURES, 2):
        rho = statistics.correlation(ranks[first], ranks[second])
        checks.append(check(f"Table 2: {first} / {second}", [rho], [SPEARMAN[first, second]], 4))
    for (field, name), reference in AA_GROUPS.items():
        scores = [float(row["AA"]) for row in data if row[field] == name]
        q1, median, q3 = statistics.quantiles(scores, n=4, method="inclusive")
        summary = (len(scores), statistics.mean(scores), statistics.stdev(scores), median, q1, q3)
        checks.append(check(f"Table 3: {name}", summary, reference, 2))
    print(f"{sum(checks)}/{len(checks)} aggregate comparisons match.")
    reliability_ok = check_reliability(data) if has_item_sheet else True
    return 0 if all(checks) and reliability_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
