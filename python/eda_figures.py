"""EDA figures for the paper: Fig1 monthly curve, Fig2 category bar."""

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
PARQUET = ROOT / "data" / "clean_incidents.parquet"
RES = ROOT / "outputs" / "results"
FIG = ROOT / "outputs" / "figures"
RES.mkdir(parents=True, exist_ok=True)
FIG.mkdir(parents=True, exist_ok=True)

plt.rcParams.update({"figure.dpi": 150, "savefig.dpi": 220, "font.size": 9})

df = pd.read_parquet(PARQUET, columns=["date", "primary_type", "arrest", "domestic", "coord_valid"])
monthly = df["date"].dt.to_period("M").value_counts().sort_index()
monthly.index = monthly.index.astype(str)

fig, ax = plt.subplots(figsize=(8.2, 3.6))
ax.plot(range(len(monthly)), monthly.values, color="#1f5fa8", linewidth=1.4)
ax.fill_between(range(len(monthly)), monthly.values, color="#1f5fa8", alpha=0.10)
ax.set_xticks(range(0, len(monthly), 6))
ax.set_xticklabels(monthly.index[::6], rotation=45, ha="right")
ax.set_ylabel("Reported incidents per month")
ax.set_title("Monthly reported crimes in Chicago, 2019-2024")
ax.grid(axis="y", alpha=0.25)
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
fig.savefig(FIG / "fig1_monthly.png")
plt.close(fig)

top = df["primary_type"].value_counts().head(10)
fig, ax = plt.subplots(figsize=(7.0, 3.8))
bars = ax.barh(top.index[::-1], top.values[::-1], color="#2c7fb8")
ax.set_xlabel("Reported incidents, 2019-2024")
ax.set_title("Ten most frequent crime categories")
for b, v in zip(bars, top.values[::-1]):
    ax.text(v + top.max() * 0.01, b.get_y() + b.get_height() / 2,
            f"{v:,}", va="center", fontsize=8)
ax.set_xlim(0, top.max() * 1.14)
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
fig.savefig(FIG / "fig2_categories.png")
plt.close(fig)

stats = {
    "incidents": int(len(df)),
    "date_min": str(df["date"].min()),
    "date_max": str(df["date"].max()),
    "arrest_rate_pct": round(float(df["arrest"].mean() * 100), 2),
    "domestic_rate_pct": round(float(df["domestic"].mean() * 100), 2),
    "spatial_share_pct": round(float(df["coord_valid"].mean() * 100), 2),
    "top_categories": [
        {"category": str(k), "incidents": int(v),
         "share_pct": round(float(v / len(df) * 100), 2)}
        for k, v in top.items()
    ],
}
(RES / "eda_summary.json").write_text(json.dumps(stats, indent=2), encoding="utf-8")
top.rename("incidents").to_csv(RES / "top_categories.csv")
print(json.dumps(stats, indent=2))
print("EDA figures written.")
