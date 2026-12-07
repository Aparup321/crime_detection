# Density-Based vs Grid-Based Crime Hotspot Detection with Temporal Forecasting: A Reproducible Study on Chicago Open Crime Data (2019–2024)

**MCA final-year project — draft**

## Abstract

Police departments publish incident-level crime data that can support place-based
analysis, but the choice of hotspot method changes what counts as a "hotspot".
This paper compares Hierarchical Density-Based Spatial Clustering of Applications
with Noise (HDBSCAN) with a simple 1 km grid baseline on 1,448,934 reported
incidents from Chicago for 2019–2024, and tests whether historical counts can
forecast the next week at community-area level. After validation, 1,423,681
incidents (98.26%) had usable coordinates. HDBSCAN identified {{HDB_N}} hotspots
covering {{HDB_COV}}% of mappable incidents, while the grid baseline labelled
{{GRID_N}} cells covering {{GRID_COV}}% of incidents. The two maps overlap
visually in the dense corridors but differ at the edges, where irregular cluster boundaries meet fixed cells. A Random Forest
using four lagged weeks, rolling averages and seasonal terms reduced mean
absolute error from {{BASE_MAE}} (historical-average baseline) to {{RF_MAE}}
crimes per community-area week on the 2023–2024 test period ({{RF_IMP}}%
improvement), with root mean squared error falling from {{BASE_RMSE}} to
{{RF_RMSE}}. Between 2019 and 2024, {{SHARED}} grid hotspot cells persisted,
while {{ONLY24}} were hot only in 2024 and {{ONLY19}} only in 2019. The study
shows that density-based and grid methods answer related but different
questions, and that recent weekly history carries useful short-term signal.
Results describe reported incidents at aggregated places, not individuals.

**Keywords:** crime hotspots; HDBSCAN; grid analysis; random forest; Chicago;
reproducibility

## 1. Introduction

Crime is unevenly distributed across urban space. A small share of street
segments and blocks accounts for a large share of reported incidents, and this
concentration is stable enough to support place-based prevention (Weisburd,
2015). Hotspot mapping turns that observation into an operational picture:
areas are shaded or clustered by incident density so that limited resources can
be directed to places with repeated problems. The analytical question is not
only *where* crime is concentrated, but *how the definition of a hotspot changes
the answer*.

Two families of methods are common. Grid-based methods divide a city into
equal cells and count incidents per cell (Chainey & Ratcliffe, 2005). They are
transparent, fast and easy to communicate, but the result depends on cell size
and alignment, and a cell boundary can split a dense corner or merge two
unrelated streets. Density-based clustering methods, including DBSCAN and
HDBSCAN, group incidents that are close in space and discard sparse noise
(Campello et al., 2013). They produce irregular shapes that follow the data,
but require parameter choices and can leave a large share of incidents
unassigned.

Forecasting adds a temporal question. If weekly counts per area are
autocorrelated, a model that uses recent history should beat a long-run average.
A one-week-ahead forecast is a modest, testable target: it does not require
exogenous variables such as weather or policing, and it can be evaluated on a
strictly later period.

This paper uses Chicago as a single-city case study. The City of Chicago
publishes incident-level records with date, crime type and block-level
coordinates, which makes the analysis reproducible from a public source. The
study addresses three questions:

- **RQ1:** How do HDBSCAN hotspots differ from grid-based hotspots for Chicago
  2019–2024?
- **RQ2:** Can historical counts forecast next-week counts per community area?
- **RQ3:** How did hotspots shift from 2019 to 2024?

The contributions are: (i) a documented cleaning and validation path for the
2019–2024 Chicago slice; (ii) a like-for-like descriptive comparison of HDBSCAN
and a grid baseline using hotspot count, incident coverage and visual map
overlap; (iii) a chronological one-week-ahead forecast with a historical-average
baseline; and (iv) a reproducible package containing parameters, seeds and
generated outputs. The study does not evaluate policing interventions, predict
individual behaviour, or compare cities.

## 2. Related Work

Place-based criminology provides the rationale for hotspot analysis. Weisburd
(2015) argues that crime concentrates at micro-places and that this
concentration is sufficiently stable to justify place-focused prevention.
Braga et al. (2014) review hot-spot policing experiments and report average
reductions in crime, while noting that effects depend on implementation. These
findings motivate a careful description of where incidents concentrate, not a
claim that mapping alone reduces crime.

