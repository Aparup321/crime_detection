"""Next-week crime-count forecasting per Chicago community area.

Target : weekly reported-incident count per community area.
Split  : train 2019-2022, test 2023-2024 (strictly chronological).
Model  : Random Forest regressor (one model, as locked in plan.md).
Baseline: per-area historical mean of the training period.
Metrics: MAE and RMSE only.

Outputs
-------
outputs/results/ml_results.json
outputs/results/ml_feature_importance.csv
outputs/results/ml_predictions.csv
outputs/figures/fig5_feature_importance.png
"""

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder

ROOT = Path(__file__).resolve().parent.parent
PARQUET = ROOT / "data" / "clean_incidents.parquet"
RES = ROOT / "outputs" / "results"
FIG = ROOT / "outputs" / "figures"
RES.mkdir(parents=True, exist_ok=True)
FIG.mkdir(parents=True, exist_ok=True)

RANDOM_SEED = 42
TRAIN_END = pd.Timestamp("2022-12-31")
TEST_START = pd.Timestamp("2023-01-01")

plt.rcParams.update({"figure.dpi": 150, "savefig.dpi": 200, "font.size": 9})

print("Building weekly area panel ...", flush=True)
df = pd.read_parquet(PARQUET, columns=["date", "community_area"])
df = df[(df["community_area"].notna()) & (df["community_area"] > 0)].copy()
df["area"] = df["community_area"].astype("int16")
df["week"] = (df["date"] - pd.to_timedelta(df["date"].dt.dayofweek, unit="D")).dt.normalize()

weekly = (df.groupby(["week", "area"]).size().rename("count")
          .reset_index())
weeks = pd.date_range(weekly["week"].min(), weekly["week"].max(), freq="7D")
weeks.name = "week"
areas = np.sort(weekly["area"].unique())
panel = (weekly.pivot(index="week", columns="area", values="count")
         .reindex(index=weeks, columns=areas, fill_value=0)
         .stack().rename("count").reset_index())
panel["count"] = panel["count"].fillna(0).astype("int32")
print(f"Panel: {len(panel):,} rows, {len(areas)} areas, {len(weeks)} weeks "
      f"({weeks.min().date()} to {weeks.max().date()})", flush=True)

panel = panel.sort_values(["area", "week"]).reset_index(drop=True)
g = panel.groupby("area")["count"]
for lag in (1, 2, 3, 4):
    panel[f"lag_{lag}"] = g.shift(lag)
panel["roll_4"] = panel.groupby("area")["count"].transform(
    lambda s: s.shift(1).rolling(4).mean())
panel["roll_8"] = panel.groupby("area")["count"].transform(
    lambda s: s.shift(1).rolling(8).mean())
panel["week_of_year"] = panel["week"].dt.isocalendar().week.astype("int16")
panel["month"] = panel["week"].dt.month.astype("int8")
panel["year_index"] = panel["week"].dt.year - 2019
panel["sin_woy"] = np.sin(2 * np.pi * panel["week_of_year"] / 52.18)
panel["cos_woy"] = np.cos(2 * np.pi * panel["week_of_year"] / 52.18)

FEATURES = ["area", "lag_1", "lag_2", "lag_3", "lag_4", "roll_4", "roll_8",
            "week_of_year", "month", "year_index", "sin_woy", "cos_woy"]
modelling = panel.dropna(subset=[c for c in FEATURES if c != "area"]).copy()
train = modelling[modelling["week"] <= TRAIN_END]
test = modelling[modelling["week"] >= TEST_START]
print(f"Train: {len(train):,} rows ({train['week'].min().date()} to "
      f"{train['week'].max().date()}) | Test: {len(test):,} rows "
      f"({test['week'].min().date()} to {test['week'].max().date()})", flush=True)

X_train, y_train = train[FEATURES], train["count"]
X_test, y_test = test[FEATURES], test["count"]

pre = ColumnTransformer(
    transformers=[("area", OneHotEncoder(handle_unknown="ignore", sparse_output=False), ["area"])],
    remainder="passthrough",
    verbose_feature_names_out=False,
)
rf = RandomForestRegressor(
    n_estimators=300,
    min_samples_leaf=3,
    max_features=0.3,
    n_jobs=-1,
    random_state=RANDOM_SEED,
)
pipe = Pipeline([("pre", pre), ("rf", rf)])

print("Fitting Random Forest ...", flush=True)
pipe.fit(X_train, y_train)
pred = pipe.predict(X_test)
pred = np.clip(pred, 0, None)

area_mean = train.groupby("area")["count"].mean()
baseline = test["area"].map(area_mean).to_numpy()

metrics = {
    "random_forest": {
        "mae": round(float(mean_absolute_error(y_test, pred)), 4),
        "rmse": round(float(np.sqrt(mean_squared_error(y_test, pred))), 4),
    },
    "historical_average_baseline": {
        "mae": round(float(mean_absolute_error(y_test, baseline)), 4),
        "rmse": round(float(np.sqrt(mean_squared_error(y_test, baseline))), 4),
    },
}
improvement_mae = (metrics["historical_average_baseline"]["mae"] - metrics["random_forest"]["mae"]) \
    / metrics["historical_average_baseline"]["mae"] * 100

# feature importance (aggregate the 77 area dummies into one feature)
feature_names = pipe.named_steps["pre"].get_feature_names_out()
importances = pipe.named_steps["rf"].feature_importances_
imp = pd.DataFrame({"feature": feature_names, "importance": importances})
imp.loc[imp["feature"].str.startswith("area_"), "feature"] = "area identity"
imp = imp.groupby("feature", as_index=False)["importance"].sum()
imp = imp.sort_values("importance", ascending=False).reset_index(drop=True)
imp["importance_pct"] = imp["importance"] * 100
imp.to_csv(RES / "ml_feature_importance.csv", index=False)

pred_df = test[["week", "area", "count"]].copy()
pred_df["prediction"] = np.round(pred, 3)
pred_df["baseline"] = np.round(baseline, 3)
pred_df.to_csv(RES / "ml_predictions.csv", index=False)

results = {
    "target": "weekly incident count per community area",
    "train_period": [str(train["week"].min().date()), str(train["week"].max().date())],
    "test_period": [str(test["week"].min().date()), str(test["week"].max().date())],
    "n_train": int(len(train)),
    "n_test": int(len(test)),
    "n_areas": int(len(areas)),
    "features": FEATURES,
    "model": "RandomForestRegressor(n_estimators=300, min_samples_leaf=3, "
             "max_features=0.3, random_state=42)",
    "metrics": metrics,
    "mae_improvement_over_baseline_pct": round(float(improvement_mae), 2),
    "top_features": imp.head(10).to_dict(orient="records"),
    "random_seed": RANDOM_SEED,
}
(RES / "ml_results.json").write_text(json.dumps(results, indent=2), encoding="utf-8")

print("Plotting feature importance ...", flush=True)
top = imp.head(10).iloc[::-1]
fig, ax = plt.subplots(figsize=(6.4, 4.2))
ax.barh(top["feature"], top["importance_pct"], color="#2c7fb8")
ax.set_xlabel("Share of model importance (%)")
ax.set_title("Random Forest feature importance (top 10)")
for i, v in enumerate(top["importance_pct"]):
    ax.text(v + 0.3, i, f"{v:.1f}%", va="center", fontsize=8)
ax.set_xlim(0, max(top["importance_pct"]) * 1.18)
fig.tight_layout()
fig.savefig(FIG / "fig5_feature_importance.png")
plt.close(fig)

print(json.dumps(results, indent=2))
print("ML forecasting complete.")
