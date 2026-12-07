"""Consistency checks for the generated result files.

Run after the pipeline:
    .venv/bin/python python/validate_outputs.py
"""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RES = ROOT / "outputs" / "results"

clean = json.loads((RES / "cleaning_report.json").read_text())
hot = json.loads((RES / "hotspot_summary.json").read_text())
ml = json.loads((RES / "ml_results.json").read_text())
shift = json.loads((RES / "rq3_shift.json").read_text())

checks = []


def check(name, condition, detail=""):
    checks.append((name, bool(condition), detail))


check("raw rows", clean["input_rows"] == 1_448_934, clean["input_rows"])
check("spatial rows reconcile",
      clean["spatial_rows"] == clean["input_rows"] - clean["missing_coord_rows"] - clean["out_of_bounds_rows"],
      clean["spatial_rows"])
check("no duplicate ids", clean["duplicate_id_rows"] == 0)
check("hotspot coverage <= 100", 0 < hot["hdbscan"]["coverage_pct"] <= 100,
      hot["hdbscan"]["coverage_pct"])
check("grid coverage <= 100", 0 < hot["grid"]["coverage_pct"] <= 100,
      hot["grid"]["coverage_pct"])
check("hotspot incidents sum", hot["hdbscan"]["incidents_in_hotspots"] <= clean["spatial_rows"])
check("forecast split rows", ml["n_train"] + ml["n_test"] == 23562,
      ml["n_train"] + ml["n_test"])
check("forecast metrics finite", ml["metrics"]["random_forest"]["mae"] > 0)
check("shift sets reconcile",
      shift["shared_cells"] + shift["only_2019"] == shift["hotspot_cells_2019"]
      and shift["shared_cells"] + shift["only_2024"] == shift["hotspot_cells_2024"],
      f"{shift['shared_cells']}/{shift['hotspot_cells_2019']}/{shift['hotspot_cells_2024']}")

failed = 0
for name, ok, detail in checks:
    print(f"{'PASS' if ok else 'FAIL'}  {name}" + (f"  [{detail}]" if detail != "" else ""))
    failed += 0 if ok else 1

if failed:
    raise SystemExit(f"{failed} check(s) failed")
print(f"\nAll {len(checks)} checks passed.")
