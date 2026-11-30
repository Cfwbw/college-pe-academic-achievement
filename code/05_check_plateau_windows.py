"""Verify manuscript Tables 8 and 9 with the five-point plateau window.

Run: python code/05_check_plateau_windows.py analysis_dataset.xlsx runs/plateau
Outputs contain boundary estimates and replicate numbers, not student records.
"""

import argparse
import hashlib
import json
import platform
from importlib.metadata import version
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import pandas as pd
import shap
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from statsmodels.nonparametric.smoothers_lowess import lowess


WORKBOOK_SHA256 = "a58289d4a06217fe9c2753537d1b37861429ac990fd96a0bc29fd23e577eafeb"
NUMERIC = ["age", "SE", "PSC", "EPA"]
CATEGORICAL = ["gender", "parents highest level of education"]
PREDICTORS = ["PSC", "EPA", "SE"]
BOUNDARIES = ["positive_onset", "transition_start", "transition_end", "plateau_onset"]
WINDOW = 5
GRID_SIZE = 200
SEED = 42
REFITS = 200

# Reference values from the manuscript, in the order of BOUNDARIES. For each entry:
# Table 8 main estimate, Table 9 bootstrap median, Q1, Q3.
PUBLISHED = {
    "PSC": [(171.50,172.55,169.39,177.83), (163.06,163.06,158.83,182.75),
            (179.94,186.27,179.24,197.53), (205.27,205.27,204.56,205.97)],
    "EPA": [(22.83,23.23,22.04,25.22), (14.50,20.85,15.69,22.04),
            (23.63,23.23,22.44,23.63), (36.33,36.33,35.93,42.19)],
    "SE": [(31.44,30.95,30.23,31.92), (31.08,29.03,16.00,30.11),
           (31.92,33.07,21.91,34.93), (36.14,36.14,35.90,37.11)],
}


def paired_boundaries(values, contributions):
    """Apply both plateau stopping rules to exactly the same LOWESS grid."""
    order = np.argsort(values)
    smooth = lowess(contributions[order], values[order], frac=0.45, return_sorted=True)
    grid = np.linspace(smooth[:, 0].min(), smooth[:, 0].max(), GRID_SIZE)
    curve = np.interp(grid, smooth[:, 0], smooth[:, 1])
    slope = np.abs(np.gradient(curve, grid))
    nonnegative = np.flatnonzero(curve >= 0)
    onset = grid[nonnegative[0]] if len(nonnegative) else np.nan
    anchor = nonnegative[0] if len(nonnegative) else np.argmax(slope)

    steep = np.flatnonzero(slope >= np.quantile(slope, 0.75))
    segments = np.split(steep, np.flatnonzero(np.diff(steep) > 1) + 1)
    # Includes a segment containing the anchor; ties select the first segment.
    transition = min(segments, key=lambda seg: max(seg[0] - anchor, anchor - seg[-1], 0))
    threshold = np.quantile(slope, 0.35)
    eligible = (curve >= 0) & (slope <= threshold)
    old = corrected = np.nan
    final_start = len(grid) - WINDOW
    for start in range(transition[-1], final_start + 1):
        if eligible[start:start + WINDOW].all():
            corrected = grid[start]
            if start < final_start:
                old = corrected
            break
    return dict(positive_onset=onset, transition_start=grid[transition[0]],
                transition_end=grid[transition[-1]], plateau_legacy=old,
                plateau_inclusive=corrected, final_window_start=grid[final_start])


def fit_curves(x_train, y_train, x_test, *, is_main):
    prep = ColumnTransformer([
        ("num", StandardScaler(), NUMERIC),
        ("cat", OneHotEncoder(drop="first", handle_unknown="ignore"), CATEGORICAL),
    ])
    a = prep.fit_transform(x_train)
    b = prep.transform(x_test)
    names = list(prep.get_feature_names_out())
    train = pd.DataFrame(a.toarray() if hasattr(a, "toarray") else a, columns=names)
    test = pd.DataFrame(b.toarray() if hasattr(b, "toarray") else b, columns=names)
    rf = RandomForestRegressor(n_estimators=100, random_state=SEED)
    rf.fit(train, y_train)
    scores = np.asarray(shap.TreeExplainer(rf).shap_values(test, check_additivity=not is_main))
    return {name: paired_boundaries(x_test[name].to_numpy(), scores[:, names.index("num__" + name)])
            for name in PREDICTORS}


