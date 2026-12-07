# Reproducibility log

## Dataset

- Source: City of Chicago, *Crimes — 2001 to Present*
  (https://data.cityofchicago.org/Public-Safety/Crimes-2001-to-Present/ijzp-q8t2)
- Licence: City of Chicago data portal terms of use
- Slice: incidents dated 2019-01-01 through 2024-12-31
- Raw file: `data/Chicago_Crimes_2019_2024.csv` (416,850,942 bytes)
- SHA-256: `073425a49ddc356b0083e1a3625b02730330e0e77a83bc7d11419995dfe4c3cf`
- Raw file timestamp (retrieval proxy): 2026-09-11
- Note: the file was supplied locally; the exact portal download timestamp
  was not recorded. The filesystem timestamp is reported as a proxy so the
  provenance gap is explicit.
- Rows: 1,448,934
- Usable coordinates: 1,423,681 (98.26%)
- Missing coordinates: 25,249
- Out-of-bounds coordinates: 4
- Duplicate ids: 0

## Preprocessing

- Version: v1.0-clean
- Script: `python/clean_chicago.py`
- Output: `data/clean_incidents.parquet`
- Rules: parse dates; drop duplicate ids; flag missing coordinates; flag
  coordinates outside 41.6–42.05 N / -88.0 to -87.5 W; derive year/month
  from the parsed date.

## Spatial analysis

- CRS: EPSG:32616 (UTM zone 16N)
- HDBSCAN: min_cluster_size=1000, min_samples=50, cluster_selection_method=eom
- Minimum reported cluster size: 15
- Grid: 1000 m cells, 90th percentile threshold (4922 incidents)
- Parameters were chosen after piloting on a 200,000-row sample; a smaller
  cluster size produced over 2,000 micro-clusters. Final settings were fixed
  before generating the reported results.

## Forecasting

- Target: weekly incident count per community area
- Train: 2019-02-25 to 2022-12-26 (15,477 rows)
- Test: 2023-01-02 to 2024-12-30 (8,085 rows)
- Model: RandomForestRegressor(n_estimators=300, min_samples_leaf=3, max_features=0.3, random_state=42)
- Random seed: 42
- Metrics: RF MAE 8.4504, RMSE 12.6206; baseline MAE 12.062, RMSE 18.217

## Environment

- Python: 3.14
- pandas: 3.0.6
- numpy: 2.5.3
- scikit-learn: 1.9.1
- hdbscan: 0.8.44
- pyproj: 3.8.0
- pyarrow: 26.0.1
- matplotlib: 3.11.2
- python-pptx: 1.0.2
- markdown: 3.11.4
- pdf2docx: 0.5.13

## Commands

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python python/run_all.py
.venv/bin/python python/fill_docs.py
.venv/bin/python python/export_dashboard.py
.venv/bin/python python/make_ppt.py
```

## Generated outputs

- `outputs/results/cleaning_report.json`
- `outputs/results/eda_summary.json`
- `outputs/results/hotspot_summary.json`
- `outputs/results/hdbscan_clusters.csv`
- `outputs/results/rq3_shift.json`
- `outputs/results/rq3_area_change.csv`
- `outputs/results/ml_results.json`
- `outputs/results/ml_feature_importance.csv`
- `outputs/results/ml_predictions.csv`
- `outputs/figures/fig1_monthly.png` … `fig6_shift_2019_2024.png`

## Known limitations of this log

- The exact portal retrieval timestamp is not available (see above).
- HDBSCAN and grid settings are fixed, not exhaustively tuned; sensitivity
  analysis is listed as future work.
- The forecast is one-week-ahead and uses reported counts only.