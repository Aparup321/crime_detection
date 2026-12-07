"""Export results and figures for the static Next.js dashboard."""

import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RES = ROOT / "outputs" / "results"
FIG = ROOT / "outputs" / "figures"
WEB_DATA = ROOT / "web" / "data"
WEB_FIG = ROOT / "web" / "public" / "figures"
WEB_DATA.mkdir(parents=True, exist_ok=True)
WEB_FIG.mkdir(parents=True, exist_ok=True)

clean = json.loads((RES / "cleaning_report.json").read_text())
hot = json.loads((RES / "hotspot_summary.json").read_text())
ml = json.loads((RES / "ml_results.json").read_text())
shift = json.loads((RES / "rq3_shift.json").read_text())

summary = {
    "dataset": {
        "rows": clean["input_rows"],
        "missing_rows": clean["missing_coord_rows"],
        "spatial_share_pct": round(clean["spatial_rows"] / clean["input_rows"] * 100, 2),
        "date_min": "2019-01-01",
        "date_max": "2024-12-31",
    },
    "hotspots": {
        "hdbscan": {
            "n_hotspots": hot["hdbscan"]["n_hotspots"],
            "min_cluster_size": hot["hdbscan"]["min_cluster_size"],
            "incidents_in_hotspots": hot["hdbscan"]["incidents_in_hotspots"],
            "coverage_pct": hot["hdbscan"]["coverage_pct"],
        },
        "grid": {
            "n_hotspots": hot["grid"]["n_hotspots"],
            "incidents_in_hotspots": hot["grid"]["incidents_in_hotspots"],
            "coverage_pct": hot["grid"]["coverage_pct"],
        },
    },
    "forecast": {
        "rf_mae": ml["metrics"]["random_forest"]["mae"],
        "rf_rmse": ml["metrics"]["random_forest"]["rmse"],
        "baseline_mae": ml["metrics"]["historical_average_baseline"]["mae"],
        "baseline_rmse": ml["metrics"]["historical_average_baseline"]["rmse"],
        "improvement_pct": ml["mae_improvement_over_baseline_pct"],
    },
    "shift": {
        "cells_2019": shift["hotspot_cells_2019"],
        "cells_2024": shift["hotspot_cells_2024"],
        "shared": shift["shared_cells"],
        "only_2019": shift["only_2019"],
        "only_2024": shift["only_2024"],
    },
}
(WEB_DATA / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")

names = [
    "fig1_monthly.png", "fig2_categories.png", "fig3_hdbscan_map.png",
    "fig4_grid_map.png", "fig5_feature_importance.png",
    "fig6_shift_2019_2024.png", "fig_extra_hotspot_compare.png",
]
for name in names:
    src = FIG / name
    if src.exists():
        shutil.copy2(src, WEB_FIG / name)
    else:
        print(f"WARNING missing figure: {src}")

print(f"Wrote {WEB_DATA / 'summary.json'} and copied figures to {WEB_FIG}")
