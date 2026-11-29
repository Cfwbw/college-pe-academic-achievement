"""Aggregate-only review adaptation of the saved HC3, PSC-removal and GAM scripts.

Fit calculations are taken from the archived analysis. Row-provenance checks and
private diagnostic outputs from the original file layout are omitted. Run in a
separate directory using the reviewed analysis workbook or a supported archived input.
"""
import argparse
import hashlib
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import KFold, train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from statsmodels.gam.api import BSplines, GLMGam

WORKBOOK_SHEETS = {
    "a58289d4a06217fe9c2753537d1b37861429ac990fd96a0bc29fd23e577eafeb": "汇总",
    "67a9b13a4a67b5680d72b65d5315f2120fd66ec1f9335aadf358a50ea423d517": "最终结果",
}
CSV_DIGEST = "8e8b1164b2ab3cfa456d41dc8f9b45cf7b47fa51f2163648483f748f9d941bae"
ANALYSIS_COLUMNS = ["gender", "age", "parents highest level of education", "SE", "PSC", "EPA", "AA"]
LABEL = "conditional_supplement_on_stored_aggregate_scores"
SMOOTH = ["SE", "PSC", "EPA"]
LINEAR = ["age", "gender", "parents highest level of education"]
ALPHAS = [0.001, 0.01, 0.1, 1.0, 10.0]

config = {
    "seed": 42,
    "numeric_features": ["age", "SE", "PSC", "EPA"],
    "categorical_features": ["gender", "parents highest level of education"],
    "extended_categorical_features": [],
    "explanation": {"rf_trees": 100},
    "rf": {"n_estimators": 100, "n_jobs": 1},
}


def preprocessor(config, features, scale=True):
    numeric = [f for f in config["numeric_features"] if f in features]
    categorical = [f for f in config["categorical_features"] + config["extended_categorical_features"] if f in features]
    return ColumnTransformer([
        ("num", StandardScaler() if scale else "passthrough", numeric),
        ("cat", OneHotEncoder(drop="first", handle_unknown="ignore", sparse_output=False), categorical),
    ], remainder="drop")


def make_model(name, config, features, parameters=None, seed=None, original=False):
    parameters = parameters or {}
    seed = config["seed"] if seed is None else seed
    if name == "OLS":
        regressor = LinearRegression()
    elif name == "RF":
        regressor = RandomForestRegressor(
            n_estimators=config["explanation"]["rf_trees"] if original else config["rf"]["n_estimators"],
            random_state=seed, n_jobs=config["rf"]["n_jobs"], **parameters)
    else:
        raise ValueError(name)
    return Pipeline([("preprocessor", preprocessor(config, features)), ("regressor", regressor)])


def performance(y, predicted):
    return {
        "MAE": float(mean_absolute_error(y, predicted)),
        "RMSE": float(np.sqrt(mean_squared_error(y, predicted))),
        "R2": float(r2_score(y, predicted)),
    }


def extended_basis(univariate, z):
    """Extend each basis by its boundary tangent, in normalized x units.

    Evaluation at a bounded argument is only a computational device. The
    (z-c)*B'(c) term retains each original out-of-range distance; neither the
    observations nor their fitted predictions are clipped.
    """
    z = np.asarray(z, dtype=float)
    c = np.clip(z, 0.0, 1.0)
    return univariate.transform(c) + (z - c)[:, None] * univariate.transform(c, deriv=1)


def basis_validation(univariate):

    inside = np.linspace(0, 1, 101)
    assert np.allclose(extended_basis(univariate, inside), univariate.transform(inside), atol=1e-13)
    h = 1e-7
    continuity = {}
    for boundary in (0.0, 1.0):
        y = extended_basis(univariate, np.array([boundary - h, boundary, boundary + h]))
        expected = univariate.transform(np.array([boundary]), deriv=1)[0]
        left_error = float(np.max(np.abs((y[1] - y[0]) / h - expected)))
        right_error = float(np.max(np.abs((y[2] - y[1]) / h - expected)))
        assert max(left_error, right_error) < 2e-4
        continuity[str(boundary)] = {"left_derivative_error": left_error, "right_derivative_error": right_error}
    for points in ([-0.4, -0.3, -0.2], [1.2, 1.3, 1.4]):
        y = extended_basis(univariate, np.array(points))
        assert np.max(np.abs(y[0] - 2 * y[1] + y[2])) < 1e-12
    return {"inside_agreement": True, "linear_tails": True, "boundary_derivative_checks": continuity}


