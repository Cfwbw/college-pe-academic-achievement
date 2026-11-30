# Analysis code

Reference manuscript: *Theory-Guided Explainable Machine Learning for Predicting Academic Achievement in College Physical Education Courses* (Git revision `b2c233b`).

## Data and variable selection

The examples use `analysis_dataset.xlsx` for the reviewed workbook and `model_input.csv` for the archived model input. These are English filename aliases. Use the path to the file you have, or rename a copy without resaving it. The reviewed workbook contains the data on its first worksheet and has 370 rows, 51 item columns and seven analysis columns. Its SHA-256 is `a58289d4a06217fe9c2753537d1b37861429ac990fd96a0bc29fd23e577eafeb`.

For correlations and prediction, scripts 01 and 02 select the seven analysis columns by name: `gender`, `age`, `parents highest level of education`, `SE`, `PSC`, `EPA` and `AA`. The six predictor values and the outcome match the archived model input in all 370 row positions. Reliability uses the 51 item columns. See `Scoring_and_data_provenance.md` for version differences and the provenance of the item data.

## Running the analyses

The commands below start in the folder containing the workbook and the `code` directory. Use a new run directory to keep the published summaries and notebook separate from fresh output.

1. **Fixed-holdout models and explanations.** Copy `code/01_fixed_holdout_and_explanations.ipynb` into a new subdirectory of the workbook folder, open the copy in Jupyter, and run its cells in sequence with the kernel working in that subdirectory. For a specific input, set the environment variable `PE_ANALYSIS_DATA` to the workbook or archived CSV path before starting Jupyter. Otherwise the notebook looks in the working directory and then in its parent for the English aliases or a recognised input checksum. It writes new figures and summaries in the kernel working directory. The workbook reader requires `openpyxl` (version 3.1.0 or later for pandas 2.2.2).
2. **HC3 regression, PSC removal and GAM.** Run `python code/02_hc3_ablation_gam.py analysis_dataset.xlsx runs/supplement`. The script checks the input SHA-256 and creates the output directory. It supports the current workbook, the earlier seven-column workbook (first worksheet) and the archived CSV identified below.
3. **Archived bootstrap ranks.** Run `python code/03_reconcile_bootstrap_ranks.py --output runs/ranks`. Keep `archived_rank_input.csv` next to the script. It contains six aggregate predictor records. The command converts archived exact-rank proportions to cumulative Top-k proportions.
4. **Scale reliability.** Open `code/04_scale_reliability.sps` in IBM SPSS Statistics 27. Set the working directory to the workbook folder or enter the full workbook path on the `/FILE` line. Run all commands. The import reads cells `A1:AY371` from the first worksheet, with variable names in row 1 and one student per subsequent row.
5. **Paired check of the plateau search (Tables 8 and 9).** Run `python code/05_check_plateau_windows.py analysis_dataset.xlsx runs/plateau` from the workbook folder. The script creates `runs/plateau` and requires that path to be new. It fits the main random forest and 200 training-set bootstrap forests. For each fit it evaluates both window rules on the same held-out SHAP curves and reports valid counts, medians and quartiles. The package versions are recorded in [the run manifest](../results/plateau_window_check/run_manifest.json).

## Reliability results

The three `RELIABILITY` blocks follow the item lists used on 26 May 2025. Each coefficient is raw Cronbach’s α calculated from its item columns in their stored scoring direction. EPA uses intensity, duration and frequency as three items. The current-workbook coefficients below were verified independently from the item covariance matrices. Parentheses give the values at the precision reported in the corresponding manuscript. Verification of the supplied syntax in IBM SPSS Statistics 27 is pending. The local SPSS engine reported a license error during startup, before executing commands. The Python verification command below performs the three reliability checks independently of SPSS.

| Scale | Item columns | Valid / excluded | Current workbook and manuscript α | Archived SPSS α, reported in manuscript revision 1847e28 |
|---|---|---|---:|---:|
| Course-specific self-efficacy (SE) | S1–S8 | 370 / 0 | 0.947574582 (0.948) | 0.946585926 (0.947) |
| Physical self-concept (PSC) | P1–P40 | 370 / 0 | 0.960010937 (0.960) | 0.959954140 (0.960) |
| Extracurricular physical activity (EPA) | EPA1–EPA3 | 370 / 0 | 0.737419803 (0.737) | 0.737419803 (0.737) |

The historical coefficients were calculated from the archived SPSS reliability input (SHA-256 `8b3c099bda07dce8785b6701bcbfbd6f22a4bcfbf0b4fb39d120e51afbfc91b3`). The corresponding analyses in the archived SPSS Viewer output are the 7th (SE), 8th (PSC) and 12th (EPA). The 13th repeats the EPA result. The item lists also appear in `statistics.jnl` at lines 1876–1879, 1884–1888 and 1909–1912. The SE and PSC item data in the reviewed workbook differ from that historical input.

