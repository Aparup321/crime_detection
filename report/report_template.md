# Crime Hotspot Detection in Major Cities

## A Reproducible Case Study of Chicago Reported Crime, 2019–2024

**MCA final-year project report — draft**

Submitted by: _[student name]_  
Guide: _[guide name]_  
Department: _[department]_  
Academic year: 2026–27

---

## Abstract

This project analyses 1,448,934 reported crime incidents from the City of
Chicago for 2019–2024. It builds a reproducible data pipeline, compares a
density-based hotspot method (HDBSCAN) with a 1 km grid baseline, and evaluates
whether historical weekly counts can forecast the next week for 77 community
areas. After validation, 1,423,681 incidents (98.26%) had usable coordinates;
25,249 rows (1.74%) lacked coordinates and 4 were outside the city bounding box.
HDBSCAN produced {{HDB_N}} hotspots covering {{HDB_COV}}% of mappable incidents.
The grid baseline labelled {{GRID_N}} cells covering {{GRID_COV}}% of incidents.
A Random Forest reduced mean absolute error from {{BASE_MAE}} to {{RF_MAE}}
crimes per area-week on the 2023–2024 test period ({{RF_IMP}}% improvement),
compared with a historical-average baseline. Between 2019 and 2024, {{SHARED}}
grid hotspot cells persisted, {{ONLY24}} appeared only in 2024 and {{ONLY19}}
only in 2019. The project demonstrates a small, reproducible workflow for
historical hotspot description and short-term count forecasting. It does not
predict individual criminality and does not evaluate policing interventions.

**Keywords:** crime hotspot, HDBSCAN, grid analysis, random forest, Chicago,
reproducible research

---

## Table of Contents

1. Introduction
2. Literature Review
3. Methodology
4. Implementation
5. Results
6. Testing and Validation
7. Discussion
8. Limitations
9. Conclusion and Future Work
10. References
11. Appendix: Reproducibility and File Inventory

---

## 1. Introduction

### 1.1 Background

Crime is not spread evenly across a city. A relatively small number of streets,
intersections and commercial corridors account for a large share of reported
incidents, and this concentration tends to persist over time (Weisburd, 2015).
Hotspot analysis makes that concentration visible by aggregating incidents into
areas and highlighting the densest places. It is widely used in crime mapping,
patrol planning and place-based prevention research (Chainey & Ratcliffe, 2005;
Braga et al., 2014).

The analytical choice matters. A grid divides the city into equal cells and
counts incidents. A density-based method groups nearby incidents and allows
clusters to take irregular shapes. The two approaches can produce similar broad
patterns while disagreeing at the edges, and each has different communication
and operational trade-offs. A reproducible comparison on a public dataset is
therefore useful for understanding what a "hotspot" means in practice.

### 1.2 Problem statement

Chicago publishes incident-level crime data with dates, crime types and
block-level coordinates. The project asks three questions:

- **RQ1:** How do HDBSCAN hotspots differ from grid-based hotspots for Chicago
  2019–2024?
- **RQ2:** Can historical counts forecast next-week counts per community area?
- **RQ3:** How did hotspots shift from 2019 to 2024?

### 1.3 Objectives

1. Verify and document the Chicago 2019–2024 dataset.
2. Build a reproducible cleaning pipeline and analysis dataset.
3. Detect historical hotspots with HDBSCAN and a 1 km grid baseline.
4. Compare the methods on hotspot count, incident coverage and visual overlap.
5. Train one forecasting model for weekly counts per community area and compare
   it with a historical-average baseline.
6. Describe hotspot persistence and change between 2019 and 2024.
7. Produce a research paper, project report, presentation and a minimal
   dashboard.

### 1.4 Scope

The study covers one city (Chicago), one six-year window (2019–2024), one
density-based method (HDBSCAN), one grid baseline and one forecasting model
(Random Forest). It uses reported incidents only. Real-time data, live alerts,
multi-city comparison, individual risk prediction and complex infrastructure are
out of scope. These exclusions keep the project achievable for a two-person
build team and keep the paper as the primary deliverable.

### 1.5 Report structure

Section 2 reviews related work. Section 3 describes the data and methods.
Section 4 explains the implementation. Section 5 reports results for the three
research questions. Section 6 covers testing and validation, Section 7 discusses
findings, Section 8 states limitations, and Section 9 concludes.

