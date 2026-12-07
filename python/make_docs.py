"""Render the Markdown paper/report to HTML, PDF and DOCX.

Requires: markdown (pip), google-chrome, libreoffice.
"""

import subprocess
from pathlib import Path

import markdown

ROOT = Path(__file__).resolve().parent.parent
DOCS = [
    (ROOT / "paper" / "paper.md", ROOT / "paper" / "paper"),
    (ROOT / "report" / "project_report.md", ROOT / "report" / "project_report"),
]

CSS = """
@page { size: A4; margin: 20mm 18mm 20mm 18mm; }
body { font-family: "Times New Roman", Georgia, serif; font-size: 11.5pt;
       line-height: 1.55; color: #1a1a1a; max-width: 100%; }
h1 { font-size: 20pt; line-height: 1.2; margin: 0 0 8pt; }
h2 { font-size: 14.5pt; margin: 18pt 0 6pt; page-break-after: avoid; }
h3 { font-size: 12pt; margin: 12pt 0 4pt; page-break-after: avoid; }
p { margin: 0 0 7pt; text-align: justify; }
img { max-width: 100%; display: block; margin: 10pt auto 4pt;
      page-break-inside: avoid; }
table { border-collapse: collapse; width: 100%; margin: 8pt 0 12pt;
        font-size: 9.5pt; page-break-inside: avoid; }
th, td { border: 1px solid #bbb; padding: 4pt 6pt; text-align: left; }
th { background: #eef3f8; }
code { font-family: "Courier New", monospace; font-size: 9.5pt;
       background: #f4f4f4; padding: 0 2pt; }
pre { background: #f4f4f4; padding: 8pt; font-size: 9pt; overflow-x: auto; }
blockquote { border-left: 3px solid #1f5fa8; margin-left: 0; padding-left: 10pt;
             color: #444; }
hr { border: none; border-top: 1px solid #ccc; margin: 14pt 0; }
"""


def render(md_path: Path, out_base: Path) -> None:
    text = md_path.read_text(encoding="utf-8")
    body = markdown.markdown(text, extensions=["tables", "fenced_code", "toc"])
    html = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<title>{md_path.stem}</title><style>{CSS}</style></head>
<body>{body}</body></html>"""
    html_path = out_base.with_suffix(".html")
    html_path.write_text(html, encoding="utf-8")

    pdf_path = out_base.with_suffix(".pdf")
    chrome = Path("/opt/google/chrome/chrome")
    chrome_cmd = str(chrome) if chrome.exists() else "google-chrome"
    subprocess.run([
        chrome_cmd, "--headless", "--disable-gpu", "--no-sandbox",
        "--allow-file-access-from-files", "--virtual-time-budget=10000",
        f"--print-to-pdf={pdf_path}", "--no-pdf-header-footer",
        html_path.resolve().as_uri(),
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    from pdf2docx import Converter
    docx_path = out_base.with_suffix(".docx")
    cv = Converter(str(pdf_path))
    cv.convert(str(docx_path))
    cv.close()
    print(f"Rendered {pdf_path} and {docx_path}")


for md, base in DOCS:
    if md.exists():
        render(md, base)
    else:
        print(f"Skipping missing {md}")