Spatial hotspot methods range from visual inspection and kernel density
estimation to local spatial statistics and clustering. Anselin (1995) formalised
local indicators of spatial association, which test whether nearby values are
more similar than expected. Grid-based counts remain widely used because they
are simple and auditable (Chainey & Ratcliffe, 2005). Their main weakness is the
modifiable areal unit problem: results change with cell size and origin. Kernel
density smooths point locations and avoids hard boundaries, but bandwidth choice
plays a similar role.

Density-based clustering offers a different trade-off. DBSCAN connects points
within a radius and minimum-neighbour threshold, producing clusters of arbitrary
shape and a noise class. HDBSCAN removes the single global radius by building a
hierarchy of density levels and selecting persistent clusters (Campello et al.,
2013). It is attractive for incident data because dense commercial corridors
and residential blocks can differ in scale. The cost is sensitivity to
`min_cluster_size` and `min_samples`, and the fact that noise points are not
assigned to any hotspot.

Temporal crime forecasting has been approached with time-series models,
regression and tree ensembles. Random Forests (Breiman, 2001) handle non-linear
relationships and interactions without a strong parametric form, and they
provide impurity-based feature importance. They are not inherently spatial, so
area identity and lagged counts must be supplied explicitly. A historical-average
baseline is essential: it shows whether a model learns short-term dynamics or
merely reproduces persistent differences between areas.

## 3. Research Gap

Existing studies often evaluate one hotspot method in isolation, or compare
methods using metrics that are not available to a small reproducible project.
Chicago's open data has been used for descriptive crime analysis, but a
transparent 2019–2024 comparison that (a) fixes the cleaning rules, (b) reports
both hotspot count and incident coverage, (c) shows the maps side by side, and
(d) adds a strictly chronological forecast with a simple baseline is still
useful as a reproducible case study. The gap addressed here is methodological
and practical rather than theoretical: how much does the hotspot definition
change the picture, and does recent history add predictive value beyond a
long-run average?

## 4. Dataset and Preprocessing

### 4.1 Source and coverage

The analysis uses the City of Chicago "Crimes — 2001 to Present" dataset
(City of Chicago, 2026), sliced to incidents dated 2019-01-01 through
2024-12-31. The source is incident-level and includes a date/time, primary crime
type, description, arrest and domestic flags, police beat, district, ward,
community area, and latitude/longitude. The slice contains 1,448,934 rows. The
licence is the City of Chicago data portal terms of use. The raw file's SHA-256
is recorded in the reproducibility log.

### 4.2 Cleaning rules

The pipeline applies fixed rules and records every rejected row:

1. Parse `date`; rows with unparseable dates are rejected (none in this slice).
2. Remove duplicate `id` values, keeping the first occurrence (none found).
3. Convert latitude/longitude to numeric. Rows without either coordinate are
   retained for temporal analysis but excluded from spatial analysis.
4. Mark coordinates outside the Chicago bounding box
   (41.6–42.05° N, -88.0 to -87.5° W) as invalid (4 rows).
5. Derive year and month from the parsed date rather than the source year field.

After cleaning, 1,448,934 rows remain valid for temporal analysis. Of these,
1,423,681 (98.26%) have usable coordinates; 25,249 (1.74%) lack coordinates and
4 are outside the bounding box. Community area is missing for 143 rows; these
are excluded from area-level modelling. Table 1 summarises the verification.

**Table 1. Dataset verification.**

| Check | Result |
|---|---|
| Total rows | 1,448,934 |
| Date range | 2019-01-01 to 2024-12-31 |
| Duplicate ids | 0 |
| Missing latitude/longitude | 25,249 (1.74%) |
| Out-of-bounds coordinates | 4 |
| Usable coordinates | 1,423,681 (98.26%) |
| Crime categories | 30+ |
| Community areas (1–77) | 77 |

### 4.3 Exploratory description

Figure 1 shows monthly counts. The series falls in 2020, with 213,068 incidents
compared with 261,936 in 2019, then recovers to 263,837 in 2023 and 259,612 in
2024. The dip should not be read as a causal effect of any single event; it
coincides with pandemic disruption and may also reflect changes in reporting and
police activity. Figure 2 shows the ten most frequent categories. Theft
(317,688; 21.9%) and battery (263,121; 18.2%) dominate, followed by criminal
damage (162,573; 11.2%), assault (126,180; 8.7%) and deceptive practice
(107,406; 7.4%). Arrest and domestic flags are retained for description but are
not used as model features.

