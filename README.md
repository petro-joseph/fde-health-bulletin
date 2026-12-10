# FDE Health Bulletin

A prototype that automates a Ministry of Health "Quarterly Health Bulletin" from DHIS2-style monthly facility data.

It replaces a manual process that takes about 40 hours a month (Excel exports and hand-built tables) with one command. The command:
1. validates the data;
2. calculates the bulletin metrics;
3. renders an HTML bulletin and a data-quality report.

> Status: work in progress.

## Data
The sample data was provided privately for this exercise, so it is **not** included in this repository. Place the five CSV files in `data/`. See [data/README.md](data/README.md) for the expected files.

## Run
```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python src/build.py
```
The command writes its output to `output/`.

## Layout
| Path | Purpose |
|---|---|
| `src/load.py` | Read the CSVs with correct types |
| `src/validate.py` | Data-quality checks |
| `src/metrics.py` | Bulletin metrics per quarter |
| `src/build.py` | Render the bulletin and the report |
| `templates/` | HTML templates |
| `output/` | Generated bulletin and data-quality report |
| `docs/` | Scoping, design, hardening and handover notes |
