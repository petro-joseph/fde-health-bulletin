"""Load the five DHIS2-style CSV exports with the correct types.

The point of this module: every other step works on clean, typed data, so
type problems are fixed once, here, and not in every calculation.
"""
from pathlib import Path

import pandas as pd

DATA_DIR = Path(__file__).resolve().parent.parent / "data"

FILES = ["facilities", "clinical_neonatal", "governance", "operations", "healthcare_workers"]

# Columns stored as text like "63%". Converted to numbers (63.0). See D-03.
PERCENT_COLUMNS = {
    "governance": [
        "death_audits_conducted_pct",
        "staff_trained_on_protocol_pct",
        "hmis_reporting_completeness",
        "bag_mask_ventilation_competency",
        "thermal_care_protocol_compliance",
        "infection_prevention_score",
    ],
    "operations": ["referral_feedback_rate"],
}

# Columns holding "YYYY-MM" or the word "Never". "Never" becomes empty (NaT). See D-03.
MONTH_COLUMNS = {
    "governance": ["protocol_last_updated"],
    "healthcare_workers": ["last_neonatal_training_date"],
}


def _read(name: str, data_dir: Path) -> pd.DataFrame:
    path = data_dir / f"{name}.csv"
    if not path.exists():
        raise FileNotFoundError(f"Missing {path}. See data/README.md for the expected files.")
    # D-02: keep_default_na=False. By default pandas turns the text "None" into a
    # missing value. In healthcare_workers.night_shift_coverage, "None" is a real
    # answer (no night-shift coverage), so we must keep it. Only truly empty
    # cells are treated as missing.
    return pd.read_csv(path, keep_default_na=False, na_values=[""])


def _percent_to_number(series: pd.Series) -> pd.Series:
    return pd.to_numeric(series.astype(str).str.rstrip("%"), errors="coerce")


def _month_or_never(series: pd.Series) -> pd.Series:
    return pd.to_datetime(series.replace("Never", None), format="%Y-%m", errors="coerce")


def load_all(data_dir: Path = DATA_DIR) -> dict[str, pd.DataFrame]:
    """Return {file name: typed DataFrame} for all five files. No rows are removed here."""
    frames = {name: _read(name, data_dir) for name in FILES}

    for name, cols in PERCENT_COLUMNS.items():
        for col in cols:
            frames[name][col] = _percent_to_number(frames[name][col])

    for name, cols in MONTH_COLUMNS.items():
        for col in cols:
            frames[name][col] = _month_or_never(frames[name][col])

    # Reporting month as a proper monthly period, so we can group into quarters later.
    clinical = frames["clinical_neonatal"]
    clinical["reporting_month"] = pd.PeriodIndex(clinical["reporting_month"], freq="M")
    # Keep the original file order. We need it to explain which duplicate row was kept (D-01).
    clinical["source_row"] = range(2, len(clinical) + 2)  # +2: header is row 1 in the CSV

    return frames


if __name__ == "__main__":
    for name, df in load_all().items():
        print(f"{name:20s} {df.shape[0]:5d} rows  {df.shape[1]:3d} columns")
