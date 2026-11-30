# Manuscript tables and figures

The first worksheet of the reviewed analysis workbook (SHA-256 `a58289d4a06217fe9c2753537d1b37861429ac990fd96a0bc29fd23e577eafeb`) contains 370 student records. Its six predictors and academic achievement outcome match all 2,590 corresponding values in the 370 rows of the archived nine-column model-input CSV (SHA-256 `8e8b1164b2ab3cfa456d41dc8f9b45cf7b47fa51f2163648483f748f9d941bae`). The nine tables and ten figure assets were checked against manuscript revision `b2c233b`. The tables are unchanged from the earlier verification against revision `1847e28`. This directory contains aggregate results, per-refit boundary estimates and figure checksums.

The script in `verification/` reproduced all 21 comparisons for Tables 1–3 directly from the reviewed workbook. It also recalculated raw Cronbach’s alpha from the 51 item columns across the three scales. The current manuscript reports the reviewed-workbook values of 0.948 for SE, 0.960 for PSC and 0.737 for EPA. The historical SPSS input gave 0.947 for SE and the same rounded values for PSC and EPA.

| Supporting file | Verification performed |
|---|---|
| table04_model_performance.csv | For linear regression (LR), generalised additive model (GAM) and random forest (RF), all 74 archived test positions linked to the observed AA in the model input. Recalculated all four metrics using those grades and archived predictions. For support vector regression (SVR), decision tree (DT) and multilayer perceptron (MLP), checked the previous reproduction's saved metrics. All 24 reported values match Table 4 at the reported precision. |
| table05_adjusted_coefficients.csv | The earlier analysis reconstructed the unstandardised linear model with the archived 296 training positions, an intercept, the four numeric columns and training category indicators referencing female and bachelor's degree education. Comparison with the archived estimates confirmed all 11 coefficients, HC3 standard errors and pointwise normal-reference intervals in the supporting CSV. |
| table06_PSC_removal.csv | On the same 74 test positions, recalculated metrics for LR and RF using archived predictions from the full and PSC-omitted refits. Table 6 reports the change as omitted minus full. All values match. |
| table07_feature_ranks.csv | Compared six feature rows in Table 7 with the reconciled archive of SHAP ranks, permutation ranks and bootstrap rank frequencies. In the original archived rank summary, three frequency columns referred to exact rank 1, 2 and 3. Cumulative top-three frequency is the sum of these three mutually exclusive frequencies. The current manuscript and this CSV use that cumulative definition. |
| tables08_09_operating_ranges.csv | The main-model and 200 bootstrap refits from the reviewed workbook reproduced all 48 reported values for the three predictors and four boundary types. The additional final window yielded the same result on every curve. Each bootstrap statistic summarises the refits with an identified boundary. See the [paired experiment and detection counts](plateau_window_check/README.md). |
| figure_provenance.csv | The current manuscript contains one conceptual diagram and nine analytical panels. Each analytical PNG is byte-identical to a saved output of the archived v4 notebook (SHA-256 begins `03de5393`). The exact output is located by the zero-based cell and output index in the CSV. Merely matching a file name in another notebook or figure folder does not establish this relationship. |

## Scope of verification

The English-language notebook and supplementary scripts were rerun on the reviewed workbook. The fresh outputs reproduced the reported statistics in Tables 4–9 at their published precision, including the cumulative Top-3 frequencies in Table 7. The independent plateau script reproduced both archived comparison CSVs byte for byte across the main fit and 200 bootstrap refits.

All model results refer to the analysis scores on the original fixed split. The checks for Tables 4 and 6 used archived predictions and performance summaries. Checks for Tables 5 and 7 used archived estimates. The supplemental experiment for Tables 8 and 9 compared the new refits with the archived estimates and the manuscript. The nine analytical panels were compared with the saved notebook output and the manuscript figure checksums. The attribution table ranks the six original variables. The beeswarm and SHAP bar figures display encoded columns. The boundary estimates summarise the fitted model within this sample and are exploratory.

## Evidence used

- `reviewer11_20261108` contains archived predictions and aggregate metrics for LR, GAM and RF.
- `reviewer10_20261108` contains the fixed split, HC3 estimates, full/omitted-PSC predictions and performance summaries.
- `reproduce/original_holdout_metrics_PROVISIONAL.csv` provides the archived original-model comparison for SVR, DT and MLP.
- `topk_archive_reconciliation_20261109/archived_rank_summary_explicit_fields.csv` records exact-rank and cumulative top-k definitions.
- `threshold_analysis_summary.csv` in the archived v4 analysis folder supplies estimates for Tables 8 and 9. The archived v4 notebook supplies the nine saved analytical panels.