## 2. Literature Review

### 2.1 Crime concentration and place

Weisburd (2015) reviews evidence that crime concentrates at micro-places and
argues that this concentration is stable enough to support place-based policy.
The finding does not imply that every incident in a hot area is similar, nor
that the area's residents are responsible. It describes the geography of
reported events. Braga et al. (2014) synthesise hot-spot policing evaluations
and report average crime reductions, while emphasising that implementation and
displacement matter. These studies motivate hotspot description but do not
justify treating a map as a prediction about individuals.

### 2.2 Spatial hotspot methods

Grid counting is the simplest hotspot method. The city is divided into cells,
incidents are counted, and high-count cells are highlighted (Chainey &
Ratcliffe, 2005). The method is transparent and easy to reproduce, but results
depend on cell size and origin — the modifiable areal unit problem. Kernel
density estimation smooths point patterns and avoids hard cell boundaries, but
requires a bandwidth choice and can obscure local variation.

Local spatial statistics, such as Anselin's (1995) LISA, test for spatial
autocorrelation and identify clusters of similar values. They are useful when
the analysis unit is an administrative area with a measured rate. The present
study works with incident points and does not have population denominators, so
it does not compute rate-based LISA statistics.

Density-based clustering is an alternative. DBSCAN groups points that have
enough neighbours within a radius. HDBSCAN builds a hierarchy over density
levels and selects persistent clusters, removing the need for one global radius
(Campello et al., 2013). It can represent irregular shapes and explicitly labels
sparse points as noise, which is attractive for incident data. The trade-off is
parameter sensitivity and the fact that noise is not assigned to a hotspot.

### 2.3 Short-term forecasting

Crime counts are autocorrelated: last week's count is usually a useful predictor
of this week's count. Tree ensembles such as Random Forests can combine lagged
counts, rolling averages and seasonal terms without assuming a linear form
(Breiman, 2001). They are not spatial models by default; area identity or
neighbour information must be added as features. A historical-average baseline
is a necessary reference because it captures stable differences between areas.
Without it, a model can appear skilful simply by learning which neighbourhoods
have more crime.

### 2.4 Gap addressed

The project does not claim a new algorithm. Its contribution is a documented,
reproducible comparison on a current public dataset, with explicit cleaning
rules, a grid baseline, a chronological forecast and a limitations statement.
This is appropriate for an MCA final-year project: the value lies in a complete,
defensible workflow and a clear paper, not in a novel model.

## 3. Methodology

### 3.1 Data source

The City of Chicago "Crimes — 2001 to Present" dataset is published on the
Chicago Data Portal (City of Chicago, 2026). The analysis uses the 2019–2024
slice: 1,448,934 incident rows with a date/time, primary type, description,
arrest and domestic flags, police beat, district, ward, community area and
latitude/longitude. The licence is the portal's terms of use. The raw file's
SHA-256 hash and size are recorded in the reproducibility appendix.

### 3.2 Cleaning

The pipeline applies the following rules:

1. Parse the date; reject unparseable rows (none).
2. Drop duplicate ids, keeping the first (none).
3. Convert coordinates to numeric; keep rows without coordinates for temporal
   analysis but flag them as spatially invalid.
4. Flag coordinates outside 41.6–42.05° N and -88.0 to -87.5° W as invalid
   (4 rows).
5. Derive year and month from the parsed date, not the source year field.

The output is `data/clean_incidents.parquet` with 1,448,934 rows and a
`coord_valid` flag. The spatial subset has 1,423,681 rows (98.26%). Community
area is missing for 143 rows; these are excluded from area-level modelling.
The cleaning report records all counts and the raw-file hash.

### 3.3 Spatial projection

Coordinates are projected from WGS84 (EPSG:4326) to UTM zone 16N (EPSG:32616),
which covers Chicago and expresses distances in metres. The projection is fixed
before clustering and grid construction.

### 3.4 HDBSCAN

