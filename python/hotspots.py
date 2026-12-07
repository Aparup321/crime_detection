"""Hotspot detection: HDBSCAN (primary) and 1 km grid (baseline).

Outputs
-------
outputs/results/hotspot_summary.json     counts, coverage, parameters
outputs/results/hdbscan_clusters.csv     cluster sizes / centroids / labels
outputs/results/rq3_shift.json           2019 vs 2024 grid hotspot shift
outputs/results/rq3_area_change.csv      community-area share change
outputs/figures/fig3_hdbscan_map.png
outputs/figures/fig4_grid_map.png
outputs/figures/fig_extra_hotspot_compare.png  (side-by-side visual overlap)
outputs/figures/fig6_shift_2019_2024.png  (RQ3)

Method notes
------------
- WGS84 -> EPSG:32616 (UTM zone 16N) for metric distances.
- HDBSCAN: min_cluster_size=200, min_samples=20 (fixed after a 200k pilot;
  not tuned on the final result). Clusters below the safe-aggregation floor
  of 15 incidents are suppressed (none occur at this setting).
- Grid: 1 km x 1 km cells aligned to UTM 16N. A cell is a hotspot when its
  six-year count is in the top decile of non-empty cells (90th percentile).
  This mirrors the selective output of HDBSCAN instead of labelling nearly
  every occupied cell as hot.
"""

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
import numpy as np
import pandas as pd
from pyproj import Transformer
from sklearn.cluster import HDBSCAN

ROOT = Path(__file__).resolve().parent.parent
PARQUET = ROOT / "data" / "clean_incidents.parquet"
OUT = ROOT / "outputs"
FIG = OUT / "figures"
RES = OUT / "results"
FIG.mkdir(parents=True, exist_ok=True)
RES.mkdir(parents=True, exist_ok=True)

RANDOM_SEED = 42
MIN_CLUSTER_SIZE = 200
MIN_SAMPLES = 20
MIN_INCIDENTS = 15          # safe-aggregation floor for reported hotspots
GRID_SIZE_M = 1000
GRID_PERCENTILE = 90

plt.rcParams.update({
    "figure.dpi": 150,
    "savefig.dpi": 200,
    "font.size": 9,
    "axes.titlesize": 11,
    "axes.labelsize": 9,
})

print("Loading clean incidents ...", flush=True)
df = pd.read_parquet(
    PARQUET,
    columns=["date", "year", "primary_type", "community_area", "latitude",
             "longitude", "coord_valid"],
)
df = df[df["coord_valid"]].reset_index(drop=True)
print(f"Spatial incidents: {len(df):,}", flush=True)

transformer = Transformer.from_crs("EPSG:4326", "EPSG:32616", always_xy=True)
x, y = transformer.transform(df["longitude"].to_numpy(), df["latitude"].to_numpy())
coords = np.column_stack([x, y]).astype("float64")
df["x"] = x
df["y"] = y
x0, y0 = float(x.min()), float(y.min())

# ---------------------------------------------------------------- HDBSCAN ---
print(f"Running HDBSCAN on {len(coords):,} points ...", flush=True)
model = HDBSCAN(
    min_cluster_size=MIN_CLUSTER_SIZE,
    min_samples=MIN_SAMPLES,
    cluster_selection_method="eom",
    algorithm="kd_tree",
    n_jobs=-1,
    copy=True,
)
labels = model.fit_predict(coords)
df["cluster"] = labels
n_clusters_raw = int(len(set(labels)) - (1 if -1 in labels else 0))

sizes = pd.Series(labels).value_counts().drop(-1, errors="ignore")
kept = sizes[sizes >= MIN_INCIDENTS]
df.loc[~df["cluster"].isin(kept.index), "cluster"] = -1
n_clusters = int(len(kept))
in_hotspot = int((df["cluster"] != -1).sum())
coverage_hdb = in_hotspot / len(df) * 100
print(f"HDBSCAN clusters: {n_clusters_raw} raw, {n_clusters} reported, "
      f"coverage {coverage_hdb:.1f}%", flush=True)