class TrainingRangeGAM:
    def __init__(self, config, alpha):
        self.config = config
        self.alpha = float(alpha)

    def fit(self, frame, y):

        self.bounds = {f: [float(frame[f].min()), float(frame[f].max())] for f in SMOOTH}
        for f, (lo, hi) in self.bounds.items():
            if hi <= lo or frame[f].nunique() < 4:
                raise ValueError(f"Insufficient training variation for the prespecified smooth: {f}")
        self.preprocessor = preprocessor(self.config, LINEAR)
        linear = sm.add_constant(self.preprocessor.fit_transform(frame[LINEAR]), has_constant="add")
        smooth = self.normalized(frame)
        knots = [{"knots": np.array([1 / 3, 2 / 3]), "lower_bound": 0.0, "upper_bound": 1.0} for _ in SMOOTH]
        self.smoother = BSplines(smooth, df=[6, 6, 6], degree=[3, 3, 3],
                                     include_intercept=False, knot_kwds=knots, variable_names=SMOOTH)
        assert self.smoother.basis.shape[1] == 15
        self.model = GLMGam(np.asarray(y, dtype=float), exog=linear, smoother=self.smoother,
                                 alpha=[self.alpha] * 3, family=sm.families.Gaussian())
        self.result = self.model.fit(method="pirls", maxiter=1000, tol=1e-10)
        assert self.result.converged, "GAM did not converge."
        assert np.isfinite(self.result.params).all()
        self.k_linear = linear.shape[1]
        self.training_design = self.design(frame)
        assert np.allclose(self.training_design, self.model.exog, atol=1e-13)
        assert np.linalg.matrix_rank(self.training_design) == self.training_design.shape[1]
        assert np.allclose(self.training_design @ self.result.params, self.result.fittedvalues, atol=1e-9)
        self.basis_checks = {name: basis_validation(univariate) for name, univariate in zip(SMOOTH, self.smoother.smoothers)}
        return self

    def normalized(self, frame):

        return np.column_stack([(frame[f].to_numpy(dtype=float) - self.bounds[f][0]) /
                                (self.bounds[f][1] - self.bounds[f][0]) for f in SMOOTH])

    def design(self, frame):

        encoder = self.preprocessor.named_transformers_["cat"]
        for feature, levels in zip(self.config["categorical_features"], encoder.categories_):
            if set(frame[feature]) - set(levels):
                raise ValueError("Unseen category requires review: " + feature)
        linear = sm.add_constant(self.preprocessor.transform(frame[LINEAR]), has_constant="add")
        z = self.normalized(frame)
        smooth = np.column_stack([extended_basis(univariate, z[:, j])
                                  for j, univariate in enumerate(self.smoother.smoothers)])
        return np.column_stack([linear, smooth])

    def predict(self, frame):
        prediction = self.design(frame) @ self.result.params
        assert np.isfinite(prediction).all()
        return prediction


def predictive_metrics(y, prediction):

    if np.any(y == 0):
        raise ValueError("MAPE undefined at an observed zero; report instead of changing the outcome.")
    return {"MAE": float(mean_absolute_error(y, prediction)),
            "RMSE": float(np.sqrt(mean_squared_error(y, prediction))),
            "R2": float(r2_score(y, prediction)),
            "MAPE_percent": float(np.mean(np.abs((y - prediction) / y)) * 100)}


def read_analysis_data(source):
    suffix = source.suffix.lower()
    digest = hashlib.sha256(source.read_bytes()).hexdigest()
    if suffix == ".xlsx":
        if digest not in WORKBOOK_SHEETS:
            raise ValueError("Workbook differs from the reviewed Excel inputs.")
        frame = pd.read_excel(source, sheet_name=WORKBOOK_SHEETS[digest],
                              usecols=ANALYSIS_COLUMNS, engine="openpyxl")
    elif suffix == ".csv" and digest == CSV_DIGEST:
        frame = pd.read_csv(source, encoding="utf-8-sig", usecols=ANALYSIS_COLUMNS)
    else:
        raise ValueError("Supply the reviewed workbook or the verified archived model-input CSV.")
    if len(frame) != 370 or frame.isna().any().any():
        raise ValueError("Unexpected number of rows or missing model fields.")
    return frame[ANALYSIS_COLUMNS]