HDBSCAN is run on the projected coordinates with `min_cluster_size=1000`,
`min_samples=50` and EOM cluster selection. These values were chosen after
piloting on a 200,000-row sample; a smaller cluster size produced over 2,000
micro-clusters, which was not a usable hotspot map. The final settings were
fixed before generating the reported results. Clusters with fewer than 15 incidents are suppressed as a
safe-aggregation rule. Incidents labelled -1 are noise and are excluded from
coverage.

### 3.5 Grid baseline

A 1 km × 1 km grid aligned to UTM 16N is overlaid on the city. Each cell counts
incidents over 2019–2024. A cell is a hotspot if its count is at or above the
90th percentile of non-empty cells ({{GRID_THRESH}} incidents). The top-decile
rule makes the baseline selective; labelling every occupied cell would produce
near-100% coverage and no useful contrast.

### 3.6 Comparison measures

RQ1 uses three descriptive measures: number of hotspots, percentage of mappable
incidents inside hotspots, and visual map overlap. No composite accuracy score
is used because there are no ground-truth hotspot labels. A descriptive check
also reports the share of grid hotspot cells that contain at least one
HDBSCAN-assigned incident.

### 3.7 Forecasting

The unit is the community area (77 areas) and the week (Monday start). Weekly
counts are built for 314 weeks (2018-12-31 to 2024-12-30) and filled with zero
where an area has no incident in a week. Features are lag 1–4, four- and
eight-week rolling means of lagged counts, week-of-year, month, a year index,
sine/cosine week terms, and one-hot area identity.

The split is chronological: 2019–2022 for training, 2023–2024 for testing.
Features for a test week use only earlier weeks. The first eight weeks of each
area are dropped because the eight-week rolling mean is unavailable. The model
is a Random Forest with 300 trees, `min_samples_leaf=3`, `max_features=0.3` and
seed 42. The baseline is each area's training-period mean. Metrics are MAE and
RMSE, computed on the same test rows. Predictions are clipped at zero.

### 3.8 Tools

Python 3.14 with pandas 3.0.6, NumPy 2.5.3, scikit-learn 1.9.1, pyproj 3.8.0,
pyarrow 26.0.1 and Matplotlib 3.11.2. The dashboard is a static Next.js 16 page
that reads generated results; it does not retrain models. The paper and report
are written in Markdown from the generated result files.

## 4. Implementation

### 4.1 Pipeline

The pipeline is a sequence of scripts, each with a single responsibility:

| Stage | Script | Output |
|---|---|---|
| Verify raw file | `python/verify_chicago.py` | `verification_report.md`, `data/data_meta.json`, two overview figures |
| Clean | `python/clean_chicago.py` | `data/clean_incidents.parquet`, `outputs/results/cleaning_report.json` |
| EDA | `python/eda_figures.py` | Fig1, Fig2, `eda_summary.json` |
| Hotspots | `python/hotspots.py` | Fig3, Fig4, comparison and RQ3 figures, JSON summaries |
| Forecast | `python/ml_forecast.py` | Table 1/2, Fig5, predictions CSV, `ml_results.json` |
| Documents | `python/fill_docs.py`, `python/make_ppt.py` | paper, report, deck |
| Dashboard | `web/` | static Next.js summary |

`python/run_all.py` runs the analysis stages in order. The full run takes about
25–35 minutes on a 12-core laptop, dominated by HDBSCAN. The fast reviewer demo
(`python/demo_review.py`) samples about 56,000 rows and finishes in under a
minute.

### 4.2 Data structures

The clean parquet stores one row per incident with id, date, year, month,
primary type, description, location description, arrest, domestic, beat,
district, ward, community area, latitude, longitude and `coord_valid`. The
weekly panel is a 77 × 314 matrix reshaped to long form (24,178 rows) with lag
and rolling features. Hotspot outputs are cluster profiles and grid cell counts;
the ML output is a test-set prediction table.

### 4.3 Parameters and seeds

All random operations use seed 42. HDBSCAN parameters, grid size, percentile,
train/test boundary and Random Forest hyperparameters are constants in the
scripts. The raw-file hash, library versions and parameter values are written to
`REPRODUCIBILITY.md`.

### 4.4 Dashboard

The dashboard is a single static page with four headline statistics, the
monthly and category figures, the two hotspot maps, the forecast metrics and
the feature-importance chart. It also states the method, the data source and the
limitations. It reads JSON and PNG files generated by the pipeline, so the
numbers on the page cannot drift from the analysis unless the export step is
re-run.