# cluster profiles
profiles = []
for cid, grp in df[df["cluster"] != -1].groupby("cluster"):
    cx, cy = grp["x"].mean(), grp["y"].mean()
    dist = np.hypot(grp["x"] - cx, grp["y"] - cy)
    lon, lat = transformer.transform(cx, cy, direction="INVERSE")
    top_type = grp["primary_type"].value_counts().index[0]
    area = grp["community_area"].dropna()
    top_area = int(area.mode().iloc[0]) if len(area) else -1
    profiles.append({
        "cluster": int(cid),
        "incidents": int(len(grp)),
        "centroid_lon": round(float(lon), 6),
        "centroid_lat": round(float(lat), 6),
        "radius_p95_m": round(float(np.percentile(dist, 95)), 1),
        "top_crime_type": top_type,
        "top_community_area": top_area,
    })
profile_df = pd.DataFrame(profiles).sort_values("incidents", ascending=False)
profile_df.to_csv(RES / "hdbscan_clusters.csv", index=False)

# ---------------------------------------------------------------- grid ------
print("Computing 1 km grid baseline ...", flush=True)
ix = np.floor((df["x"].to_numpy() - x0) / GRID_SIZE_M).astype("int32")
iy = np.floor((df["y"].to_numpy() - y0) / GRID_SIZE_M).astype("int32")
df["cell_x"] = ix
df["cell_y"] = iy
cell_counts = df.groupby(["cell_x", "cell_y"]).size().rename("incidents").reset_index()
threshold = float(np.percentile(cell_counts["incidents"], GRID_PERCENTILE))
hot_cells = cell_counts[cell_counts["incidents"] >= threshold].copy()
hot_keys = set(zip(hot_cells["cell_x"], hot_cells["cell_y"]))
df["grid_hot"] = [ (a, b) in hot_keys for a, b in zip(df["cell_x"], df["cell_y"]) ]
in_grid = int(df["grid_hot"].sum())
coverage_grid = in_grid / len(df) * 100
print(f"Grid cells: {len(cell_counts):,} non-empty, {len(hot_cells):,} hotspots "
      f"(>= {threshold:.0f} incidents), coverage {coverage_grid:.1f}%", flush=True)

# visual overlap (descriptive only): grid hotspot cells containing HDBSCAN points
hdb_cells = set(zip(df.loc[df["cluster"] != -1, "cell_x"],
                    df.loc[df["cluster"] != -1, "cell_y"]))
overlap_cells = len(hot_keys & hdb_cells)
overlap_pct = overlap_cells / len(hot_keys) * 100
print(f"Grid hotspot cells touched by HDBSCAN points: {overlap_cells} "
      f"({overlap_pct:.1f}%)", flush=True)

summary = {
    "spatial_incidents": int(len(df)),
    "crs": "EPSG:32616 (UTM zone 16N)",
    "hdbscan": {
        "min_cluster_size": MIN_CLUSTER_SIZE,
        "min_samples": MIN_SAMPLES,
        "cluster_selection_method": "eom",
        "min_incidents_floor": MIN_INCIDENTS,
        "n_clusters_raw": n_clusters_raw,
        "n_hotspots": n_clusters,
        "incidents_in_hotspots": in_hotspot,
        "coverage_pct": round(coverage_hdb, 2),
        "noise_pct": round(100 - coverage_hdb, 2),
        "median_hotspot_incidents": int(kept.median()),
        "largest_hotspot_incidents": int(kept.max()),
    },
    "grid": {
        "cell_size_m": GRID_SIZE_M,
        "non_empty_cells": int(len(cell_counts)),
        "hotspot_percentile": GRID_PERCENTILE,
        "hotspot_min_incidents": threshold,
        "n_hotspots": int(len(hot_cells)),
        "incidents_in_hotspots": in_grid,
        "coverage_pct": round(coverage_grid, 2),
        "cells_with_hdbscan_points": overlap_cells,
        "share_of_grid_hotspots_with_hdbscan_points_pct": round(overlap_pct, 1),
    },
    "parameters": {"random_seed": RANDOM_SEED},
}
(RES / "hotspot_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")

# ---------------------------------------------------------------- figures ---
print("Plotting HDBSCAN map ...", flush=True)
rng = np.random.default_rng(RANDOM_SEED)
n = len(df)
plot_idx = rng.choice(n, size=min(n, 500_000), replace=False)
plot = df.iloc[plot_idx]
noise = plot[plot["cluster"] == -1]
fig, ax = plt.subplots(figsize=(7.2, 9.2))
ax.scatter((noise["x"] - x0) / 1000, (noise["y"] - y0) / 1000, s=0.15,
           c="#d9d9d9", linewidths=0, rasterized=True, label="Noise")
