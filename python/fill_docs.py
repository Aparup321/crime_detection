"""Fill the paper/report templates from the generated result JSON files.

    .venv/bin/python python/fill_docs.py

Reads  paper/paper_template.md, report/report_template.md
Writes paper/paper.md, report/project_report.md
"""

import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
RES = ROOT / "outputs" / "results"
PAPER_T = ROOT / "paper" / "paper_template.md"
PAPER_OUT = ROOT / "paper" / "paper.md"
REPORT_T = ROOT / "report" / "report_template.md"
REPORT_OUT = ROOT / "report" / "project_report.md"

summary = json.loads((RES / "hotspot_summary.json").read_text())
ml = json.loads((RES / "ml_results.json").read_text())
shift = json.loads((RES / "rq3_shift.json").read_text())

h, g = summary["hdbscan"], summary["grid"]
m = ml["metrics"]
imp = {row["feature"]: row["importance_pct"] for row in ml["top_features"]}
area_csv = RES / "rq3_area_change.csv"
if area_csv.exists():
    area_df = pd.read_csv(area_csv, index_col=0)
    area_df.index.name = "community_area"
    up_rows = area_df.nlargest(4, "change_pp").reset_index()
    down_rows = area_df.nsmallest(4, "change_pp").reset_index()
else:
    up_rows = pd.DataFrame(shift["largest_share_increase_pp"][:4]).rename(columns={"community_area": "community_area"})
    down_rows = pd.DataFrame(shift["largest_share_decrease_pp"][:4]).rename(columns={"community_area": "community_area"})

up = ", ".join(f"area {int(row.community_area)} ({row.change_pp:+.2f} pp)" for row in up_rows.head(3).itertuples())
down = ", ".join(f"area {int(row.community_area)} ({row.change_pp:+.2f} pp)" for row in down_rows.head(3).itertuples())

area_rows = []
for row in list(up_rows.itertuples()) + list(down_rows.itertuples()):
    area_rows.append(f"| {int(row.community_area)} | {row.change_pp:+.2f} |")

values = {
    "HDB_N": f"{h['n_hotspots']:,}",
    "HDB_COV": f"{h['coverage_pct']:.1f}",
    "HDB_INCIDENTS": f"{h['incidents_in_hotspots']:,}",
    "HDB_MEDIAN": f"{h['median_hotspot_incidents']:,}",
    "HDB_MAX": f"{h['largest_hotspot_incidents']:,}",
    "GRID_N": f"{g['n_hotspots']:,}",
    "GRID_COV": f"{g['coverage_pct']:.1f}",
    "GRID_INCIDENTS": f"{g['incidents_in_hotspots']:,}",
    "GRID_THRESH": f"{g['hotspot_min_incidents']:.0f}",
    "OVERLAP": f"{g['cells_with_hdbscan_points']:,}",
    "OVERLAP_PCT": f"{g['share_of_grid_hotspots_with_hdbscan_points_pct']:.0f}",
    "RF_MAE": f"{m['random_forest']['mae']:.2f}",
    "RF_RMSE": f"{m['random_forest']['rmse']:.2f}",
    "BASE_MAE": f"{m['historical_average_baseline']['mae']:.2f}",
    "BASE_RMSE": f"{m['historical_average_baseline']['rmse']:.2f}",
    "RF_IMP": f"{ml['mae_improvement_over_baseline_pct']:.1f}",
    "N_TRAIN": f"{ml['n_train']:,}",
    "N_TEST": f"{ml['n_test']:,}",
    "IMP_ROLL4": f"{imp.get('roll_4', 0):.1f}",
    "IMP_ROLL8": f"{imp.get('roll_8', 0):.1f}",
    "IMP_LAG1": f"{imp.get('lag_1', 0):.1f}",
    "IMP_LAG2": f"{imp.get('lag_2', 0):.1f}",
    "IMP_LAG3": f"{imp.get('lag_3', 0):.1f}",
    "IMP_LAG4": f"{imp.get('lag_4', 0):.1f}",
    "IMP_AREA": f"{imp.get('area identity', 0):.1f}",
    "IMP_COS": f"{imp.get('cos_woy', 0):.1f}",
    "IMP_WOY": f"{imp.get('week_of_year', 0):.1f}",
    "IMP_SIN": f"{imp.get('sin_woy', 0):.1f}",
    "SHARED": f"{shift['shared_cells']:,}",
    "ONLY19": f"{shift['only_2019']:,}",
    "ONLY24": f"{shift['only_2024']:,}",
    "CELLS19": f"{shift['hotspot_cells_2019']:,}",
    "CELLS24": f"{shift['hotspot_cells_2024']:,}",
    "JACCARD": f"{shift['jaccard_overlap_pct']:.1f}",
    "AREA_UP": up,
    "AREA_DOWN": down,
    "AREA_TABLE": "\n".join(area_rows),
}


def fill(template: Path, output: Path) -> None:
    text = template.read_text(encoding="utf-8")
    for key, value in values.items():
        text = text.replace("{{" + key + "}}", value)
    leftover = [line for line in text.splitlines() if "{{" in line]
    if leftover:
        raise SystemExit(f"Unfilled placeholders in {template}: {leftover[:3]}")
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(text, encoding="utf-8")
    print(f"Wrote {output}")


fill(PAPER_T, PAPER_OUT)
if REPORT_T.exists():
    fill(REPORT_T, REPORT_OUT)