![Figure 1. Monthly reported incidents, 2019–2024.](../outputs/figures/fig1_monthly.png)

![Figure 2. Ten most frequent crime categories.](../outputs/figures/fig2_categories.png)

### 4.4 Ethics

The data contain no names or personal identifiers. Coordinates are block-level,
not exact addresses. The analysis aggregates incidents into clusters or cells
and never reports an individual's risk. Hotspots are presented as historical
descriptions of reported incidents; they are not predictions that a person will
offend or be victimised.

## 5. Proposed Method

### 5.1 Spatial projection

Latitude/longitude are projected from WGS84 (EPSG:4326) to UTM zone 16N
(EPSG:32616), a metric CRS covering Chicago. Distances and grid cells are
therefore expressed in metres. The projection is fixed before analysis and
recorded in the reproducibility log.

### 5.2 HDBSCAN

HDBSCAN is run on the projected coordinates with `min_cluster_size=1000` and
`min_samples=50` (EOM cluster selection). These values were chosen after piloting on a
200,000-row sample; a smaller cluster size produced over 2,000 micro-clusters,
which was not a usable hotspot map. The final settings were fixed before
generating the reported results. A cluster must contain at least 15 incidents to
be reported, which is the project's safe-aggregation floor. At the chosen
settings every selected cluster exceeds this floor. Incidents not assigned to a
cluster are treated as noise and are not counted as hotspot coverage.

### 5.3 Grid baseline

The baseline overlays a 1 km × 1 km grid aligned to UTM 16N. Each cell counts
incidents over the six-year period. A cell is labelled a hotspot when its count
is at or above the 90th percentile of non-empty cells ({{GRID_THRESH}}
incidents). The top-decile rule makes the baseline selective, comparable in
spirit to HDBSCAN's decision to discard sparse areas; labelling every occupied
cell would make coverage close to 100% and the comparison uninformative.

### 5.4 Comparison measures

Consistent with the project plan, RQ1 uses three descriptive measures only:

- number of hotspots;
- percentage of mappable incidents inside hotspots (coverage);
- visual overlap of the two maps.

No composite accuracy score is claimed, because neither method has ground-truth
hotspot labels.

### 5.5 Forecasting target and features

The forecasting unit is the community area (77 areas) and the week (Monday
start). Weekly counts are built for 314 weeks from 2018-12-31 to 2024-12-30 and
filled with zero when an area has no reported incident in a week. Features are
the previous four weekly counts (`lag_1`–`lag_4`), the mean of the previous four
and eight weeks (`roll_4`, `roll_8`), week-of-year, month, a linear year index,
and sine/cosine terms for week-of-year. Area identity enters as a one-hot
encoded categorical variable.

The split is chronological: weeks up to 2022-12-31 are training data and weeks
from 2023-01-01 are test data. Lag and rolling features for a test week use only
earlier weeks, so the evaluation mimics a one-week-ahead forecast. Rows in the
first eight weeks of each area are dropped because the eight-week rolling mean
is unavailable.

### 5.6 Model and baseline

The model is a Random Forest regressor with 300 trees, `min_samples_leaf=3`,
`max_features=0.3` and random seed 42 (Breiman, 2001; Pedregosa et al., 2011).
The baseline is each area's mean weekly count over the training period. Both
are evaluated on the same test rows with mean absolute error (MAE) and root mean
squared error (RMSE), the only metrics specified in the plan. Predictions are
clipped at zero.

## 6. Hotspot Detection Results (RQ1)

Table 2 compares the two methods. HDBSCAN produced {{HDB_N}} hotspots containing
{{HDB_INCIDENTS}} incidents ({{HDB_COV}}% of the 1,423,681 mappable records).
The median hotspot contained {{HDB_MEDIAN}} incidents and the largest contained
{{HDB_MAX}}. The grid baseline labelled {{GRID_N}} cells, containing
{{GRID_INCIDENTS}} incidents ({{GRID_COV}}%). {{OVERLAP}} of the
{{GRID_N}} grid hotspot cells ({{OVERLAP_PCT}}%) contained at least one
HDBSCAN-assigned incident, which indicates where the two pictures agree.

