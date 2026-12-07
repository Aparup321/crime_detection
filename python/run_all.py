"""Run the complete reproducible pipeline in order.

Usage:
    .venv/bin/python python/run_all.py

Runtime on a 12-core laptop: about 25-35 minutes, dominated by HDBSCAN.
"""

import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STEPS = [
    ("verify raw dataset", "python/verify_chicago.py"),
    ("build clean dataset", "python/clean_chicago.py"),
    ("EDA figures", "python/eda_figures.py"),
    ("hotspot detection (HDBSCAN + grid + RQ3)", "python/hotspots.py"),
    ("weekly forecasting (RF + baseline)", "python/ml_forecast.py"),
]

start = time.time()
for label, script in STEPS:
    print(f"\n=== {label} ===", flush=True)
    t0 = time.time()
    subprocess.run([sys.executable, str(ROOT / script)], check=True, cwd=ROOT)
    print(f"--- {label} finished in {time.time() - t0:.1f}s ---", flush=True)

print(f"\nPipeline complete in {(time.time() - start) / 60:.1f} minutes.")
