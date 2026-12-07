"""Generate REPRODUCIBILITY.md from the result files and installed versions."""

import json
from importlib.metadata import version
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RES = ROOT / "outputs" / "results"
OUT = ROOT / "REPRODUCIBILITY.md"

clean = json.loads((RES / "cleaning_report.json").read_text())
hot = json.loads((RES / "hotspot_summary.json").read_text())
ml = json.loads((RES / "ml_results.json").read_text())

pkgs = ["pandas", "numpy", "scikit-learn", "hdbscan", "pyproj", "pyarrow", "matplotlib", "python-pptx", "markdown", "pdf2docx"]
versions = {p: version(p) for p in pkgs}

lines = [
    "# Reproducibility log",
    "",
    "## Dataset",
    "",
    f"- Source: City of Chicago, *Crimes — 2001 to Present*",
    "  (https://data.cityofchicago.org/Public-Safety/Crimes-2001-to-Present/ijzp-q8t2)",
    "- Licence: City of Chicago data portal terms of use",
    "- Slice: incidents dated 2019-01-01 through 2024-12-31",
    f"- Raw file: `data/Chicago_Crimes_2019_2024.csv` "
    f"({clean['raw_file_size_bytes']:,} bytes)",
    f"- SHA-256: `{clean['raw_file_sha256']}`",
    f"- Raw file timestamp (retrieval proxy): {clean['raw_file_mtime']}",
    "- Note: the file was supplied locally; the exact portal download timestamp",
    "  was not recorded. The filesystem timestamp is reported as a proxy so the",
    "  provenance gap is explicit.",
    f"- Rows: {clean['input_rows']:,}",
    f"- Usable coordinates: {clean['spatial_rows']:,} "
    f"({clean['spatial_rows'] / clean['input_rows'] * 100:.2f}%)",
    f"- Missing coordinates: {clean['missing_coord_rows']:,}",
    f"- Out-of-bounds coordinates: {clean['out_of_bounds_rows']}",
    f"- Duplicate ids: {clean['duplicate_id_rows']}",
    "",
    "## Preprocessing",
    "",
    "- Version: v1.0-clean",
    "- Script: `python/clean_chicago.py`",
    "- Output: `data/clean_incidents.parquet`",
    "- Rules: parse dates; drop duplicate ids; flag missing coordinates; flag",
    "  coordinates outside 41.6–42.05 N / -88.0 to -87.5 W; derive year/month",
    "  from the parsed date.",
    "",
    "## Spatial analysis",
    "",
    f"- CRS: {hot['crs']}",
    f"- HDBSCAN: min_cluster_size={hot['hdbscan']['min_cluster_size']}, "
    f"min_samples={hot['hdbscan']['min_samples']}, "
    f"cluster_selection_method={hot['hdbscan']['cluster_selection_method']}",
    f"- Minimum reported cluster size: {hot['hdbscan']['min_incidents_floor']}",
    f"- Grid: {hot['grid']['cell_size_m']} m cells, "
    f"{hot['grid']['hotspot_percentile']}th percentile threshold "
    f"({hot['grid']['hotspot_min_incidents']:.0f} incidents)",
    "- Parameters were chosen after piloting on a 200,000-row sample; a smaller",
    "  cluster size produced over 2,000 micro-clusters. Final settings were fixed",
    "  before generating the reported results.",
    "",
    "## Forecasting",
    "",
    f"- Target: {ml['target']}",
    f"- Train: {ml['train_period'][0]} to {ml['train_period'][1]} "
    f"({ml['n_train']:,} rows)",
    f"- Test: {ml['test_period'][0]} to {ml['test_period'][1]} "
    f"({ml['n_test']:,} rows)",
    f"- Model: {ml['model']}",
    f"- Random seed: {ml['random_seed']}",
    f"- Metrics: RF MAE {ml['metrics']['random_forest']['mae']}, "
    f"RMSE {ml['metrics']['random_forest']['rmse']}; baseline MAE "
    f"{ml['metrics']['historical_average_baseline']['mae']}, RMSE "
    f"{ml['metrics']['historical_average_baseline']['rmse']}",
    "",
    "## Environment",
    "",
    "- Python: 3.14",
]
lines += [f"- {p}: {v}" for p, v in versions.items()]
lines += [
    "",
    "## Commands",
    "",
    "```bash",
    "python3 -m venv .venv",
    ".venv/bin/pip install -r requirements.txt",
    ".venv/bin/python python/run_all.py",
    ".venv/bin/python python/fill_docs.py",
    ".venv/bin/python python/export_dashboard.py",
    ".venv/bin/python python/make_ppt.py",
    "```",
    "",
    "## Generated outputs",
    "",
    "- `outputs/results/cleaning_report.json`",
    "- `outputs/results/eda_summary.json`",
    "- `outputs/results/hotspot_summary.json`",
    "- `outputs/results/hdbscan_clusters.csv`",
    "- `outputs/results/rq3_shift.json`",
    "- `outputs/results/rq3_area_change.csv`",
    "- `outputs/results/ml_results.json`",
    "- `outputs/results/ml_feature_importance.csv`",
    "- `outputs/results/ml_predictions.csv`",
    "- `outputs/figures/fig1_monthly.png` … `fig6_shift_2019_2024.png`",
    "",
    "## Known limitations of this log",
    "",
    "- The exact portal retrieval timestamp is not available (see above).",
    "- HDBSCAN and grid settings are fixed, not exhaustively tuned; sensitivity",
    "  analysis is listed as future work.",
    "- The forecast is one-week-ahead and uses reported counts only.",
]
OUT.write_text("\n".join(lines), encoding="utf-8")
print(f"Wrote {OUT}")