def aggregate(rows):
    main = rows[rows["sample"] == "main"].set_index("predictor")
    refits = rows[rows["sample"] == "bootstrap"]
    summaries = []
    for name in PREDICTORS:
        reps = refits[refits["predictor"] == name]
        for boundary, expected in zip(BOUNDARIES, PUBLISHED[name], strict=True):
            result = {"predictor": name, "boundary": boundary}
            for rule in ("legacy", "inclusive"):
                column = "plateau_" + rule if boundary == "plateau_onset" else boundary
                valid = reps[column].dropna().to_numpy()
                quantiles = np.quantile(valid, [0.5, 0.25, 0.75]) if len(valid) else [np.nan]*3
                stats = [main.at[name, column], *quantiles]
                for metric, value in zip(("main", "median", "Q1", "Q3"), stats):
                    result[f"{rule}_{metric}"] = value
                result[f"{rule}_valid"] = len(valid)
            # The manuscript searches through the last complete five-point window.
            matches = [
                f"{result['inclusive_' + metric]:.2f}" == f"{reported:.2f}"
                for metric, reported in zip(("main", "median", "Q1", "Q3"), expected, strict=True)
            ]
            result["matches_table_8_2dp"] = matches[0]
            result["matches_table_9_2dp"] = all(matches[1:])
            result["matches_published_2dp"] = all(matches)
            summaries.append(result)
    return pd.DataFrame(summaries)


def run(source, output):
    if output.exists():
        raise FileExistsError(f"Choose a new output directory: {output}")
    data_hash = hashlib.sha256(source.read_bytes()).hexdigest()
    if data_hash != WORKBOOK_SHA256:
        raise ValueError("Input differs from the reviewed workbook.")
    frame = pd.read_excel(source, sheet_name=0, usecols=NUMERIC+CATEGORICAL+["AA"])
    if len(frame) != 370 or frame.isna().any().any():
        raise ValueError("Expected 370 complete model records.")
    train_idx, test_idx = train_test_split(np.arange(len(frame)), test_size=0.2, random_state=SEED)
    x = frame[NUMERIC+CATEGORICAL]
    x_train, y_train = x.iloc[train_idx], frame["AA"].iloc[train_idx]
    x_test = x.iloc[test_idx]
    rows = []
    # The original notebook uses zero-based bootstrap iteration numbers.
    for iteration in range(-1, REFITS):
        is_main = iteration == -1
        train, outcomes, seed = x_train, y_train, None
        if not is_main:
            seed = SEED + iteration + 1
            positions = np.random.default_rng(seed).integers(0, len(x_train), len(x_train))
            train = x_train.iloc[positions].reset_index(drop=True)
            outcomes = y_train.iloc[positions].reset_index(drop=True)
        curves = fit_curves(train, outcomes, x_test, is_main=is_main)
        for name, values in curves.items():
            rows.append({"sample": "main" if is_main else "bootstrap",
                         "iteration": None if is_main else iteration, "sampling_seed": seed,
                         "predictor": name, **values})
        if is_main:
            print("Completed main-model fit.", flush=True)
        elif (iteration + 1) % 25 == 0:
            print(f"Completed {iteration + 1}/{REFITS} bootstrap refits.", flush=True)
    iterations = pd.DataFrame(rows)
    for key in ("iteration", "sampling_seed"):
        iterations[key] = iterations[key].astype("Int64")
    observed = iterations["plateau_legacy"].notna()
    newly_found = ~observed & iterations["plateau_inclusive"].notna()
    if not (iterations.loc[observed, "plateau_legacy"] == iterations.loc[observed, "plateau_inclusive"]).all():
        raise ArithmeticError("An earlier plateau changed when the last window was added.")
    if not (iterations.loc[newly_found, "plateau_inclusive"] == iterations.loc[newly_found, "final_window_start"]).all():
        raise ArithmeticError("A newly identified plateau lies outside the last window.")
    iterations["newly_found"] = newly_found
    summary = aggregate(iterations)
    table_8_matches = bool(summary["matches_table_8_2dp"].all())
    table_9_matches = bool(summary["matches_table_9_2dp"].all())
    packages = ["numpy","pandas","scipy","scikit-learn","shap","statsmodels","openpyxl"]
    manifest = {"matches_table_8_2dp": table_8_matches, "matches_table_9_2dp": table_9_matches,
                "window_rule": "Include the last complete five-point window.", "input_sha256": data_hash,
                "script_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                "training_size": len(train_idx),
                "holdout_size": len(test_idx), "bootstrap_refits": REFITS, "split_seed": SEED,
                "rf_seed": SEED, "trees": 100, "grid_points": GRID_SIZE,
                "window_points": WINDOW, "lowess_frac": 0.45, "python": platform.python_version(),
                "platform": platform.platform(), "packages": {p: version(p) for p in packages}}
    output.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=output.parent) as tmp:
        stage = Path(tmp) / "results"
        stage.mkdir()
        iterations.to_csv(stage/"paired_boundaries_by_refit.csv", index=False)
        summary.to_csv(stage/"paired_boundary_summary.csv", index=False)
        (stage/"run_manifest.json").write_text(json.dumps(manifest, indent=2)+"\n", encoding="utf-8")
        stage.rename(output)
    print(summary[summary["boundary"] == "plateau_onset"].to_string(index=False), flush=True)
    if not (table_8_matches and table_9_matches):
        failures = summary.loc[~summary["matches_published_2dp"],
                               ["predictor", "boundary", "matches_table_8_2dp", "matches_table_9_2dp"]]
        raise RuntimeError("Values differ from the manuscript at two decimal places:\n" + failures.to_string(index=False))
    print("Tables 8 and 9 match the five-point window results to two decimal places.", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    run(args.input, args.output)