def run(source, output):
    frame = read_analysis_data(source)
    full_features = config["numeric_features"] + config["categorical_features"]
    output.mkdir(exist_ok=False, parents=True)
    train, test = train_test_split(np.arange(len(frame)), test_size=0.2, random_state=42)
    training, testing = frame.iloc[train], frame.iloc[test]
    y_train = training["AA"].to_numpy(dtype=float)
    y_test = testing["AA"].to_numpy(dtype=float)
    rows, fitted, predictions = [], {}, {}
    for model_name in ("OLS", "RF"):
        for feature_set, features in (("full", full_features),
                                      ("without_PSC", [x for x in full_features if x != "PSC"])):
            model = make_model(model_name, config, features, original=True)
            model.fit(training[features], y_train)
            prediction = model.predict(testing[features])
            assert prediction.shape == (74,) and np.isfinite(prediction).all()
            fitted[(model_name, feature_set)] = model
            predictions[(model_name, feature_set)] = prediction
            rows.append({"model": "LR" if model_name == "OLS" else "RF", "feature_set": feature_set,
                         "n_train": 296, "n_test": 74, **performance(y_test, prediction),
                         "evidence_label": LABEL})
    metrics = pd.DataFrame(rows)
    metrics.to_csv(output / "holdout_metrics.csv", index=False, encoding="utf-8-sig")
    deltas = []
    for model_name in ("LR", "RF"):
        full = metrics[(metrics.model == model_name) & (metrics.feature_set == "full")].iloc[0]
        ablated = metrics[(metrics.model == model_name) & (metrics.feature_set == "without_PSC")].iloc[0]
        deltas.append({"model": model_name, "contrast": "without_PSC_minus_full",
                       **{f"delta_{metric}": float(ablated[metric] - full[metric]) for metric in ("MAE", "RMSE", "R2")},
                       "evidence_label": LABEL})
    pd.DataFrame(deltas).to_csv(output / "psc_ablation_differences.csv", index=False, encoding="utf-8-sig")

    # Use the identical encoding and record order, with unscaled numerical
    # columns. This is an equivalent OLS parameterization, not a second model.
    raw_prep = preprocessor(config, full_features, scale=False)
    raw_train = raw_prep.fit_transform(training[full_features])
    raw_test = raw_prep.transform(testing[full_features])
    design = sm.add_constant(raw_train, has_constant="add")
    test_design = sm.add_constant(raw_test, has_constant="add")
    assert np.linalg.matrix_rank(design) == design.shape[1]
    result = sm.OLS(y_train, design).fit(cov_type="HC3", use_t=False)
    sklearn_lr = fitted[("OLS", "full")]
    max_train_error = float(np.max(np.abs(result.predict(design) - sklearn_lr.predict(training[full_features]))))
    max_test_error = float(np.max(np.abs(result.predict(test_design) - predictions[("OLS", "full")])) )
    assert max_train_error < 1e-8 and max_test_error < 1e-8
    ci = result.conf_int(alpha=0.05)
    assert np.isfinite(result.params).all() and np.isfinite(result.bse).all() and np.isfinite(ci).all()
    leverage = result.get_influence().hat_matrix_diag
    assert np.all(leverage < 1 - 1e-10), "Unit leverage makes HC3 undefined."
    encoder = raw_prep.named_transformers_["cat"]
    scaled_encoder = sklearn_lr.named_steps["preprocessor"].named_transformers_["cat"]
    assert all(np.array_equal(a, b) for a, b in zip(encoder.categories_, scaled_encoder.categories_))
    references, category_rows = {}, []
    for feature, levels, drop_index in zip(config["categorical_features"], encoder.categories_, encoder.drop_idx_):
        reference = str(levels[int(drop_index)])
        references[feature] = reference
        assert not (set(testing[feature]) - set(levels)), "Unseen test category requires explicit review."
        for level in levels:
            category_rows.append({"variable": feature, "level": str(level), "reference": str(level) == reference,
                                  "n_train": int((training[feature] == level).sum()),
                                  "n_test": int((testing[feature] == level).sum())})
    pd.DataFrame(category_rows).to_csv(output / "category_coding.csv", index=False, encoding="utf-8-sig")
    terms = [{"term": "intercept", "variable": "intercept", "unit_or_contrast": "Intercept; predictor zero points lie outside the age support"}]
    for feature in config["numeric_features"]:
        terms.append({"term": f"num__{feature}", "variable": feature,
                      "unit_or_contrast": "Per year" if feature == "age" else "Per saved score point"})
    for feature, levels, drop_index in zip(config["categorical_features"], encoder.categories_, encoder.drop_idx_):
        for i, level in enumerate(levels):
            if i != int(drop_index):
                terms.append({"term": f"cat__{feature}_{level}", "variable": feature,
                              "unit_or_contrast": f"{level} versus {references[feature]}"})
    actual_terms = ["intercept"] + list(raw_prep.get_feature_names_out())
    assert [x["term"] for x in terms] == actual_terms
    for i, term in enumerate(terms):
        term.update({"coefficient": float(result.params[i]), "HC3_se": float(result.bse[i]),
                     "HC3_95ci_low": float(ci[i, 0]), "HC3_95ci_high": float(ci[i, 1]),
                     "n_train": 296, "evidence_label": LABEL})
    pd.DataFrame(terms).to_csv(output / "ols_training_coefficients_HC3.csv", index=False, encoding="utf-8-sig")

    inner = list(KFold(n_splits=3, shuffle=True, random_state=42).split(np.arange(296)))
    tuning_rows, fold_rows = [], []
    for alpha in ALPHAS:
        oof = np.full(296, np.nan)
        for fold, (fit_index, validation_index) in enumerate(inner, start=1):
            fit_frame, validation_frame = training.iloc[fit_index], training.iloc[validation_index]
            fitted = TrainingRangeGAM(config, alpha).fit(fit_frame, y_train[fit_index])
            prediction = fitted.predict(validation_frame)
            oof[validation_index] = prediction
            fold_rows.append({"alpha": alpha, "fold": fold, "n_train": len(fit_index), "n_validation": len(validation_index),
                              "MAE": float(mean_absolute_error(y_train[validation_index], prediction)),
                              "effective_df": float(np.sum(fitted.result.edf))})
        assert np.isfinite(oof).all()
        pooled_mae = float(mean_absolute_error(y_train, oof))
        tuning_rows.append({"alpha": alpha, "pooled_training_oof_MAE": pooled_mae, "n_oof": 296})
    minimum = min(row["pooled_training_oof_MAE"] for row in tuning_rows)
    selected = max(row["alpha"] for row in tuning_rows if row["pooled_training_oof_MAE"] <= minimum + 1e-12)
    for row in tuning_rows:
        row["selected"] = row["alpha"] == selected
    pd.DataFrame(tuning_rows).to_csv(output / "training_penalty_selection.csv", index=False, encoding="utf-8-sig")
    pd.DataFrame(fold_rows).to_csv(output / "inner_fold_metrics.csv", index=False, encoding="utf-8-sig")
    final = TrainingRangeGAM(config, selected).fit(training, y_train)
    gam_prediction = final.predict(testing)
    predictions = {"LR": predictions[("OLS", "full")], "GAM": gam_prediction, "RF": predictions[("RF", "full")]}
    rows = [{"model": model, "n_train": 296, "n_test": 74, **predictive_metrics(y_test, prediction), "evidence_label": LABEL}
            for model, prediction in predictions.items()]
    metric_frame = pd.DataFrame(rows)
    metric_frame.to_csv(output / "lr_gam_rf_holdout_metrics.csv", index=False, encoding="utf-8-sig")
    gam_metrics = next(row for row in rows if row["model"] == "GAM")
    contrasts = [{"contrast": "GAM_minus_" + row["model"],
                  **{"delta_" + key: gam_metrics[key] - row[key] for key in ("MAE", "RMSE", "R2", "MAPE_percent")},
                  "evidence_label": LABEL} for row in rows if row["model"] != "GAM"]
    pd.DataFrame(contrasts).to_csv(output / "paired_metric_differences.csv", index=False, encoding="utf-8-sig")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    run(args.input, args.output)
