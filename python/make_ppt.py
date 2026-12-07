"""Build the 7-slide review deck from the generated results.

Run after python/run_all.py:
    .venv/bin/python python/make_ppt.py
"""

import json
from pathlib import Path

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parent.parent
RES = ROOT / "outputs" / "results"
FIG = ROOT / "outputs" / "figures"
OUT = ROOT / "ppt" / "Crime_Hotspot_Review.pptx"
OUT.parent.mkdir(parents=True, exist_ok=True)

summary = json.loads((RES / "hotspot_summary.json").read_text())
ml = json.loads((RES / "ml_results.json").read_text())
shift = json.loads((RES / "rq3_shift.json").read_text())
clean = json.loads((RES / "cleaning_report.json").read_text())
eda = json.loads((RES / "eda_summary.json").read_text())

NAVY = RGBColor(0x14, 0x20, 0x2B)
ACCENT = RGBColor(0x1F, 0x5F, 0xA8)
LIGHT = RGBColor(0xF4, 0xF7, 0xF9)
GRAY = RGBColor(0x5C, 0x6B, 0x78)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
RED = RGBColor(0xA6, 0x3A, 0x2F)

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
BLANK = prs.slide_layouts[6]
W, H = prs.slide_width, prs.slide_height


def textbox(slide, l, t, w, h, text="", size=16, bold=False, color=NAVY,
            align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, font="Calibri"):
    box = slide.shapes.add_textbox(Inches(l), Inches(t), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    p = tf.paragraphs[0]
    p.alignment = align
    run = p.add_run()
    run.text = text
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = color
    run.font.name = font
    return box


def bullets(slide, l, t, w, h, items, size=17, color=NAVY, spacing=10):
    box = slide.shapes.add_textbox(Inches(l), Inches(t), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = True
    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(spacing)
        run = p.add_run()
        run.text = "•  " + item
        run.font.size = Pt(size)
        run.font.color.rgb = color
        run.font.name = "Calibri"
    return box


def header(slide, kicker, title):
    bar = slide.shapes.add_shape(1, 0, 0, W, Inches(0.12))
    bar.fill.solid()
    bar.fill.fore_color.rgb = ACCENT
    bar.line.fill.background()
    textbox(slide, 0.65, 0.42, 12, 0.3, kicker.upper(), size=11, bold=True, color=ACCENT)
    textbox(slide, 0.65, 0.72, 12, 0.7, title, size=30, bold=True, color=NAVY)


def footer(slide, number):
    textbox(slide, 0.65, 7.05, 8, 0.3,
            "Chicago crime hotspots 2019–2024 · MCA project review", size=9, color=GRAY)
    textbox(slide, 12.2, 7.05, 0.6, 0.3, str(number), size=9, color=GRAY,
            align=PP_ALIGN.RIGHT)


def add_image_fit(slide, path, l, t, w, h):
    with Image.open(path) as im:
        iw, ih = im.size
    scale = min(w / iw, h / ih)
    pw, ph = iw * scale, ih * scale
    left = l + (w - pw) / 2
    top = t + (h - ph) / 2
    slide.shapes.add_picture(str(path), Inches(left), Inches(top),
                             width=Inches(pw), height=Inches(ph))


def stat_card(slide, l, t, w, h, value, label, accent=ACCENT):
    card = slide.shapes.add_shape(1, Inches(l), Inches(t), Inches(w), Inches(h))
    card.fill.solid()
    card.fill.fore_color.rgb = LIGHT
    card.line.color.rgb = RGBColor(0xDD, 0xE4, 0xEA)
    textbox(slide, l + 0.2, t + 0.18, w - 0.4, 0.55, value, size=26, bold=True,
            color=accent)
    textbox(slide, l + 0.2, t + 0.78, w - 0.4, h - 0.9, label, size=12, color=GRAY)


def table(slide, l, t, w, rows, col_widths, header_row=True, font_size=14):
    shape = slide.shapes.add_table(len(rows), len(rows[0]), Inches(l), Inches(t),
                                   Inches(w), Inches(0.4 * len(rows)))
    tbl = shape.table
    for i, cw in enumerate(col_widths):
        tbl.columns[i].width = Inches(cw)
    for r, row in enumerate(rows):
        for c, value in enumerate(row):
            cell = tbl.cell(r, c)
            cell.text = str(value)
            cell.margin_left = Inches(0.08)
            cell.margin_right = Inches(0.08)
            cell.margin_top = Inches(0.03)
            cell.margin_bottom = Inches(0.03)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            p = cell.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.LEFT if c == 0 else PP_ALIGN.RIGHT
            for run in p.runs:
                run.font.size = Pt(font_size)
                run.font.name = "Calibri"
                run.font.color.rgb = NAVY
                run.font.bold = header_row and r == 0
            cell.fill.solid()
            if header_row and r == 0:
                cell.fill.fore_color.rgb = RGBColor(0xE8, 0xF0, 0xF8)
            else:
                cell.fill.fore_color.rgb = WHITE
    return tbl


# ---------------------------------------------------------------- slide 1 ---
s = prs.slides.add_slide(BLANK)
bg = s.shapes.add_shape(1, 0, 0, W, H)
bg.fill.solid()
bg.fill.fore_color.rgb = NAVY
bg.line.fill.background()
textbox(s, 0.9, 1.35, 11.5, 0.4, "MCA FINAL-YEAR PROJECT · CHICAGO CASE STUDY",
        size=13, bold=True, color=RGBColor(0x9F, 0xC3, 0xE8))
textbox(s, 0.9, 1.85, 11.6, 0.9,
        "Crime Hotspot Detection", size=44, bold=True, color=WHITE)
textbox(s, 0.9, 2.65, 11.6, 0.9,
        "in Major Cities", size=44, bold=True, color=WHITE)
textbox(s, 0.9, 4.15, 11, 0.5,
        "Density-based vs grid hotspots, and next-week forecasting, 2019–2024",
        size=20, color=RGBColor(0xC9, 0xD6, 0xE2))
textbox(s, 0.9, 6.55, 11, 0.35,
        "Reported incident data · City of Chicago open data · Review presentation",
        size=11, color=RGBColor(0x9F, 0xC3, 0xE8))

# ---------------------------------------------------------------- slide 2 ---
s = prs.slides.add_slide(BLANK)
header(s, "Objective", "One city, three questions")
textbox(s, 0.65, 1.55, 12, 0.5,
        "Describe where reported crime concentrates and whether recent counts help forecast the next week.",
        size=17, color=GRAY)
cards = [
    ("RQ1", "Hotspot method", "How do HDBSCAN hotspots differ from a 1 km grid baseline?"),
    ("RQ2", "Short-term forecast", "Can historical counts forecast next-week counts per community area?"),
    ("RQ3", "Temporal shift", "How did hotspots shift from 2019 to 2024?"),
]
for i, (tag, title, body) in enumerate(cards):
    l = 0.65 + i * 4.05
    card = s.shapes.add_shape(1, Inches(l), Inches(2.35), Inches(3.75), Inches(2.55))
    card.fill.solid()
    card.fill.fore_color.rgb = LIGHT
    card.line.color.rgb = RGBColor(0xDD, 0xE4, 0xEA)
    textbox(s, l + 0.25, 2.55, 3.2, 0.35, tag, size=12, bold=True, color=ACCENT)
    textbox(s, l + 0.25, 2.95, 3.2, 0.45, title, size=19, bold=True, color=NAVY)
    textbox(s, l + 0.25, 3.55, 3.2, 1.1, body, size=14, color=GRAY)
textbox(s, 0.65, 5.35, 12, 0.4,
        "Scope is deliberately small: one city, one clustering method, one grid baseline, one forecasting model.",
        size=14, color=GRAY)
footer(s, 2)
s.notes_slide.notes_text_frame.text = "Three questions: compare hotspot methods, test a one-week forecast, and describe the 2019 to 2024 shift. Scope is deliberately one city and one model."

# ---------------------------------------------------------------- slide 3 ---
s = prs.slides.add_slide(BLANK)
header(s, "Dataset", "1.45 million reported incidents, 2019–2024")
stat_card(s, 0.65, 1.55, 2.7, 1.25, f"{clean['input_rows']:,}", "incident records")
stat_card(s, 3.55, 1.55, 2.7, 1.25, f"{clean['spatial_rows'] / clean['input_rows'] * 100:.1f}%",
          "with usable coordinates")
stat_card(s, 6.45, 1.55, 2.7, 1.25, "0", "duplicate ids")
stat_card(s, 9.35, 1.55, 3.3, 1.25, "2019–2024", "complete date range")
bullets(s, 0.65, 3.15, 6.0, 3.3, [
    "City of Chicago open data, incident level",
    f"Missing coordinates: {clean['missing_coord_rows']:,} (1.74%) — excluded from maps only",
    "Fields: date/time, crime type, block-level lat/long, community area",
    "Reported crimes only: reporting bias is a stated limitation",
], size=15)
add_image_fit(s, FIG / "fig1_monthly.png", 6.85, 3.05, 5.8, 3.6)
footer(s, 3)
s.notes_slide.notes_text_frame.text = "The raw slice has 1.45 million rows. 98.3 percent have usable coordinates; the 1.74 percent missing are kept for time counts but excluded from maps. The monthly curve shows the 2020 dip and recovery."

# ---------------------------------------------------------------- slide 4 ---
s = prs.slides.add_slide(BLANK)
header(s, "Method", "Two hotspot definitions, one forecast model")
textbox(s, 0.65, 1.55, 5.7, 0.4, "HDBSCAN (primary)", size=19, bold=True, color=ACCENT)
bullets(s, 0.65, 2.0, 5.7, 2.2, [
    "Project WGS84 to UTM 16N (metres)",
    "Dense clusters of arbitrary shape; sparse points are noise",
    "min_cluster_size = 1000, min_samples = 50",
], size=15)
textbox(s, 6.9, 1.55, 5.7, 0.4, "1 km grid (baseline)", size=19, bold=True, color=ACCENT)
bullets(s, 6.9, 2.0, 5.7, 2.2, [
    "Fixed 1 km × 1 km cells aligned to UTM 16N",
    "Hotspot = cell in the top decile of six-year counts",
    "Transparent and easy to join to administrative data",
], size=15)
line = s.shapes.add_shape(1, Inches(0.65), Inches(4.25), Inches(12.0), Inches(0.02))
line.fill.solid()
line.fill.fore_color.rgb = RGBColor(0xDD, 0xE4, 0xEA)
line.line.fill.background()
textbox(s, 0.65, 4.45, 12, 0.4, "Forecasting (RQ2)", size=19, bold=True, color=ACCENT)
bullets(s, 0.65, 4.9, 12, 1.7, [
    "Target: weekly count per community area (77 areas)",
    "Features: lag 1–4 weeks, 4/8-week rolling means, seasonal terms, area identity",
    "Random Forest, 300 trees; train 2019–2022, test 2023–2024; baseline = historical area mean",
], size=15)
footer(s, 4)
s.notes_slide.notes_text_frame.text = "HDBSCAN clusters projected coordinates and treats sparse points as noise. The grid is the transparent baseline. Both are descriptive; the forecast is a separate weekly model."

# ---------------------------------------------------------------- slide 5 ---
s = prs.slides.add_slide(BLANK)
header(s, "RQ1", "HDBSCAN vs grid: similar core, different edges")
add_image_fit(s, FIG / "fig3_hdbscan_map.png", 0.55, 1.45, 4.5, 5.2)
add_image_fit(s, FIG / "fig4_grid_map.png", 5.15, 1.45, 4.5, 5.2)
h, g = summary["hdbscan"], summary["grid"]
table(s, 9.85, 1.7, 3.0, [
    ["", "HDBSCAN", "Grid"],
    ["Hotspots", f"{h['n_hotspots']}", f"{g['n_hotspots']}"],
    ["Coverage", f"{h['coverage_pct']:.1f}%", f"{g['coverage_pct']:.1f}%"],
], [1.05, 0.95, 0.95], font_size=12)
textbox(s, 9.85, 3.35, 3.0, 2.9,
        f"{g['share_of_grid_hotspots_with_hdbscan_points_pct']:.0f}% of grid hotspots contain "
        f"HDBSCAN-assigned incidents. Density clusters follow streets; grid cells impose "
        f"fixed boundaries.",
        size=13, color=GRAY)
footer(s, 5)
s.notes_slide.notes_text_frame.text = "HDBSCAN produces irregular clusters; the grid uses fixed cells. The broad corridors agree, but the edges differ. Coverage is not accuracy: neither method has ground-truth hotspot labels."

# ---------------------------------------------------------------- slide 6 ---
s = prs.slides.add_slide(BLANK)
header(s, "RQ2 & RQ3", "Recent history predicts; hotspots mostly persist")
textbox(s, 0.65, 1.5, 5.4, 0.4, "Next-week forecast (2023–2024)", size=17, bold=True, color=ACCENT)
m = ml["metrics"]
table(s, 0.65, 1.95, 5.3, [
    ["Model", "MAE", "RMSE"],
    ["Random Forest", f"{m['random_forest']['mae']:.2f}", f"{m['random_forest']['rmse']:.2f}"],
    ["Historical mean", f"{m['historical_average_baseline']['mae']:.2f}",
     f"{m['historical_average_baseline']['rmse']:.2f}"],
], [2.5, 1.35, 1.45], font_size=14)
textbox(s, 0.65, 3.25, 5.3, 0.7,
        f"MAE improves by {ml['mae_improvement_over_baseline_pct']:.1f}% over the baseline.",
        size=15, bold=True, color=RED)
add_image_fit(s, FIG / "fig5_feature_importance.png", 0.65, 3.85, 5.3, 3.0)
textbox(s, 6.5, 1.5, 6.1, 0.4, "Hotspot shift, 2019 → 2024", size=17, bold=True, color=ACCENT)
add_image_fit(s, FIG / "fig6_shift_2019_2024.png", 6.5, 1.9, 3.0, 4.7)
bullets(s, 9.7, 2.0, 3.0, 3.8, [
    f"{shift['shared_cells']} cells hot in both years",
    f"{shift['only_2024']} new in 2024",
    f"{shift['only_2019']} dropped after 2019",
    f"Jaccard overlap {shift['jaccard_overlap_pct']:.0f}%",
], size=14)
footer(s, 6)
s.notes_slide.notes_text_frame.text = "The Random Forest beats the historical mean by about 30 percent MAE. Recent rolling counts dominate. For RQ3, most top-decile cells persist; only a minority are year-specific."

# ---------------------------------------------------------------- slide 7 ---
s = prs.slides.add_slide(BLANK)
header(s, "Next", "What we will do next")
textbox(s, 0.65, 1.5, 6.0, 0.4, "Next steps", size=19, bold=True, color=ACCENT)
bullets(s, 0.65, 1.95, 6.2, 3.9, [
    "Write paper Sections 3–4 (dataset and method)",
    "Add parameter sensitivity check (cluster size, cell size)",
    "Draft results, limitations and conclusion",
    "Finalise 7-slide deck, report and demo script",
], size=16)
textbox(s, 7.0, 1.5, 5.7, 0.4, "Limitations to state", size=19, bold=True, color=RED)
bullets(s, 7.0, 1.95, 5.7, 3.9, [
    "Reported crimes only; reporting bias",
    "Block-level location, 1.74% missing coordinates",
    "One city, one model, one-week horizon",
    "No individual-level prediction or causal claim",
], size=16)
box = s.shapes.add_shape(1, Inches(0.65), Inches(5.75), Inches(12.0), Inches(0.85))
box.fill.solid()
box.fill.fore_color.rgb = LIGHT
box.line.color.rgb = RGBColor(0xDD, 0xE4, 0xEA)
textbox(s, 0.9, 5.93, 11.5, 0.5,
        "Priority: reproducible results and the research paper. Dashboard stays minimal.",
        size=15, bold=True, color=NAVY)
footer(s, 7)
s.notes_slide.notes_text_frame.text = "Close with the plan: paper sections, sensitivity check, results and limitations, then final deck and report. State the limitations clearly: reported crimes, block-level locations, one city and a one-week horizon."

prs.save(OUT)
print(f"Wrote {OUT}")

# Markdown outline for editing / review
h, g = summary["hdbscan"], summary["grid"]
m = ml["metrics"]
outline = f"""# Review deck outline (7 slides)

1. **Title** — Crime Hotspot Detection in Major Cities; Chicago 2019–2024.
2. **Objective and RQs** — RQ1 HDBSCAN vs grid; RQ2 next-week forecast; RQ3 2019→2024 shift.
3. **Dataset** — 1,448,934 incidents; 98.3% usable coordinates; 2019–2024; Fig1 monthly curve.
4. **Method** — UTM 16N; HDBSCAN (200/20); 1 km grid top decile; Random Forest 300 trees.
5. **RQ1 results** — HDBSCAN {h['n_hotspots']} hotspots, {h['coverage_pct']:.1f}% coverage; grid {g['n_hotspots']} cells, {g['coverage_pct']:.1f}% coverage; Fig3/Fig4.
6. **RQ2 + RQ3** — RF MAE {m['random_forest']['mae']:.2f} vs baseline {m['historical_average_baseline']['mae']:.2f}; {shift['shared_cells']} shared hotspots, {shift['only_2024']} new in 2024; Fig5/Fig6.
7. **Next steps + limitations** — paper Sections 3–4, sensitivity check, results/limitations, deck/report/demo; reported crimes only, block-level locations, one city, one-week horizon.
"""
(OUT.parent / "slides.md").write_text(outline, encoding="utf-8")
print(f"Wrote {OUT.parent / 'slides.md'}")