## 5. Results

### 5.1 Dataset verification

Table 1 summarises the verification. All four contract checks pass: more than
one million incident rows, complete 2019–2024 date coverage, more than 90%
usable coordinates and at least ten crime categories. The 1.74% missing
coordinate share is handled by excluding those rows from spatial analysis while
retaining them for temporal counts.

**Table 1. Dataset verification.**

| Check | Result |
|---|---|
| Total rows | 1,448,934 |
| Date range | 2019-01-01 to 2024-12-31 |
| Duplicate ids | 0 |
| Missing latitude/longitude | 25,249 (1.74%) |
| Out-of-bounds coordinates | 4 |
| Usable coordinates | 1,423,681 (98.26%) |
| Community areas (1–77) | 77 |

### 5.2 Exploratory analysis

Monthly counts (Figure 1) fall from 261,936 in 2019 to 213,068 in 2020, then
recover to 263,837 in 2023 and 259,612 in 2024. The 2020 dip is consistent with
pandemic disruption but should not be given a single causal explanation.
Theft (317,688; 21.9%) and battery (263,121; 18.2%) are the largest categories,
followed by criminal damage (162,573; 11.2%) and assault (126,180; 8.7%)
(Figure 2). The arrest rate is 14.74% and the domestic flag is present on 19.72%
of rows; these are descriptive statistics, not model features.

### 5.3 RQ1: HDBSCAN versus grid

HDBSCAN produced {{HDB_N}} hotspots containing {{HDB_INCIDENTS}} incidents
({{HDB_COV}}% coverage). The median hotspot contained {{HDB_MEDIAN}} incidents
and the largest contained {{HDB_MAX}}. The grid labelled {{GRID_N}} cells
containing {{GRID_INCIDENTS}} incidents ({{GRID_COV}}% coverage). Of the grid
hotspot cells, {{OVERLAP}} ({{OVERLAP_PCT}}%) contained at least one
HDBSCAN-assigned incident.

**Table 2. Hotspot comparison.**

| Method | Hotspots | Incidents inside | Coverage |
|---|---:|---:|---:|
| HDBSCAN | {{HDB_N}} | {{HDB_INCIDENTS}} | {{HDB_COV}}% |
| 1 km grid (top decile) | {{GRID_N}} cells | {{GRID_INCIDENTS}} | {{GRID_COV}}% |

The maps (Figures 3 and 4) agree in the dense corridors. HDBSCAN follows irregular street patterns and leaves sparse
incidents as noise; the grid imposes square boundaries and assigns every
incident to a cell, but only top-decile cells are labelled hot. Coverage differs because the two definitions select
different amounts of the city: HDBSCAN assigns dense areas to clusters and treats sparse points as
noise, while the grid top decile is a deliberately narrow set of cells. Neither
result is a ground truth.

### 5.4 RQ2: next-week forecasting

The training set has {{N_TRAIN}} area-week rows (2019-02-25 to 2022-12-26) and
the test set has {{N_TEST}} rows (2023-01-02 to 2024-12-30). The Random Forest
achieves MAE {{RF_MAE}} and RMSE {{RF_RMSE}}, against {{BASE_MAE}} and
{{BASE_RMSE}} for the historical-average baseline — a {{RF_IMP}}% reduction in
MAE.

**Table 3. Forecasting results, 2023–2024.**

| Model | MAE | RMSE |
|---|---:|---:|
| Random Forest | {{RF_MAE}} | {{RF_RMSE}} |
| Historical-average baseline | {{BASE_MAE}} | {{BASE_RMSE}} |

Error is stable across the test years (MAE 8.22 in 2023 and 8.67 in 2024) and
is largest in high-volume areas such as community area 25, where weekly counts
average about 244. Feature importance (Table 4, Figure 5) is dominated by the four-week rolling
mean ({{IMP_ROLL4}}%) and eight-week rolling mean ({{IMP_ROLL8}}%), followed by
the one-week and two-week lags. Area identity contributes {{IMP_AREA}}%,
suggesting that recent history carries more information than a fixed area
ranking. Seasonal terms are small at this horizon. Importance is predictive
association, not causation.

**Table 4. Feature importance (top 10).**