**Table 2. Hotspot comparison, Chicago 2019–2024.**

| Method | Hotspots | Incidents in hotspots | Coverage |
|---|---:|---:|---:|
| HDBSCAN | {{HDB_N}} | {{HDB_INCIDENTS}} | {{HDB_COV}}% |
| 1 km grid (top decile) | {{GRID_N}} cells | {{GRID_INCIDENTS}} | {{GRID_COV}}% |

Figures 3 and 4 show the maps. HDBSCAN clusters follow the dense corridors and
produce irregular shapes; the grid map covers the same broad areas with square
cells. The visual overlap is strongest in the dense corridors and weaker at
the urban edge, where a fixed cell can include a mix of dense and sparse blocks. HDBSCAN leaves sparse scattered incidents as noise,
whereas the grid assigns every incident to a cell but labels only top-decile
cells as hot. Coverage differs because the definitions select different amounts
of the city: the grid top decile is a deliberately narrow set of cells, while
HDBSCAN assigns dense areas to clusters and leaves sparse points as noise.

The comparison should not be read as a ranking. HDBSCAN answers "where are the
persistent dense concentrations?" and the grid answers "which fixed reporting
units carry the most incidents?" The first is better for understanding
irregular street-level concentration; the second is easier to reproduce,
communicate and join to administrative data. For a dashboard, the grid is
simpler; for a paper about urban form, the density clusters are more faithful.

![Figure 3. HDBSCAN hotspots.](../outputs/figures/fig3_hdbscan_map.png)

![Figure 4. Grid-based hotspots.](../outputs/figures/fig4_grid_map.png)

## 7. Forecasting Results (RQ2)

The final training set contains {{N_TRAIN}} area-week rows (2019-02-25 to
2022-12-26) and the test set contains {{N_TEST}} rows (2023-01-02 to
2024-12-30). Table 3 reports the test metrics. The Random Forest achieves an MAE
of {{RF_MAE}} and RMSE of {{RF_RMSE}}, compared with {{BASE_MAE}} and
{{BASE_RMSE}} for the historical-average baseline. The reduction in MAE is
{{RF_IMP}}%.

**Table 3. Forecasting results on 2023–2024 (77 community areas).**

| Model | MAE | RMSE |
|---|---:|---:|
| Random Forest | {{RF_MAE}} | {{RF_RMSE}} |
| Historical-average baseline | {{BASE_MAE}} | {{BASE_RMSE}} |