cmap = plt.get_cmap("tab20")
for k, (cid, grp) in enumerate(plot[plot["cluster"] != -1].groupby("cluster")):
    ax.scatter((grp["x"] - x0) / 1000, (grp["y"] - y0) / 1000, s=0.25,
               color=cmap(k % 20), linewidths=0, rasterized=True)
for rank, row in enumerate(profile_df.head(12).itertuples(), start=1):
    cx = (transformer.transform(row.centroid_lon, row.centroid_lat)[0] - x0) / 1000
    cy = (transformer.transform(row.centroid_lon, row.centroid_lat)[1] - y0) / 1000
    ax.annotate(str(rank), (cx, cy), fontsize=7, fontweight="bold",
                ha="center", va="center",
                bbox=dict(boxstyle="circle,pad=0.15", fc="white", ec="#333333", lw=0.5))
ax.set_title(f"HDBSCAN hotspots, Chicago 2019-2024\n"
             f"{n_clusters} hotspots, {coverage_hdb:.1f}% of incidents")
ax.set_xlabel("Easting (km, UTM 16N)")
ax.set_ylabel("Northing (km, UTM 16N)")
ax.set_aspect("equal")
ax.legend(loc="lower left", markerscale=8, frameon=False)
fig.tight_layout()
fig.savefig(FIG / "fig3_hdbscan_map.png")
plt.close(fig)

print("Plotting grid map ...", flush=True)
fig, ax = plt.subplots(figsize=(7.2, 9.2))
all_polys = []
for row in cell_counts.itertuples():
    xl = (row.cell_x * GRID_SIZE_M) / 1000
    yl = (row.cell_y * GRID_SIZE_M) / 1000
    all_polys.append([(xl, yl), (xl + 1, yl), (xl + 1, yl + 1), (xl, yl + 1)])
ax.add_collection(PolyCollection(all_polys, facecolors="#e8e8e8",
                                 edgecolors="none", rasterized=True))
hot_polys = []
for row in hot_cells.itertuples():
    xl = (row.cell_x * GRID_SIZE_M) / 1000
    yl = (row.cell_y * GRID_SIZE_M) / 1000
    hot_polys.append([(xl, yl), (xl + 1, yl), (xl + 1, yl + 1), (xl, yl + 1)])
ax.add_collection(PolyCollection(hot_polys, facecolors="#c0392b",
                                 edgecolors="white", linewidths=0.2,
                                 rasterized=True))
ax.autoscale_view()
ax.set_title(f"1 km grid baseline, Chicago 2019-2024\n"
             f"{len(hot_cells)} hotspot cells, {coverage_grid:.1f}% of incidents")
ax.set_xlabel("Easting (km, UTM 16N)")
ax.set_ylabel("Northing (km, UTM 16N)")
ax.set_aspect("equal")
fig.tight_layout()
fig.savefig(FIG / "fig4_grid_map.png")
plt.close(fig)

print("Plotting side-by-side comparison ...", flush=True)
fig, axes = plt.subplots(1, 2, figsize=(12.5, 8.2))
ax = axes[0]
ax.scatter((noise["x"] - x0) / 1000, (noise["y"] - y0) / 1000, s=0.1,
           c="#e0e0e0", linewidths=0, rasterized=True)
for k, (cid, grp) in enumerate(plot[plot["cluster"] != -1].groupby("cluster")):
    ax.scatter((grp["x"] - x0) / 1000, (grp["y"] - y0) / 1000, s=0.2,
               color=cmap(k % 20), linewidths=0, rasterized=True)
ax.set_title(f"(a) HDBSCAN: {n_clusters} hotspots\n{coverage_hdb:.1f}% coverage")
ax.set_aspect("equal")
ax.set_xlabel("Easting (km)")
ax.set_ylabel("Northing (km)")

ax = axes[1]
ax.add_collection(PolyCollection(all_polys, facecolors="#e8e8e8",
                                 edgecolors="none", rasterized=True))
ax.add_collection(PolyCollection(hot_polys, facecolors="#c0392b",
                                 edgecolors="white", linewidths=0.2,
                                 rasterized=True))
ax.autoscale_view()
ax.set_title(f"(b) 1 km grid: {len(hot_cells)} hotspot cells\n{coverage_grid:.1f}% coverage")
ax.set_aspect("equal")
ax.set_xlabel("Easting (km)")
ax.set_ylabel("Northing (km)")
fig.suptitle("HDBSCAN vs grid-based hotspot detection (visual overlap)", y=0.98)
fig.tight_layout()
fig.savefig(FIG / "fig_extra_hotspot_compare.png")
plt.close(fig)

