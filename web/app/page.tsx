import summary from "../data/summary.json";

const fmt = (n: number) => n.toLocaleString("en-US");

export default function Home() {
  const h = summary.hotspots.hdbscan;
  const g = summary.hotspots.grid;
  const f = summary.forecast;
  const s = summary.shift;

  return (
    <>
      <header className="hero">
        <div className="wrap">
          <div className="kicker">MCA final-year project · Chicago case study</div>
          <h1>Where reported crime concentrates in Chicago, 2019–2024</h1>
          <p>
            A reproducible analysis of 1.45 million incident records: density-based
            hotspot detection, a grid baseline, and one-week-ahead forecasts for
            community areas.
          </p>
        </div>
      </header>

      <main className="wrap">
        <div className="stats">
          <div className="stat">
            <div className="value">{fmt(summary.dataset.rows)}</div>
            <div className="label">reported incidents, 2019–2024</div>
          </div>
          <div className="stat">
            <div className="value">{summary.dataset.spatial_share_pct.toFixed(1)}%</div>
            <div className="label">records with usable coordinates</div>
          </div>
          <div className="stat">
            <div className="value">{h.n_hotspots}</div>
            <div className="label">HDBSCAN hotspots ({h.coverage_pct.toFixed(1)}% coverage)</div>
          </div>
          <div className="stat">
            <div className="value">{f.rf_mae.toFixed(2)}</div>
            <div className="label">forecast MAE (crimes per area-week)</div>
          </div>
        </div>

        <section>
          <h2>The dataset</h2>
          <p className="lede">
            City of Chicago open crime data, 2019-01-01 to 2024-12-31. Every record
            has a timestamp, a primary crime type and, for {summary.dataset.spatial_share_pct.toFixed(1)}%
            of rows, block-level coordinates. {fmt(summary.dataset.missing_rows)} rows
            without coordinates are excluded from spatial analysis but retained for
            temporal counts.
          </p>
          <div className="grid-2">
            <div className="card">
              <img src="/figures/fig1_monthly.png" alt="Monthly reported crimes 2019-2024" />
              <div className="caption">
                Fig. 1 — Monthly reported incidents. The 2020 dip coincides with
                pandemic disruption; counts recover from 2022.
              </div>
            </div>
            <div className="card">
              <img src="/figures/fig2_categories.png" alt="Top crime categories" />
              <div className="caption">
                Fig. 2 — Ten most frequent categories; theft and battery account for
                about 40% of all reports.
              </div>
            </div>
          </div>
        </section>

        <section>
          <h2>Hotspot detection</h2>
          <p className="lede">
            HDBSCAN finds dense, irregular clusters in projected coordinates (UTM 16N).
            The baseline labels 1 km grid cells in the top decile of incident counts.
            Both describe historical concentrations, not people.
          </p>
          <table>
            <thead>
              <tr>
                <th>Method</th>
                <th className="num">Hotspots</th>
                <th className="num">Incidents covered</th>
                <th className="num">Coverage</th>
              </tr>
            </thead>
            <tbody>
              <tr>
                <td>HDBSCAN (min cluster size {h.min_cluster_size})</td>
                <td className="num">{fmt(h.n_hotspots)}</td>
                <td className="num">{fmt(h.incidents_in_hotspots)}</td>
                <td className="num">{h.coverage_pct.toFixed(1)}%</td>
              </tr>
              <tr>
                <td>1 km grid (top decile)</td>
                <td className="num">{fmt(g.n_hotspots)} cells</td>
                <td className="num">{fmt(g.incidents_in_hotspots)}</td>
                <td className="num">{g.coverage_pct.toFixed(1)}%</td>
              </tr>
            </tbody>
          </table>
          <div className="grid-2" style={{ marginTop: 20 }}>
            <div className="card">
              <img src="/figures/fig3_hdbscan_map.png" alt="HDBSCAN hotspot map" />
              <div className="caption">Fig. 3 — HDBSCAN hotspots. Numbers mark the
                twelve largest clusters by incident count.</div>
            </div>
            <div className="card">
              <img src="/figures/fig4_grid_map.png" alt="Grid hotspot map" />
              <div className="caption">Fig. 4 — Grid baseline. Red cells are in the
                top decile of six-year incident counts.</div>
            </div>
          </div>
        </section>

        <section>
          <h2>Next-week forecasting</h2>
          <p className="lede">
            One Random Forest predicts the weekly count for each of 77 community
            areas using the previous four weeks, rolling averages and seasonal terms.
            Training uses 2019–2022; testing uses 2023–2024. The baseline is each
            area&apos;s historical mean.
          </p>
          <table>
            <thead>
              <tr>
                <th>Model</th>
                <th className="num">MAE</th>
                <th className="num">RMSE</th>
              </tr>
            </thead>
            <tbody>
              <tr>
                <td>Random Forest</td>
                <td className="num">{f.rf_mae.toFixed(2)}</td>
                <td className="num">{f.rf_rmse.toFixed(2)}</td>
              </tr>
              <tr>
                <td>Historical-average baseline</td>
                <td className="num">{f.baseline_mae.toFixed(2)}</td>
                <td className="num">{f.baseline_rmse.toFixed(2)}</td>
              </tr>
            </tbody>
          </table>
          <div className="grid-2" style={{ marginTop: 20 }}>
            <div className="card">
              <img src="/figures/fig5_feature_importance.png" alt="Feature importance" />
              <div className="caption">Fig. 5 — Recent lags and rolling averages
                dominate; area identity adds little once recent history is known.</div>
            </div>
            <div className="card">
              <img src="/figures/fig6_shift_2019_2024.png" alt="Hotspot shift 2019 to 2024" />
              <div className="caption">
                Fig. 6 — RQ3: grid hotspots in 2019 only (blue), 2024 only (red) and
                both years (purple). {s.shared} cells persist; {s.only_2024} are new
                in 2024.
              </div>
            </div>
          </div>
        </section>

        <section>
          <h2>Method and reproducibility</h2>
          <div className="grid-2">
            <div className="card">
              <strong>Pipeline</strong>
              <ul className="clean">
                <li>Raw portal slice → validated clean parquet (v1.0)</li>
                <li>WGS84 → UTM 16N for metric clustering</li>
                <li>HDBSCAN: min cluster size 200, min samples 20</li>
                <li>Grid baseline: 1 km cells, top decile</li>
                <li>Random Forest: 300 trees, chronological split</li>
              </ul>
            </div>
            <div className="card">
              <strong>Reproducibility</strong>
              <ul className="clean">
                <li>Raw file SHA-256 recorded</li>
                <li>Fixed random seed 42</li>
                <li>Parameters and versions in REPRODUCIBILITY.md</li>
                <li>One command: <code>python/run_all.py</code></li>
              </ul>
            </div>
          </div>
        </section>

        <section>
          <div className="note">
            <strong>Limitations.</strong> These are reported crimes, subject to
            reporting bias and a short publication lag. Locations are block-level,
            not exact addresses. Hotspots describe aggregated historical places and
            periods; they do not predict individual criminality and should not be
            used to target people. Results cover Chicago only.
          </div>
        </section>
      </main>

      <footer>
        <div className="wrap">
          Source: City of Chicago, Crimes 2001 to Present (ijzp-q8t2), retrieved
          2026. Licence: City of Chicago terms of use. Analysis: MCA project,
          2026. This dashboard is a static summary of the reproducible Python
          pipeline.
        </div>
      </footer>
    </>
  );
}
