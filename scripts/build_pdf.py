"""Combine the docs and the generated outputs into one submission PDF.

Run:  python scripts/build_pdf.py [output.pdf]
Needs: markdown, pypdf, and Chromium (or Google Chrome) on PATH.
"""
import re
import shutil
import subprocess
import sys
import tempfile
from datetime import date
from pathlib import Path

import markdown
from pypdf import PdfWriter

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "output" / "submission.pdf"  # pass a path to save elsewhere
REPO_URL = "https://github.com/petro-joseph/fde-health-bulletin"

SECTIONS = [
    ("1-scoping.md", "Part 1"),
    ("2-design.md", "Part 2"),
    ("3-implementation-notes.md", "Part 2"),
    ("4-hardening.md", "Part 3"),
    ("5-handover.md", "Part 4"),
    ("6-decisions.md", "Appendix"),
]
DIAGRAMS = ["diagrams/architecture-prototype.png", "diagrams/architecture-production.png"]  # order of appearance in 2-design.md

CSS = """
@page { size: A4; margin: 12mm 16mm; }
body { font-family: "Segoe UI", Roboto, Helvetica, Arial, sans-serif; color: #1d2433; font-size: 10pt; line-height: 1.35; }
h1 { font-size: 18pt; border-bottom: 3px solid #1f5fa8; padding-bottom: 6px; margin-top: 0; }
h2 { font-size: 13.5pt; margin-top: 18px; border-bottom: 1px solid #e3e6ec; padding-bottom: 4px; }
h3 { font-size: 11.5pt; margin-top: 16px; }
table { border-collapse: collapse; width: 100%; font-size: 9pt; margin: 8px 0; }
th { background: #f1f4f8; text-align: left; }
th, td { border: 1px solid #d9dee6; padding: 4px 6px; vertical-align: top; }
tr, img { break-inside: avoid; }
code { background: #f1f4f8; padding: 1px 4px; border-radius: 3px; font-size: 9pt; }
pre { background: #f1f4f8; padding: 8px; font-size: 8.5pt; white-space: pre-wrap; }
img.diagram { width: 100%; margin: 8px 0; }
.part { page-break-before: always; }
.cover { height: 255mm; display: flex; flex-direction: column; justify-content: center; }
.cover h1 { font-size: 26pt; border: 0; }
.cover .meta { color: #5b6475; font-size: 11pt; }
.cover ul { font-size: 11pt; }
"""


def find_chrome() -> str:
    for name in ("chromium", "chromium-browser", "google-chrome", "google-chrome-stable"):
        if path := shutil.which(name):
            return path
    sys.exit("Chromium or Chrome is required to print the PDF.")


def space_lists(text: str) -> str:
    """python-markdown needs a blank line between a paragraph and a list; GitHub does not."""
    item, out, prev = re.compile(r"(- |\d+\. )"), [], ""
    for line in text.split("\n"):
        if item.match(line) and prev.strip() and not item.match(prev.lstrip()):
            out.append("")
        out.append(line)
        prev = line
    return "\n".join(out)


def md_to_html(text: str, diagram_iter) -> str:
    text = re.sub(r"^> DRAFT.*\n\n?", "", text, flags=re.M)  # review notes are not part of the submission
    text = text.replace("- [ ] ", "- ☐ ")  # checklist boxes
    # Mermaid blocks become the exported PNG images.
    text = re.sub(r"```mermaid\n.*?```", lambda _: f'<img class="diagram" src="{next(diagram_iter)}">', text, flags=re.S)
    return markdown.markdown(space_lists(text), extensions=["tables", "fenced_code", "sane_lists"], tab_length=2)


def cover() -> str:
    return f"""<section class="cover">
<h1>Forward Deployed Engineer Assignment</h1>
<p class="meta">Petro Ghati · Sand Technologies · {date.today():%d %B %Y}</p>
<p><strong>Scenario:</strong> a Ministry of Health says "our data is a mess". I chose to automate the
Quarterly Health Bulletin (Problem A) and built a working prototype on the sample data.</p>
<ul>
<li>Code, README and outputs: <a href="{REPO_URL}">{REPO_URL}</a> (the sample data is left out because it is marked confidential; the README says where to put the five CSVs)</li>
<li>One command validates the data (10 checks), calculates the bulletin metrics, and produces an HTML bulletin and a data-quality report.</li>
<li>The sample data has real problems the prototype catches: month labels that look wrong (January and March twice, February and December never), tier and GPS conflicts, and "None" values that tools read as missing.</li>
</ul>
<p><strong>Contents:</strong> Part 1 Scoping · Part 2 Design and Prototype · Part 3 Production Hardening ·
Part 4 Handover · Appendix: Decision log, Bulletin output, Data-quality report</p>
</section>"""


def print_pdf(chrome: str, html_path: Path, pdf_path: Path):
    subprocess.run(
        [chrome, "--headless=new", "--no-sandbox", "--disable-gpu", "--no-pdf-header-footer",
         f"--print-to-pdf={pdf_path}", html_path.as_uri()],
        check=True, capture_output=True,
    )


def main():
    chrome = find_chrome()
    diagrams = iter((DOCS / d).as_uri() for d in DIAGRAMS)
    body = [cover()]
    for filename, _part in SECTIONS:
        body.append(f'<section class="part">{md_to_html((DOCS / filename).read_text(), diagrams)}</section>')
    body.append('<section><h2>Prototype output</h2>'
                '<p>The following pages are the generated <strong>Quarterly Health Bulletin</strong> and the '
                '<strong>Data-quality report</strong>, printed directly from <code>output/</code>. '
                f'Source code: <a href="{REPO_URL}">{REPO_URL}</a>.</p></section>')
    html = f'<!DOCTYPE html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body>{"".join(body)}</body></html>'

    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        (tmp / "main.html").write_text(html, encoding="utf-8")
        parts = [tmp / "main.pdf", tmp / "bulletin.pdf", tmp / "quality.pdf"]
        print_pdf(chrome, tmp / "main.html", parts[0])
        print_pdf(chrome, ROOT / "output" / "bulletin.html", parts[1])
        print_pdf(chrome, ROOT / "output" / "data_quality_report.html", parts[2])
        writer = PdfWriter()
        for p in parts:
            writer.append(str(p))
        OUT.parent.mkdir(parents=True, exist_ok=True)
        with open(OUT, "wb") as f:
            writer.write(f)
    print(f"Wrote {OUT} ({len(writer.pages)} pages)")


if __name__ == "__main__":
    main()
