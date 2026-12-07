# Review guide

## Five-minute demo order

1. **One-line framing.** "We analyse 1.45 million reported Chicago incidents
   from 2019–2024, compare HDBSCAN with a 1 km grid, and test a one-week-ahead
   forecast."
2. **Verification.** Open `verification_report.md`: 4/4 PASS, 1.74% missing
   coordinates, 0 duplicates, 4 out-of-bounds rows.
3. **Live demo.** Run `.venv/bin/python python/demo_review.py` (about 40 s).
   It prints the year spread, missing share, duplicate count and top categories.
4. **Full pipeline (optional).** Run `python/verify_chicago.py` and point at the
   chunk progress: `chunk 0 ... chunk 7 total=1448934`.
5. **Figures.** Show Fig1 monthly curve, Fig2 categories, Fig3 HDBSCAN map,
   Fig4 grid map.
6. **Results.** Use the PPT: RQ1 comparison, RQ2 MAE/RMSE table, RQ3 shift.
7. **Close.** State limitations and next steps; do not claim individual
   prediction or causal effects.

## Numbers to remember

| Item | Value |
|---|---|
| Raw rows | 1,448,934 |
| Missing coordinates | 25,249 (1.74%) |
| Usable coordinates | 1,423,681 (98.26%) |
| Duplicates | 0 |
| Out-of-bounds | 4 |
| Date range | 2019-01-01 to 2024-12-31 |
| Community areas | 77 |
| Forecast split | train 2019–2022, test 2023–2024 |
| HDBSCAN hotspots / coverage | 327 / 63.2% |
| Grid hotspots / coverage | 68 / 33.1% |
| Random Forest MAE / RMSE | 8.45 / 12.62 |
| Baseline MAE / RMSE | 12.06 / 18.22 |
| MAE improvement | 29.9% |

Hotspot counts and coverage are in `outputs/results/hotspot_summary.json` and on
slide 5. Use those exact values; do not round from memory.

## Likely questions

**Why Chicago, not India?**
Indian public crime aggregates generally lack incident-level latitude/longitude.
Chicago publishes incident-level records with dates, categories and block-level
coordinates, which makes the pipeline reproducible. This is stated as a
single-city case study, not a claim about all cities.

**Why 2019–2024?**
It gives six complete years, enough for a train/test split and a before/after
comparison, while keeping the download and runtime manageable.

**Why HDBSCAN?**
It finds clusters of arbitrary shape and explicitly labels sparse points as
noise, avoiding a single global radius. It is compared with the simplest
transparent baseline, a 1 km grid.

**Why is 1.74% missing?**
Some incidents are geocoded to block level only or lack coordinates. They are
kept for temporal counts and excluded from spatial analysis, so the maps do not
pretend to cover them.

**Why does grid coverage differ from HDBSCAN coverage?**
The two methods select different amounts of the city. The grid uses top-decile
cells (a deliberately narrow selection); HDBSCAN assigns dense areas to clusters
and treats sparse points as noise. Coverage is descriptive, not accuracy.

**Is the forecast predicting crime?**
It predicts weekly *reported counts* per community area, one week ahead. It does
not predict individual behaviour, and it uses no policing or demographic
variables.

**Why Random Forest?**
It handles non-linear lag relationships and interactions, needs little tuning,
and is easy to compare with a historical-average baseline. One model only, as
scoped.

**What about reporting bias?**
It is a stated limitation: under-reporting varies by crime type, place and time;
the 2020 dip may reflect reporting and policing as well as underlying crime.

**What is novel?**
Not a new algorithm. The contribution is a reproducible, documented comparison
on current public data, with a chronological forecast and explicit limitations.

## Do not claim

- That hotspots predict individual criminality.
- That the map proves where crime will happen next.
- That the forecast is causal or that policing caused a change.
- That one method is universally better; the comparison is descriptive.

## If asked to run the code

```bash
.venv/bin/python python/demo_review.py      # fast, ~40 s
.venv/bin/python python/verify_chicago.py   # full verification, 1-2 min
.venv/bin/python python/run_all.py          # everything, 25-35 min
```

Show `git status` afterwards: generated files are reproducible; nothing needs to
be committed for the demo.

## Remaining polish

- Re-read paper Sections 6–8 after the final hotspot run.
- Check every figure number and table number in the text.
- Add the final numbers to the PPT if the hotspot run changes.
- Practise the 5-minute demo once with a timer.
