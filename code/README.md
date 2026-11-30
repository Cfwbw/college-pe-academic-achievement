# Analysis code

Reference manuscript: *Theory-Guided Explainable Machine Learning for Predicting Academic Achievement in College Physical Education Courses*.

## Data and variable selection

The examples use `analysis_dataset.xlsx` for the reviewed workbook and `model_input.csv` for the archived model input. These are English filename aliases. Use the path to the file you have, or rename a copy without resaving it. The reviewed workbook contains the data on its first worksheet and has 370 rows, 51 item columns and seven analysis columns. Its SHA-256 is `a58289d4a06217fe9c2753537d1b37861429ac990fd96a0bc29fd23e577eafeb`.

For correlations and prediction, scripts 01 and 02 select the seven analysis columns by name: `gender`, `age`, `parents highest level of education`, `SE`, `PSC`, `EPA` and `AA`. The six predictor values and the outcome match the archived model input in all 370 row positions. Reliability uses the 51 item columns. See [Scoring and data provenance](../Scoring_and_data_provenance.md) for item coding, scoring and data checks.

## Running the analyses

Use Python 3.12 with the package versions listed in the [run manifest](../results/plateau_window_check/run_manifest.json). The notebook also uses Jupyter, IPython, Matplotlib and seaborn. The GAM analysis uses patsy 0.5.6.

The commands below start in the folder containing the workbook and the `code` directory. Use a new run directory to keep the published summaries and notebook separate from fresh output.

1. **Fixed-holdout models and explanations.** Copy `code/01_fixed_holdout_and_explanations.ipynb` into a new subdirectory of the workbook folder, open the copy in Jupyter, and run its cells in sequence with the kernel working in that subdirectory. For a specific input, set the environment variable `PE_ANALYSIS_DATA` to the workbook or archived CSV path before starting Jupyter. Otherwise the notebook looks in the working directory and then in its parent for the English aliases or a recognised input checksum. It writes new figures and summaries in the kernel working directory. The workbook reader requires `openpyxl` (version 3.1.0 or later for pandas 2.2.2).
2. **HC3 regression, PSC removal and GAM.** Run `python code/02_hc3_ablation_gam.py analysis_dataset.xlsx runs/supplement`. The script checks the input SHA-256 and creates the output directory. For the workbook, supply the file described under [Data and variable selection](#data-and-variable-selection). The script also accepts the model-input CSV identified in [Scoring and data provenance](../Scoring_and_data_provenance.md#file-identifiers).
3. **Archived bootstrap ranks.** Run `python code/03_reconcile_bootstrap_ranks.py --output runs/ranks`. Keep `archived_rank_input.csv` next to the script. It contains six aggregate predictor records. The command converts archived exact-rank proportions to cumulative Top-k proportions.
4. **Scale reliability.** Open `code/04_scale_reliability.sps` in IBM SPSS Statistics 27. Set the working directory to the workbook folder or enter the full workbook path on the `/FILE` line. Run all commands. The import reads cells `A1:AY371` from the first worksheet, with variable names in row 1 and one student per subsequent row.
5. **Paired check of the plateau search (Tables 8 and 9).** Run `python code/05_check_plateau_windows.py analysis_dataset.xlsx runs/plateau` from the workbook folder. The script creates `runs/plateau` and requires that path to be new. It fits the main random forest and 200 training-set bootstrap forests. For each fit it evaluates both window rules on the same held-out SHAP curves and reports valid counts, medians and quartiles. The package versions are recorded in [the run manifest](../results/plateau_window_check/run_manifest.json).

## Reliability results

The analysis workbook contains 370 complete records for each scale. Raw Cronbach’s α was calculated from the items in their stored scoring direction. For EPA, the calculation uses the three component codes for intensity, duration and frequency. The Python verification script checks the coefficients from item variances and the variance of their sum.

| Scale | Item columns | Valid cases | Cronbach’s α |
|---|---|---:|---:|
| Course-specific self-efficacy (SE) | S1–S8 | 370 | 0.948 |
| Physical self-concept (PSC) | P1–P40 | 370 | 0.960 |
| Extracurricular physical activity (EPA) | EPA1–EPA3 | 370 | 0.737 |

## Model and figure coverage

| Code | Manuscript coverage and verification |
|---|---|
| Notebook cells 3–15 | Data checks, Spearman correlations, training-only preprocessing, fixed 296/74 split, and test-set performance of LR, SVR, DT, RF and MLP. Cell numbers count Markdown and code cells from one. |
| Notebook cells 11 and 17 | Held-out SHAP and 30-repeat permutation importance. The two archived SHAP panels and the permutation panel matched the manuscript image files byte for byte. The grouped ranking table sums the mean absolute SHAP contributions of constituent dummy columns. |
| Notebook cells 11, 19 and 21 | Two hundred training bootstrap refits on the fixed test set, LOWESS operating ranges, SHAP dependence and PDP/ICE. Six archived dependence/PDP–ICE panels matched the manuscript images. Starting at the transition end, the plateau search checks every complete five-point window, including points 196–200. If the smoothed contribution is negative at every grid point, the transition search uses the largest absolute slope as its anchor. |
| Script 02 | Unstandardised OLS coefficients with HC3 normal-reference intervals, full and PSC-omitted LR/RF, and penalised Gaussian GAM with three-fold selection on training data. Aggregate files contain model performance, coefficients and differences. MAPE is a percentage. |
| Script 03 | The archive labels the proportions at exact ranks 1, 2 and 3 as `top1_freq`, `top2_freq` and `top3_freq`. Script 03 sums those proportions for cumulative Top-3 in Table 7. The three cumulative Top-3 frequencies are 1.000. Exact Top-1 frequencies are 0.565 (PSC), 0.320 (SE) and 0.115 (EPA). The script reads the accompanying archived summary independently of any new notebook run. In fresh notebook output, `top1_freq`, `top2_freq` and `top3_freq` are cumulative. The `exact_rank1_freq`, `exact_rank2_freq` and `exact_rank3_freq` fields give frequencies at each individual rank. |

Run `python verification/check_descriptive_tables.py --data analysis_dataset.xlsx` from the workbook folder to verify the 21 comparisons for Tables 1–3 and all three current item-level α values (Python 3.10 or later and `openpyxl`). For Tables 8 and 9, script 05 fitted the main random forest and all 200 bootstrap forests and recomputed the held-out SHAP curves from the reviewed workbook. Comparing both search rules on every curve reproduced the manuscript’s 48 operating-range values. The per-fit comparisons and valid counts appear in [the supplemental results](../results/plateau_window_check/README.md). The remaining model and figure checks are documented in [the results directory](../results/README.md).
