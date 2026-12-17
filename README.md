# FDE Health Bulletin

A prototype that automates a Ministry of Health **Quarterly Health Bulletin** from DHIS2-style monthly facility data.

**What it replaces:** about 40 hours a month of manual work (Excel exports, then hand-built tables).

**What one command does:**
1. **validates** the data (10 checks);
2. **calculates** the bulletin metrics;
3. **renders** an HTML bulletin and a data-quality report.

| Output | What it shows |
|---|---|
| [`output/bulletin.html`](output/bulletin.html) | Key figures, quarterly trend vs targets, top 10 facilities, causes of neonatal death, reporting performance, district overview, data quality |
| [`output/data_quality_report.html`](output/data_quality_report.html) | Every check, with the result, count, action and examples |

## Quick start

Requires Python 3.10+.

```bash
git clone https://github.com/petro-joseph/fde-health-bulletin.git
cd fde-health-bulletin
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
# put the 5 CSV files in data/ (see data/README.md)
python src/build.py
```

Then open `output/bulletin.html` in a browser.

To run each step on its own:

```bash
python src/load.py       # row counts per file
python src/validate.py   # data-quality findings in the terminal
python src/metrics.py    # metric tables in the terminal
```

To run the tests (no data files needed):

```bash
pip install pytest
python -m pytest
```

## Data

The sample data was provided privately for this exercise, so it is **not** in this public repository. This is a deliberate data-protection choice. Place the five CSV files in `data/`; see [data/README.md](data/README.md).

The committed `output/` files contain calculated results (including some facility-level totals), not the source files.

## How it works

```mermaid
flowchart LR
    A["DHIS2 CSV exports"] --> B["load.py"] --> C["validate.py"]
    C --> R["Data-quality report"]
    C --> D["metrics.py"] --> E["build.py"] --> F["Quarterly Bulletin"]
```

| File | Role |
|---|---|
| `src/load.py` | Reads the CSVs once, with correct types ("63%" → 63, "Never" → empty date, "None" kept as a real answer) |
| `src/validate.py` | 10 data-quality checks; keeps one row per facility and month label, using a documented rule (D-01) |
| `src/metrics.py` | National quarterly summary, rates vs targets, top facilities, causes of death, performance, districts |
| `src/build.py` | Renders the HTML outputs from `templates/` |

## Key findings in the sample data

- **Month labels look wrong:** January and March appear twice with different values; February and December never appear. The pattern matches a 30-day date step, so all 12 months are probably there but mislabelled. The bulletin uses the labels as given until this is confirmed. Mortality rates hold either way, but the top 10 is provisional. See D-01 and `scripts/check_month_labels.py`.
- **Mortality:** neonatal mortality is about **50 per 1,000** live births (target ≤12), and stillbirths about **28 per 1,000** (target ≤12). Both are flat across 2024.
- **Reporting:** **77 of 117** facilities report below 80% completeness.
- **Facility metadata:**
  - facility tiers conflict with facility names for 28 facilities;
  - GPS coordinates for 70 facilities don't match their province.

## Documentation

| Document | Contents |
|---|---|
| [docs/1-scoping.md](docs/1-scoping.md) | Discovery process and problem selection |
| [docs/2-design.md](docs/2-design.md) | Architecture, Sand products, build vs buy |
| [docs/3-implementation-notes.md](docs/3-implementation-notes.md) | Shortcuts, week-3 demo, lessons |
| [docs/4-hardening.md](docs/4-hardening.md) | Top 5 production fixes |
| [docs/5-handover.md](docs/5-handover.md) | Documentation, training, exit criteria |
| [docs/6-decisions.md](docs/6-decisions.md) | Every method decision and why |

This is a prototype: it proves the method, not production quality. See `docs/4-hardening.md`.
