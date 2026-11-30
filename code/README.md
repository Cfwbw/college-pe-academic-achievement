# Analysis code

## Running the analyses

Run the commands from the repository root. Place an unmodified copy of the reviewed workbook there as `analysis_dataset.xlsx`. The Python analyses used Python 3.12, NumPy 1.26.4, pandas 2.2.2, SciPy 1.13.1, scikit-learn 1.5.1, statsmodels 0.14.2, SHAP 0.47.2 and openpyxl 3.1.5. The notebook also uses Jupyter, IPython, Matplotlib and seaborn. The GAM analysis uses patsy 0.5.6.

For the predictive models and SHAP figures, copy the [analysis notebook](01_fixed_holdout_and_explanations.ipynb) into a new working directory such as `runs/notebook/`. Set `PE_ANALYSIS_DATA` to the workbook’s absolute path before starting Jupyter, then run all cells in order.

The notebook also writes `table_1_sample_characteristics.csv` and `table_3_aa_by_group.csv` in its working directory. Table 1 uses the full sample as the denominator for percentages. Table 3 summarises AA by gender and parental education using sample standard deviations and linearly interpolated quartiles.

| Purpose | Command |
|---|---|
| HC3 regression, GAM and PSC removal | `python code/02_hc3_ablation_gam.py analysis_dataset.xlsx runs/models` |
| Table 7 bootstrap ranks | `python code/03_reconcile_bootstrap_ranks.py --input runs/notebook/shap_rank_stability.csv --output runs/ranks` |
| Tables 8–9 SHAP plateau check | `python code/05_check_plateau_windows.py analysis_dataset.xlsx runs/plateau` |

Use new output directories for each run. Run the notebook before the Table 7 check and supply the path to its `shap_rank_stability.csv` file.

The Tables 8–9 check includes the last complete five-point window. It compares the 12 main estimates in Table 8 and the 36 bootstrap medians and quartiles in Table 9 with the manuscript values to two decimal places.

## Reliability results

Across 370 complete records, Cronbach’s α was 0.948 for SE (8 items), 0.960 for PSC (40 items) and 0.737 for EPA (3 items). To calculate these in IBM SPSS Statistics 27, set the workbook path on the `/FILE` line of the [reliability syntax](04_scale_reliability.sps) and run all commands.