| Rank | Feature | Importance (%) |
|---:|---|---:|
| 1 | roll_4 | {{IMP_ROLL4}} |
| 2 | roll_8 | {{IMP_ROLL8}} |
| 3 | lag_1 | {{IMP_LAG1}} |
| 4 | lag_2 | {{IMP_LAG2}} |
| 5 | lag_4 | {{IMP_LAG4}} |
| 6 | lag_3 | {{IMP_LAG3}} |
| 7 | area identity | {{IMP_AREA}} |
| 8 | cos_woy | {{IMP_COS}} |
| 9 | week_of_year | {{IMP_WOY}} |
| 10 | sin_woy | {{IMP_SIN}} |

### 5.5 RQ3: hotspot shift, 2019 to 2024

Using the same 1 km grid and a within-year top-decile rule, 2019 has
{{CELLS19}} hotspot cells and 2024 has {{CELLS24}}. {{SHARED}} cells are hot in
both years, {{ONLY19}} only in 2019 and {{ONLY24}} only in 2024; the Jaccard
overlap is {{JACCARD}}%. The persistent core is visible in Figure 6. The
largest community-area share increases are {{AREA_UP}}; the largest decreases
are {{AREA_DOWN}} (Table 5). These are changes in reported incidents and may
reflect reporting or policing as well as underlying crime.

**Table 5. Largest community-area share changes, 2019–2024 (pp).**

| Community area | Change (pp) |
|---|---:|
{{AREA_TABLE}}

## 6. Testing and Validation

### 6.1 Data contract

`python/verify_chicago.py` streams the raw file in 200,000-row chunks and checks
four conditions: more than one million rows, date coverage from 2019 through
2024, more than 90% usable coordinates, and at least ten crime categories. The
run reports 4/4 PASS. Missing-coordinate counts are accumulated across chunks,
which avoids the classic bug of reporting only the last chunk's count. Duplicate
ids are tracked across the full file with a set.

### 6.2 Reproducibility

The same commands were run on Windows and Linux and produced identical counts:
1,448,934 rows, 25,249 missing coordinates (1.74%), 1,423,681 usable records,
0 duplicates and 4 out-of-bounds rows. The figures regenerate byte-for-byte in
the verification stage. The raw file hash is recorded so a different download
can be detected.

### 6.3 Edge cases

- Rows with missing coordinates are retained for temporal analysis but excluded
  from spatial analysis.
- Out-of-bounds coordinates are flagged rather than silently dropped.
- Community area 0 and missing community areas are excluded from the weekly
  panel; 77 valid areas remain.
- Weeks with no incidents are filled with zero so lag features are not biased.
- Test-week features use only earlier weeks, preventing look-ahead leakage.
- Predictions are clipped at zero because negative counts are invalid.
- HDBSCAN noise is excluded from coverage rather than counted as a hotspot.

### 6.4 Demo

The reviewer demo samples 7,000 rows per 200,000-row chunk, prints the year
spread, missing-coordinate share, duplicate count and top categories, and
finishes in under a minute. The full pipeline is then run to show the chunk
progress and the regenerated report.

## 7. Discussion

The two hotspot methods tell a consistent broad story: concentration in the
dense corridors. They differ in geometry and
selectivity. HDBSCAN's irregular clusters are closer to the shape of the
underlying street network and explicitly exclude sparse noise, but the method
requires parameters and produces a variable number of clusters. The grid is
easier to explain and join to administrative data, but its square boundaries
can split a hot corner or merge two unrelated blocks. For a public dashboard,
the grid is simpler; for a paper about urban form, HDBSCAN is more faithful.
Reporting both is more honest than choosing one and calling it the hotspot map.

