# How to run

## Setup (once)

Linux:

```bash
python3 -m venv .venv
.venv/bin/pip install pandas matplotlib scikit-learn pyproj pyarrow python-pptx
```

Windows:

```powershell
py -m venv .venv
.venv\Scripts\pip install pandas matplotlib scikit-learn pyproj pyarrow python-pptx
```

The raw file `data/Chicago_Crimes_2019_2024.csv` is not committed (417 MB,
gitignored). Place it in `data/` before running.

## Full pipeline

```bash
.venv/bin/python python/run_all.py
```

Order and runtime:

| Step | Script | Approx. time |
|---|---|---|
| Verify raw data | `python/verify_chicago.py` | 1-2 min |
| Clean dataset | `python/clean_chicago.py` | 1-2 min |
| EDA figures | `python/eda_figures.py` | < 10 s |
| Hotspots (HDBSCAN + grid + RQ3) | `python/hotspots.py` | 20-30 min |
| Forecasting (RF + baseline) | `python/ml_forecast.py` | 1-2 min |

## Fast reviewer demo

```bash
.venv/bin/python python/demo_review.py
```

Samples 7,000 rows per 200,000-row chunk (~56,000 rows) and prints the year
spread, missing-coordinate share, duplicate count and top categories.

## Outputs

- `verification_report.md`, `data/data_meta.json`, `fig_monthly.png`, `fig_category.png`
  (raw-data verification)
- `data/clean_incidents.parquet` (analysis dataset, gitignored)
- `outputs/figures/` — Fig1, Fig2, Fig3, Fig4, Fig5, RQ3 shift, comparison
- `outputs/results/` — cleaning report, hotspot summary, ML metrics, predictions
- `paper/paper.md`, `report/project_report.md`, `ppt/Crime_Hotspot_Review.pptx`

## Notes

- All scripts use fixed seeds (`random_state=42`) where randomness is involved.
- HDBSCAN parameters are fixed before the final run; see `REPRODUCIBILITY.md`.
- The dashboard (`web/`) reads the generated JSON/figures; it does not retrain.