# ---------------------------------------------------------------- RQ3 -------
print("Computing 2019 vs 2024 shift ...", flush=True)
cells_by_year = {}
for yr in (2019, 2024):
    sub = df[df["year"] == yr]
    counts = sub.groupby(["cell_x", "cell_y"]).size().rename("incidents").reset_index()
    thr = float(np.percentile(counts["incidents"], GRID_PERCENTILE))
    hc = counts[counts["incidents"] >= thr].copy()
    hc["centroid_x"] = hc["cell_x"] * GRID_SIZE_M + x0 + GRID_SIZE_M / 2
    hc["centroid_y"] = hc["cell_y"] * GRID_SIZE_M + y0 + GRID_SIZE_M / 2
    lon, lat = transformer.transform(hc["centroid_x"].to_numpy(),
                                     hc["centroid_y"].to_numpy(),
                                     direction="INVERSE")
    hc["lon"], hc["lat"] = lon, lat
    cells_by_year[yr] = hc
    print(f"  {yr}: {len(hc)} hotspot cells (>= {thr:.0f} incidents)", flush=True)

set19 = set(zip(cells_by_year[2019]["cell_x"], cells_by_year[2019]["cell_y"]))
set24 = set(zip(cells_by_year[2024]["cell_x"], cells_by_year[2024]["cell_y"]))
only19, only24, both = set19 - set24, set24 - set19, set19 & set24
jaccard = len(both) / len(set19 | set24) * 100

fig, ax = plt.subplots(figsize=(7.2, 9.2))
def polys_for(keys, color, alpha=1.0):
    p = []
    for a, b in keys:
        xl = (a * GRID_SIZE_M) / 1000
        yl = (b * GRID_SIZE_M) / 1000
        p.append([(xl, yl), (xl + 1, yl), (xl + 1, yl + 1), (xl, yl + 1)])
    ax.add_collection(PolyCollection(p, facecolors=color, edgecolors="white",
                                     linewidths=0.2, alpha=alpha, rasterized=True))
polys_for(only19, "#2e86c1")
polys_for(only24, "#c0392b")
polys_for(both, "#7d3c98")
ax.autoscale_view()
ax.set_title("Hotspot shift 2019 to 2024 (1 km grid, top decile each year)\n"
             f"2019 only: {len(only19)} | both: {len(both)} | 2024 only: {len(only24)}")
ax.set_xlabel("Easting (km, UTM 16N)")
ax.set_ylabel("Northing (km, UTM 16N)")
ax.set_aspect("equal")
fig.tight_layout()
fig.savefig(FIG / "fig6_shift_2019_2024.png")
plt.close(fig)

# community-area share change
area_year = (df[(df["community_area"].notna()) & (df["community_area"] > 0)]
             .groupby(["year", "community_area"]).size().rename("incidents")
             .reset_index())
totals = area_year.groupby("year")["incidents"].transform("sum")
area_year["share_pct"] = area_year["incidents"] / totals * 100
wide = area_year.pivot(index="community_area", columns="year", values="share_pct").fillna(0)
wide["change_pp"] = wide[2024] - wide[2019]
wide = wide.sort_values("change_pp", ascending=False)
wide.round(2).to_csv(RES / "rq3_area_change.csv")
top_up = wide.head(5)
top_down = wide.sort_values("change_pp").head(5)

shift = {
    "grid_cell_size_m": GRID_SIZE_M,
    "percentile": GRID_PERCENTILE,
    "hotspot_cells_2019": len(set19),
    "hotspot_cells_2024": len(set24),
    "shared_cells": len(both),
    "only_2019": len(only19),
    "only_2024": len(only24),
    "jaccard_overlap_pct": round(jaccard, 1),
    "largest_share_increase_pp": [
        {"community_area": int(a), "change_pp": round(float(v), 2)}
        for a, v in top_up["change_pp"].items()
    ],
    "largest_share_decrease_pp": [
        {"community_area": int(a), "change_pp": round(float(v), 2)}
        for a, v in top_down["change_pp"].items()
    ],
}
(RES / "rq3_shift.json").write_text(json.dumps(shift, indent=2), encoding="utf-8")
print(json.dumps(summary, indent=2))
print(json.dumps(shift, indent=2))
print("Hotspot analysis complete.")
