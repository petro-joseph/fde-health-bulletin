"""Core rules and formulas, checked on tiny made-up tables with known answers.

Run:  python -m pytest
No Sand data is needed, so these run from a fresh clone.
"""
import sys
from pathlib import Path

import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

import load
import metrics
import validate


def monthly(rows):
    """Small clinical table from (facility, month, deliveries, live births, stillbirths)."""
    df = pd.DataFrame(rows, columns=["facility_id", "reporting_month", "total_deliveries", "live_births", "stillbirths"])
    df["reporting_month"] = pd.PeriodIndex(df["reporting_month"], freq="M")
    df["source_row"] = range(2, len(df) + 2)
    return df


def test_none_is_kept_as_a_real_answer(tmp_path):
    (tmp_path / "x.csv").write_text("facility_id,night_shift_coverage\nA,None\nB,\n")
    col = load._read("x", tmp_path)["night_shift_coverage"]
    assert col[0] == "None"      # the word "None" is an answer
    assert pd.isna(col[1])       # an empty cell is missing


def test_percent_text_becomes_a_number():
    assert load._percent_to_number(pd.Series(["63%"]))[0] == 63


def test_duplicate_month_is_flagged_and_first_row_kept():
    df = monthly([("A", "2024-01", 100, 98, 2), ("A", "2024-01", 120, 117, 3)])
    finding = validate.check_duplicate_months(df)
    assert (finding.severity, finding.count) == (validate.ERROR, 1)
    assert validate.deduplicate(df)["total_deliveries"].tolist() == [100]


def test_missing_month_is_flagged():
    df = monthly([("A", f"2024-{m:02d}", 10, 10, 0) for m in range(1, 13) if m != 2])
    assert validate.check_missing_months(df).examples == ["2024-02"]


def test_unbalanced_births_fail():
    df = monthly([("A", "2024-01", 100, 98, 2), ("B", "2024-01", 100, 90, 2)])
    finding = validate.check_births_balance(df)
    assert (finding.severity, finding.count) == (validate.ERROR, 1)


def test_rate_formulas():
    totals = {col: [0] for col in metrics.SUM_COLUMNS}
    totals |= {"neonatal_deaths_0_7d": [3], "neonatal_deaths_8_28d": [2], "live_births": [1000],
               "stillbirths": [10], "total_deliveries": [1010]}
    out = metrics._add_rates(pd.DataFrame(totals)).iloc[0]
    assert out["nmr"] == pytest.approx(5.0)                 # 5 deaths per 1,000 live births
    assert out["sbr"] == pytest.approx(1000 * 10 / 1010)    # per 1,000 total births
