# Project status

## Completed in this build

| Area | Deliverable | Location |
|---|---|---|
| Data verification | 4/4 contract checks, hash and file timestamp | `verification_report.md`, `data/data_meta.json` |
| Cleaning | 1,448,934-row analysis parquet + rejected-row counts | `data/clean_incidents.parquet`, `outputs/results/cleaning_report.json` |
| EDA | Monthly curve, category bar, descriptive stats | `outputs/figures/fig1_monthly.png`, `fig2_categories.png` |
| Hotspots (RQ1) | HDBSCAN + 1 km grid, maps, comparison | `outputs/results/hotspot_summary.json`, `fig3`, `fig4` |
| Shift (RQ3) | 2019 vs 2024 grid persistence and area change | `outputs/results/rq3_shift.json`, `fig6` |
| Forecast (RQ2) | Weekly panel, RF, baseline, metrics, importance | `outputs/results/ml_results.json`, `fig5` |
| Paper | 10-section draft with figures and tables | `paper/paper.md` (template: `paper/paper_template.md`) |
| Report | Project report draft | `report/project_report.md` |
| Deck | 7-slide review deck + outline | `ppt/Crime_Hotspot_Review.pptx`, `ppt/slides.md` |
| Dashboard | Static Next.js summary page | `web/` |
| Reproducibility | Hash, parameters, versions, seeds, commands | `REPRODUCIBILITY.md` |
| Review prep | Demo order, numbers, likely Q&A | `REVIEW_GUIDE.md` |

## Key results

- 1,448,934 reported incidents; 1,423,681 (98.26%) with usable coordinates.
- 25,249 rows (1.74%) lack coordinates; 4 are out of bounds; 0 duplicates.
- HDBSCAN and grid hotspot counts/coverage: see
  `outputs/results/hotspot_summary.json`.
- Forecast: Random Forest MAE 8.45 / RMSE 12.62 vs historical-average baseline
  MAE 12.06 / RMSE 18.22 (29.9% MAE improvement).
- 2019→2024: 51 of 66/68 top-decile cells persist; Jaccard 61.4%.

## Reproduce

```bash
.venv/bin/python python/run_all.py      # analysis, 25–35 min
.venv/bin/python python/fill_docs.py    # fill paper/report
.venv/bin/python python/make_docs.py    # HTML/PDF/DOCX
.venv/bin/python python/export_dashboard.py
.venv/bin/python python/make_ppt.py
```

## Remaining manual tasks

- Read the final paper top to bottom and fix any wording that does not match
  the generated hotspot numbers.
- Add student/guide names to the report cover.
- Check figure and table numbering after any edits.
- Practise the 5-minute demo with `REVIEW_GUIDE.md`.
- Commit only when the team is ready; generated data stays gitignored.
