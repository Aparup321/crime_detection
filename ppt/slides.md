# Review deck outline (7 slides)

1. **Title** — Crime Hotspot Detection in Major Cities; Chicago 2019–2024.
2. **Objective and RQs** — RQ1 HDBSCAN vs grid; RQ2 next-week forecast; RQ3 2019→2024 shift.
3. **Dataset** — 1,448,934 incidents; 98.3% usable coordinates; 2019–2024; Fig1 monthly curve.
4. **Method** — UTM 16N; HDBSCAN (200/20); 1 km grid top decile; Random Forest 300 trees.
5. **RQ1 results** — HDBSCAN 327 hotspots, 63.2% coverage; grid 68 cells, 33.1% coverage; Fig3/Fig4.
6. **RQ2 + RQ3** — RF MAE 8.45 vs baseline 12.06; 51 shared hotspots, 17 new in 2024; Fig5/Fig6.
7. **Next steps + limitations** — paper Sections 3–4, sensitivity check, results/limitations, deck/report/demo; reported crimes only, block-level locations, one city, one-week horizon.
