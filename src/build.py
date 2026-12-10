"""Build the Quarterly Health Bulletin and the data-quality report as HTML.

Run:  python src/build.py
Output: output/bulletin.html, output/data_quality_report.html

D-12: static, self-contained HTML (no server, no internet, no JavaScript libraries).
It opens on any laptop, can be emailed, printed or saved as PDF, which suits
offices with unreliable connectivity. In production, the same metrics would feed
Sand's Analytics Template Toolkit (Superset) dashboards.
"""
from datetime import date
from pathlib import Path

from jinja2 import Environment, FileSystemLoader

from load import load_all
from metrics import compute_all
from validate import ERROR, PASS, WARNING, run_checks

ROOT = Path(__file__).resolve().parent.parent
OUTPUT = ROOT / "output"


def trend_svg(national, targets, width=640, height=240) -> str:
    """Small inline SVG line chart: NMR and SBR per quarter, with the target line.
    Partial quarters are drawn as hollow points (D-05). Hand-written SVG keeps the
    bulletin dependency-free."""
    pad_l, pad_r, pad_t, pad_b = 44, 110, 16, 34
    plot_w, plot_h = width - pad_l - pad_r, height - pad_t - pad_b
    quarters = national["quarter"].tolist()
    y_max = max(60, float(national[["nmr", "sbr"]].max().max()) * 1.1)

    def x(i):
        return pad_l + (plot_w * i / max(len(quarters) - 1, 1))

    def y(v):
        return pad_t + plot_h * (1 - v / y_max)

    parts = [f'<svg viewBox="0 0 {width} {height}" role="img" aria-label="Quarterly trend" class="chart">']
    for tick in range(0, int(y_max) + 1, 10):  # gridlines
        parts.append(f'<line x1="{pad_l}" x2="{pad_l + plot_w}" y1="{y(tick):.1f}" y2="{y(tick):.1f}" class="grid"/>')
        parts.append(f'<text x="{pad_l - 6}" y="{y(tick) + 4:.1f}" class="tick" text-anchor="end">{tick}</text>')
    for i, q in enumerate(quarters):
        label = q.replace("2024", "") + (" (partial)" if national["partial"].iloc[i] else "")
        parts.append(f'<text x="{x(i):.1f}" y="{height - 10}" class="tick" text-anchor="middle">{label}</text>')
    ty = y(targets["nmr"])
    parts.append(f'<line x1="{pad_l}" x2="{pad_l + plot_w}" y1="{ty:.1f}" y2="{ty:.1f}" class="target"/>')
    parts.append(f'<text x="{pad_l + plot_w + 8}" y="{ty + 4:.1f}" class="label target-label">Target 12</text>')

    for col, css, name in [("nmr", "s1", "Neonatal deaths"), ("sbr", "s2", "Stillbirths")]:
        pts = [(x(i), y(v)) for i, v in enumerate(national[col])]
        parts.append(f'<polyline points="{" ".join(f"{a:.1f},{b:.1f}" for a, b in pts)}" class="line {css}"/>')
        for (px, py), partial in zip(pts, national["partial"]):
            hollow = " hollow" if partial else ""
            parts.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="4.5" class="{css}{hollow}" stroke="currentColor" stroke-width="2"/>')
        lx, ly = pts[-1]
        parts.append(f'<text x="{lx + 10:.1f}" y="{ly + 4:.1f}" class="label {css}">{name}</text>')
    parts.append("</svg>")
    return "".join(parts)


def main():
    frames = load_all()
    findings = run_checks(frames)
    m = compute_all(frames)

    national = m["national"]
    headline = national[national["quarter"] == m["quarter"]].iloc[0]
    previous = national[national["quarter"] < m["quarter"]].iloc[-1]

    env = Environment(loader=FileSystemLoader(ROOT / "templates"), autoescape=True)
    env.filters["n0"] = lambda v: f"{v:,.0f}"
    env.filters["n1"] = lambda v: f"{v:,.1f}"
    env.filters["signed"] = lambda v: "n/a" if v != v else f"{v:+.1f}%"  # v != v catches NaN

    context = {
        "generated": date.today().isoformat(),
        "quarter": m["quarter"],
        "headline": headline,
        "previous": previous,
        "national": national,
        "targets": m["targets"],
        "top": m["top_facilities"],
        "causes": m["causes"],
        "districts": m["districts"],
        "perf": m["performance"],
        "perf_counts": m["performance"]["band"].value_counts().to_dict(),
        "facility_count": len(frames["facilities"]),
        "trend_svg": trend_svg(national, m["targets"]),
        "findings": findings,
        "issue_count": sum(f.severity in (ERROR, WARNING) for f in findings),
        "ERROR": ERROR, "WARNING": WARNING, "PASS": PASS,
    }

    OUTPUT.mkdir(exist_ok=True)
    for template, out in [("bulletin.html.j2", "bulletin.html"), ("data_quality.html.j2", "data_quality_report.html")]:
        (OUTPUT / out).write_text(env.get_template(template).render(**context), encoding="utf-8")
        print(f"Wrote {OUTPUT / out}")


if __name__ == "__main__":
    main()
