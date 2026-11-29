# Theory-Guided Explainable Machine Learning for Predicting Academic Achievement in College Physical Education Courses

This collection contains the analysis code, variable definitions, scoring procedures and model results for a study of 370 students. The participant-level analysis workbook and the full study questionnaire are excluded from this collection. The original questionnaire-platform export for the 370 students was not retained.

## Materials

| File or directory | Contents |
|---|---|
| [Variable dictionary](Variable_dictionary.csv) | Definitions, coding and model use for the 51 item fields and seven analysis variables. |
| [Scoring and data provenance](Scoring_and_data_provenance.md) | Formulas for the three scale totals, data sources, historical versions, reliability estimates and model transformations. |
| [Analysis code](code/README.md) | Instructions for the fixed-holdout models, supplementary analyses, feature ranks, reliability calculations and SHAP operating ranges. |
| [Verification summary](verification/check_descriptive_tables_summary.txt) | Results of checking Tables 1–3 and recalculating item-level reliability in the reviewed workbook. |
| [Model results](results/README.md) | Aggregate results for Tables 4–9 and checksums for the manuscript figures. |
| [SHAP plateau check](results/plateau_window_check/README.md) | Paired estimates from the main random forest and 200 training bootstrap refits, including the grid-window comparison for Tables 8–9. Each row of the per-fit file represents a predictor in one fit. |

## Reliability and reproduction

Raw Cronbach’s α calculated from the reviewed workbook was 0.948 for course-specific self-efficacy (SE, eight items), 0.960 for physical self-concept (PSC, 40 items) and 0.737 for extracurricular physical activity (EPA, three items). Each estimate used 370 complete records. The historical SPSS input yielded 0.947 for SE. The scoring note identifies the data version used for each estimate.

The feature-rank reconciliation can be run using the six aggregate records supplied in `code/archived_rank_input.csv`. Refitting the models, recomputing the SHAP curves or recalculating reliability and descriptive statistics from participant records requires separate access to the appropriate study data. The [code instructions](code/README.md) identify the accepted inputs and software dependencies.
