# Crime Hotspot Detection in Major Cities

MCA final-year project. A reproducible case study of reported crime in Chicago,
2019–2024: density-based hotspot detection (HDBSCAN), a 1 km grid baseline,
next-week forecasting with one Random Forest, and a minimal dashboard.

## Status

| Deliverable | Status |
|---|---|
| Dataset verification (4/4 PASS) | done |
| Clean analysis dataset (1,448,934 rows) | done |
| EDA figures (monthly, categories) | done |
| HDBSCAN + grid comparison (RQ1) | done |
| Next-week forecast + baseline (RQ2) | done |
| 2019→2024 hotspot shift (RQ3) | done |
| Research paper draft | done |
| Project report draft | done |
| Review deck (7 slides) | done |
| Minimal Next.js dashboard | done |

## Quick start

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python python/run_all.py
```

The raw file `data/Chicago_Crimes_2019_2024.csv` (417 MB) is not committed.

Fast reviewer demo: `.venv/bin/python python/demo_review.py` (under a minute).

Dashboard:

```bash
cd web
npm install
npm run dev
```

## Dashboard preview

![Chicago crime hotspot dashboard](docs/dashboard.png)

## Results at a glance

- 1,448,934 reported incidents; 1,423,681 (98.26%) with usable coordinates.
- HDBSCAN: 327 hotspots covering 63.2% of mappable incidents.
- Grid baseline: 68 top-decile 1 km cells covering 33.1% of incidents.
- Hotspot maps: `outputs/figures/fig3_hdbscan_map.png` and `fig4_grid_map.png`.
- Forecast: Random Forest vs historical-area-mean baseline, train 2019–2022,
  test 2023–2024; see `outputs/results/ml_results.json`.

## Repository layout

```
python/          analysis pipeline
  verify_chicago.py    raw-data contract checks
  clean_chicago.py     clean parquet + cleaning report
  eda_figures.py       Fig1 and Fig2
  hotspots.py          HDBSCAN, grid, RQ1/RQ3 figures
  ml_forecast.py       weekly panel, RF, baseline, metrics
  run_all.py           full pipeline
  fill_docs.py         fill paper/report templates
  make_ppt.py          build the 7-slide deck
  make_docs.py         render HTML/PDF/DOCX
  export_dashboard.py  copy results into web/
paper/           paper template + rendered draft
report/          project report template + rendered draft
ppt/             review deck and outline
web/             minimal Next.js dashboard (static export)
outputs/         generated figures, tables and result JSON
data/            raw + clean data (gitignored)
```

## Scope and ethics

- Reported incidents only; reporting bias is a stated limitation.
- Aggregated places and historical periods; no individual risk prediction.
- One city, one hotspot method, one grid baseline, one forecasting model.
- No real-time data, live alerts, multi-city scoring or complex infrastructure.

## Documentation

- `plan.md` — project plan and locked scope.
- `RUN.md` — commands, runtimes and outputs.
- `REPRODUCIBILITY.md` — hash, parameters, versions and seeds.
- `verification_report.md` — raw-data verification.
- `paper/paper.md` — research paper draft.
- `report/project_report.md` — project report draft.