## Model and figure coverage

| Code | Manuscript coverage and verification |
|---|---|
| Notebook cells 3–15 | Data checks, Spearman correlations, training-only preprocessing, fixed 296/74 split, and test-set performance of LR, SVR, DT, RF and MLP. Cell numbers count Markdown and code cells from one. |
| Notebook cells 11 and 17 | Held-out SHAP and 30-repeat permutation importance. The two archived SHAP panels and the permutation panel matched the manuscript image files byte for byte. The grouped ranking table sums the mean absolute SHAP contributions of constituent dummy columns. |
| Notebook cells 11, 19 and 21 | Two hundred training bootstrap refits on the fixed test set, LOWESS operating ranges, SHAP dependence and PDP/ICE. Six archived dependence/PDP–ICE panels matched the manuscript images. Starting at the transition end, the plateau search now checks every complete five-point window, including points 196–200. The historical loop stopped at points 195–199. If the smoothed contribution is negative at every grid point, the transition search uses the largest absolute slope as its anchor. |
| Script 02 | Unstandardised OLS coefficients with HC3 normal-reference intervals, full and PSC-omitted LR/RF, and penalised Gaussian GAM with three-fold selection on training data. Aggregate files contain model performance, coefficients and differences. MAPE is a percentage. |
| Script 03 | The archive labels the proportions at exact ranks 1, 2 and 3 as `top1_freq`, `top2_freq` and `top3_freq`. Script 03 sums those proportions for cumulative Top-3 in Table 7. The three cumulative Top-3 frequencies are 1.000. Exact Top-1 frequencies are 0.565 (PSC), 0.320 (SE) and 0.115 (EPA). The script reads the accompanying archived summary independently of any new notebook run. In fresh notebook output, `top1_freq`, `top2_freq` and `top3_freq` are cumulative. The `exact_rank1_freq`, `exact_rank2_freq` and `exact_rank3_freq` fields give frequencies at each individual rank. |

Run `python verification/check_descriptive_tables.py --data analysis_dataset.xlsx` from the workbook folder to verify the 21 comparisons for Tables 1–3 and all three current item-level α values (Python 3.10 or later and `openpyxl`). For Tables 8 and 9, script 05 fitted the main random forest and all 200 bootstrap forests and recomputed the held-out SHAP curves from the reviewed workbook. Comparing both search rules on every curve reproduced the manuscript’s 48 operating-range values. The per-fit comparisons and valid counts appear in [the supplemental results](../results/plateau_window_check/README.md). The remaining model and figure checks are documented in [the results directory](../results/README.md).

**Version history and environment**

- The saved-output version of the v4 notebook that matches the manuscript figure files has original SHA-256 `03de53936fa7fc789f9ff2b8ee342e4f9c91105d25dc953eb918fbb3fc1085b6`. Its recorded environment includes Python 3.12.7, pandas 2.2.2, scikit-learn 1.5.1 and SHAP 0.47.2. The notebook also imports NumPy, SciPy, statsmodels, matplotlib, seaborn and IPython.
- A second v4 copy (SHA-256 `fe08837527e94275a65a0fb2fd3de5b071d811821be2f6cee348157fa409ef8b`) is named in an earlier holdout audit. Its four changed source cells concern display labels. An earlier notebook (SHA-256 `98172745e18aa866094c35cdf8619a8592484aa74ee227c3f01e14851298eb51`) performs its original SHAP calculations on training observations; the figure-to-source mapping above is for the later holdout notebook.
- For script 02 the preserved run manifests report Python 3.12.14, NumPy 1.26.4, pandas 2.2.2, SciPy 1.13.1, scikit-learn 1.5.1, statsmodels 0.14.2 and patsy 0.5.6. SHAP was not needed for these two supplementary regression analyses.
- Original component hashes for script 02: `run_reviewer10_supplement.py` SHA-256 `b5569ae6c5b1e27aa84749063896220fd8b135c969eda9353b7f1fa6cc55996b`; `run_reviewer11_supplement.py` SHA-256 `cb928a8e68596f10d81494e9f831de7825f24bfe39769bf347cb72f800837134`; shared `run_analysis.py` SHA-256 `8d73c46bd35c511ad76ac63304e5bf457a07f57f0736ef9bc6d1420161f3215e`. Original rank-reconciliation script SHA-256 `b45f953cc445dbf2190177ffc6577105f5beab2924ef68938268d5c9e666ac19`.
- The earlier seven-column workbook has SHA-256 `67a9b13a4a67b5680d72b65d5315f2120fd66ec1f9335aadf358a50ea423d517`. The archived nine-column input for the saved supplementary fits has SHA-256 `8e8b1164b2ab3cfa456d41dc8f9b45cf7b47fa51f2163648483f748f9d941bae`. The same-named CSV in the archived-figure folder has a different hash, but all six model variables and the outcome agree row by row. The original questionnaire-platform export for this sample was not retained.