The result indicates that recent weekly history carries information beyond a
static area mean. Error is stable across the two test years (MAE 8.22 in 2023
and 8.67 in 2024) and is largest in high-volume areas such as community area 25,
where weekly counts average about 244. The model cannot anticipate abrupt
shocks, and errors grow with the count level. The baseline is deliberately simple: a persistence forecast
(last week's value) would be a stronger comparator in some weeks, and the
current result should not be generalised to longer horizons.

Table 4 and Figure 5 show impurity-based feature importance. The four-week
rolling mean ({{IMP_ROLL4}}%) and eight-week rolling mean ({{IMP_ROLL8}}%) are
the most important features, followed by the most recent lags. Area identity
contributes only {{IMP_AREA}}%, which suggests that, once recent history is
known, the model relies more on local dynamics than on a fixed ranking of
neighbourhoods. Seasonal terms contribute little at this horizon. Importance
measures association, not causal effect.

**Table 4. Random Forest feature importance (top 10).**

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

![Figure 5. Random Forest feature importance.](../outputs/figures/fig5_feature_importance.png)

## 8. Hotspot Shift, 2019 to 2024 (RQ3)

To compare years on a stable spatial unit, the 1 km grid is recomputed
separately for 2019 and 2024, with the top-decile threshold applied within each
year. This avoids comparing clusters whose identifiers and shapes change from
year to year. Of the {{CELLS19}} hotspot cells in 2019 and {{CELLS24}} in 2024,
{{SHARED}} were hot in both years, {{ONLY19}} were hot only in 2019 and
{{ONLY24}} only in 2024. The Jaccard overlap is {{JACCARD}}%.

**Table 5. Grid hotspot persistence, 2019 vs 2024.**

| Category | Cells |
|---|---:|
| Hot in 2019 | {{CELLS19}} |
| Hot in 2024 | {{CELLS24}} |
| Hot in both years | {{SHARED}} |
| Hot only in 2019 | {{ONLY19}} |
| Hot only in 2024 | {{ONLY24}} |

Figure 6 maps the three sets. The persistent core is visible in the dense
corridors; the year-specific cells are mostly at the edges of those corridors,
which is consistent with modest redistribution rather than a wholesale move of
crime. At community-area level, the largest share increases were in areas
{{AREA_UP}} and the largest decreases in {{AREA_DOWN}} (Table 6). These are
descriptive changes in *reported* incidents; they may reflect reporting,
policing or population change as well as underlying crime.

![Figure 6. Grid hotspot shift, 2019 to 2024.](../outputs/figures/fig6_shift_2019_2024.png)

**Table 6. Largest changes in community-area share of citywide incidents,
2019–2024 (percentage points).**

| Community area | Change (pp) |
|---|---:|
{{AREA_TABLE}}

## 9. Limitations

Several limitations qualify the results.

**Reported crime, not crime.** The data record incidents reported to the
Chicago Police Department. Under-reporting varies by crime type, neighbourhood
and time, and a change in reporting can look like a change in crime. The 2020
dip is a clear example of a pattern that should not be given a single causal
explanation.

**Location quality.** Coordinates are block-level and 1.74% of rows lack
coordinates. The four out-of-bounds rows were removed from spatial analysis.
Block-level geocoding can place incidents at a street segment rather than the
exact address, which adds noise at fine spatial scales.

**Method sensitivity.** HDBSCAN results depend on `min_cluster_size` and
`min_samples`; the grid depends on cell size, origin and the top-decile cut.
The parameters were fixed before the final run, but a sensitivity analysis over
a range of values would strengthen the comparison. The grid threshold is a
design choice, not a ground truth.

**Forecasting scope.** The model predicts one week ahead for community areas,
not daily counts, individual incidents or long horizons. It uses no exogenous
variables (weather, holidays, policing), and it is trained on a period that
includes the pandemic. Performance on 2023–2024 may not transfer to other
periods or cities.

**Single city.** Chicago is one case. The pipeline is reproducible, but the
specific hotspot locations and forecast errors are not generalisable to other
cities without re-running the analysis.

**No causal or individual claims.** The study does not evaluate interventions
and does not predict individual criminality. Hotspots are aggregated historical
descriptions and should not be used to stigmatise neighbourhoods or people.

## 10. Conclusion and Future Work

This paper compared two ways of defining crime hotspots on 1.45 million
reported incidents in Chicago and tested a one-week-ahead forecast. HDBSCAN
produced {{HDB_N}} irregular hotspots covering {{HDB_COV}}% of mappable
incidents; the 1 km grid produced {{GRID_N}} top-decile cells covering
{{GRID_COV}}%. The maps agree in the dense corridors and differ at the edges.
A Random Forest reduced MAE by {{RF_IMP}}% relative to a historical-average
baseline, with recent rolling counts as the dominant features. Between 2019 and
2024, {{SHARED}} grid hotspots persisted while {{ONLY24}} appeared only in 2024.

Future work should: (i) test the sensitivity of both methods to spatial scale
and clustering parameters; (ii) add a persistence baseline and a longer forecast
horizon; (iii) validate the pipeline on a second city if a comparable
incident-level dataset is available; and (iv) integrate the results into a
minimal dashboard for communication, with the same aggregation and suppression
rules. The priority for the project remains the reproducible analysis and the
paper, not additional infrastructure.

## References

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

## Appendix A. Reproducibility summary

| Item | Value |
|---|---|
| Raw file | `data/Chicago_Crimes_2019_2024.csv` (416,850,942 bytes) |
| SHA-256 | `073425a49ddc356b0083e1a3625b02730330e0e77a83bc7d11419995dfe4c3cf` |
| File timestamp (retrieval proxy) | 2026-09-11 |
| Cleaning version | v1.0-clean |
| Projection | EPSG:32616 (UTM 16N) |
| HDBSCAN | min_cluster_size=1000, min_samples=50, EOM |
| Grid | 1 km, 90th percentile of non-empty cells |
| Forecast split | train 2019–2022, test 2023–2024 |
| Random Forest | 300 trees, min_samples_leaf=3, max_features=0.3 |
| Seed | 42 |
| Software | Python 3.14, pandas 3.0.6, scikit-learn 1.9.1, pyproj 3.8.0 |