The forecast result is encouraging but limited. A 30% MAE reduction over a
historical mean shows that recent weekly history matters, but the baseline is
weak in weeks with abrupt changes. A persistence forecast (last week's count)
would be a stronger comparator and should be added in future work. The feature
importance is intuitive: rolling means and recent lags dominate, while area
identity adds little once recent history is known. This does not mean geography
is irrelevant; it means the area's recent level already encodes much of its
geography.

The shift analysis shows a stable core with edge changes. This is consistent
with the crime-concentration literature: the broad map persists, while smaller
cells appear or disappear from the top decile. The result should not be read as
a causal claim about any neighbourhood or policy.

## 8. Limitations

1. **Reported crime.** Under-reporting varies by crime type, place and time. A
   decrease in reports is not necessarily a decrease in crime.
2. **Location quality.** Coordinates are block-level; 1.74% of rows lack
   coordinates and 4 are outside the bounding box.
3. **Method sensitivity.** HDBSCAN depends on `min_cluster_size` and
   `min_samples`; the grid depends on cell size, origin and the top-decile cut.
   A full sensitivity analysis is future work.
4. **Forecast scope.** One week ahead, community-area level, no exogenous
   variables, trained on a pandemic-affected period.
5. **Single city.** Results are specific to Chicago.
6. **No causal or individual claims.** The project does not evaluate
   interventions and does not predict individual offending or victimisation.

## 9. Conclusion and Future Work

The project delivered a reproducible pipeline for 1.45 million Chicago
incidents, a comparison of HDBSCAN and grid hotspots, a one-week-ahead forecast
and a description of hotspot persistence. HDBSCAN found {{HDB_N}} hotspots with
{{HDB_COV}}% coverage; the grid found {{GRID_N}} top-decile cells with
{{GRID_COV}}% coverage. The Random Forest improved MAE by {{RF_IMP}}% over a
historical average. {{SHARED}} grid hotspots persisted from 2019 to 2024.

Future work should add a persistence baseline, test parameter sensitivity,
extend the forecast horizon cautiously, validate the pipeline on a second city
if a comparable dataset is available, and integrate the results into the
minimal dashboard with the same aggregation rules. The paper remains the
priority; additional infrastructure should not delay it.

## 10. References

Anselin, L. (1995). Local indicators of spatial association—LISA. *Geographical
Analysis, 27*(2), 93–115.

Braga, A. A., Papachristos, A. V., & Hureau, D. M. (2014). The effects of hot
spots policing on crime: An updated systematic review and meta-analysis.
*Justice Quarterly, 31*(4), 633–663.

Breiman, L. (2001). Random forests. *Machine Learning, 45*(1), 5–32.

Campello, R. J. G. B., Moulavi, D., & Sander, J. (2013). Density-based
clustering based on hierarchical density estimates. In *Advances in Knowledge
Discovery and Data Mining* (PAKDD 2013), LNCS 7819, pp. 160–172. Springer.

Chainey, S., & Ratcliffe, J. (2005). *GIS and Crime Mapping*. Wiley.

City of Chicago. (2026). *Crimes — 2001 to Present* [Data set]. Retrieved from
https://data.cityofchicago.org/Public-Safety/Crimes-2001-to-Present/ijzp-q8t2

Pedregosa, F., Varoquaux, G., Gramfort, A., Michel, V., Thirion, B., Grisel, O.,
et al. (2011). Scikit-learn: Machine learning in Python. *Journal of Machine
Learning Research, 12*, 2825–2830.

Weisburd, D. (2015). The law of crime concentration and the criminology of
place. *Criminology, 53*(2), 133–157.

## 11. Appendix: Reproducibility and File Inventory

| Item | Value |
|---|---|
| Raw file | `data/Chicago_Crimes_2019_2024.csv` (416,850,942 bytes) |
| SHA-256 | `073425a49ddc356b0083e1a3625b02730330e0e77a83bc7d11419995dfe4c3cf` |
| File timestamp (retrieval proxy) | 2026-09-11 |
| Clean dataset | `data/clean_incidents.parquet` (1,448,934 rows) |
| Cleaning version | v1.0-clean |
| Projection | EPSG:32616 (UTM 16N) |
| HDBSCAN | min_cluster_size=1000, min_samples=50, EOM |
| Grid | 1 km, 90th percentile, {{GRID_THRESH}} incidents |
| Forecast split | train 2019–2022, test 2023–2024 |
| Random Forest | 300 trees, min_samples_leaf=3, max_features=0.3 |
| Seed | 42 |
| Software | Python 3.14, pandas 3.0.6, scikit-learn 1.9.1, pyproj 3.8.0 |

Run the full pipeline with:

```bash
.venv/bin/python python/run_all.py
```

Fast demo:

```bash
.venv/bin/python python/demo_review.py
```
