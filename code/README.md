# Analysis code

## Running the analyses

Run the commands from the repository root. Place an unmodified copy of the reviewed workbook there as `analysis_dataset.xlsx`. Use Python 3.12 and the [package versions used in the analysis](../results/plateau_window_check/run_manifest.json). The notebook also uses Jupyter, IPython, Matplotlib and seaborn. The GAM analysis uses patsy 0.5.6.

For the predictive models and SHAP figures, copy the [analysis notebook](01_fixed_holdout_and_explanations.ipynb) into a new working directory. Set `PE_ANALYSIS_DATA` to the workbook’s absolute path before starting Jupyter, then run all cells in order.

| Purpose | Command |
|---|---|
| Tables 1–3 and scale reliability | `python verification/check_descriptive_tables.py --data analysis_dataset.xlsx` |
| HC3 regression, GAM and PSC removal | `python code/02_hc3_ablation_gam.py analysis_dataset.xlsx runs/models` |
| Table 7 bootstrap ranks | `python code/03_reconcile_bootstrap_ranks.py --output runs/ranks` |
| Tables 8–9 SHAP plateau check | `python code/05_check_plateau_windows.py analysis_dataset.xlsx runs/plateau` |

Use new output directories for each run. The rank check uses the included [rank data](archived_rank_input.csv).

## Reliability results

Across 370 complete records, Cronbach’s α was 0.948 for SE (8 items), 0.960 for PSC (40 items) and 0.737 for EPA (3 items). To calculate these in IBM SPSS Statistics 27, set the workbook path on the `/FILE` line of the [reliability syntax](04_scale_reliability.sps) and run all commands.
