# Paired check of the SHAP plateau-onset estimates

Including the final five-point window yielded the same plateau onset for every curve in this study. Both implementations reproduced the 12 main estimates in Table 8 and the 36 bootstrap medians and quartiles in Table 9 at the two decimal places reported in manuscript revisions `1847e28` and `b2c233b`.

| Predictor | Main plateau onset | Bootstrap refits with an identified onset, historical rule | Bootstrap refits with an identified onset, corrected rule | Corrected bootstrap median (Q1–Q3) |
|---|---:|---:|---:|---:|
| Physical self-concept (PSC) | 205.27 | 195/200 | 195/200 | 205.27 (204.56–205.97) |
| Extracurricular physical activity (EPA) | 36.33 | 200/200 | 200/200 | 36.33 (35.93–42.19) |
| Course-specific self-efficacy (SE) | 36.14 | 160/200 | 160/200 | 36.14 (35.90–37.11) |

All 200 refits completed. A missing plateau onset means the fitted curve contained no qualifying window. Each median and quartile uses only the refits in which the boundary was identified. The other three boundaries were identified in all 200 refits for each predictor.

## Experiment

We used the seven model columns of the first worksheet of the reviewed analysis workbook. The original split assigned 296 records to training and 74 to the fixed test set (seed 42). We fitted the main 100-tree random forest and then resampled 296 training records with replacement for each of 200 refits (seeds 43–242). Each refit trained its preprocessing and forest on its own resample. The forest seed was 42 throughout.

For each fit and each of the three predictors, we computed SHAP contributions on the same 74 test records, applied LOWESS with fraction 0.45 and interpolated onto 200 equally spaced points across the observed test range. Starting at the end of the transition, a qualifying window must have non-negative contributions and absolute slopes at or below the curve’s 35th percentile of absolute slopes at all five points. Both rules select the earliest qualifying window. With grid points numbered 1–200, the historical search considered windows through points 195–199. The corrected search also considers points 196–200.

An independent calculation from the per-fit records reproduced the main estimates, medians, quartiles and valid counts for both rules. All 48 estimates from the historical rule also agreed with the archived unrounded threshold summary within an absolute tolerance of 1 × 10⁻¹⁰. A constructed curve whose only qualifying window was the final one confirmed that the corrected notebook can detect that case.

## Files

- [Per-fit estimates](paired_boundaries_by_refit.csv) contains one row per fit and predictor, for 603 rows in total. The three main-model rows have blank iteration and sampling seed fields. Bootstrap iterations run from 0 to 199. The two plateau columns preserve missing results as empty fields.
- [Paired summaries](paired_boundary_summary.csv) gives the main estimates, bootstrap medians, quartiles and valid counts for all four boundaries by predictor and search rule. Valid counts exclude the main model.
- [Run manifest](run_manifest.json) records the input and script SHA-256, software versions and model settings of the archived run. The script checksum identifies the [exact source used for that run](https://github.com/Cfwbw/college-pe-academic-achievement/blob/6391f339a190e424c60c572a9cb54b2dc9475726/code/05_check_plateau_windows.py). [The code README](../../code/README.md) gives the command to reproduce the experiment.
