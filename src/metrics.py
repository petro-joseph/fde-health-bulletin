"""Bulletin metrics, calculated per quarter from clean (deduplicated) data.

Metrics:
  1. National summary per quarter: deliveries, neonatal mortality rate, stillbirth rate
  2. Top 10 facilities by patient volume (deliveries)
  3. Facility performance: reporting completeness
  4. Quarter-on-quarter trends
  5. District rollup
"""
import pandas as pd

from load import load_all
from validate import deduplicate

# Global targets used as reference lines in the bulletin (D-09).
TARGETS = {
    "nmr": 12,  # SDG 3.2: neonatal mortality <= 12 per 1,000 live births by 2030
    "sbr": 12,  # Every Newborn Action Plan (global target): stillbirths <= 12 per 1,000 total births by 2030
}

# D-08: performance = reporting completeness only. 80% is a common target for reporting completeness (assumption).
COMPLETENESS_BANDS = [(90, "Good"), (80, "Fair"), (0, "Needs attention")]

DEATH_CAUSES = {
    "death_birth_asphyxia": "Birth asphyxia",
    "death_prematurity": "Prematurity",
    "death_sepsis": "Sepsis",
    "death_congenital": "Congenital",
    "death_other": "Other",
}


def _add_rates(df: pd.DataFrame) -> pd.DataFrame:
    """Add rates to any table that has the summed count columns. Rates, not totals, are
    comparable across quarters of different length (D-05)."""
    df = df.copy()
    df["neonatal_deaths"] = df["neonatal_deaths_0_7d"] + df["neonatal_deaths_8_28d"]
    # D-09: NMR uses live births as denominator; SBR uses total births (= deliveries here,
    # because deliveries = live births + stillbirths, checked in validate.py).
    df["nmr"] = 1000 * df["neonatal_deaths"] / df["live_births"]
    df["sbr"] = 1000 * df["stillbirths"] / df["total_deliveries"]
    df["preterm_pct"] = 100 * (df["preterm_births_28_32w"] + df["preterm_births_32_37w"]) / df["live_births"]
    df["low_birth_weight_pct"] = 100 * df["birth_weight_less_2500g"] / df["live_births"]
    return df


SUM_COLUMNS = [
    "total_deliveries", "live_births", "neonatal_deaths_0_7d", "neonatal_deaths_8_28d", "stillbirths",
    "preterm_births_28_32w", "preterm_births_32_37w", "birth_weight_less_2500g", *DEATH_CAUSES,
]


def prepare(frames: dict) -> pd.DataFrame:
    """Clean monthly rows joined to facility details, with a quarter label."""
    clinical = deduplicate(frames["clinical_neonatal"])
    clinical["quarter"] = clinical["reporting_month"].dt.asfreq("Q").astype(str)  # e.g. "2024Q1"
    facilities = frames["facilities"][["facility_id", "facility_name", "district", "province", "tier_level"]]
    return clinical.merge(facilities, on="facility_id", how="left")


def national_by_quarter(monthly: pd.DataFrame) -> pd.DataFrame:
    q = monthly.groupby("quarter")[SUM_COLUMNS].sum()
    q["months_reported"] = monthly.groupby("quarter")["reporting_month"].nunique()
    q["partial"] = q["months_reported"] < 3  # D-05
    # Deliveries per month, so a 2-month quarter can still be compared with a 3-month one.
    q["deliveries_per_month"] = q["total_deliveries"] / q["months_reported"]
    q = _add_rates(q)
    # Quarter-on-quarter change (metric 4)
    for col in ["nmr", "sbr", "deliveries_per_month"]:
        q[f"{col}_change_pct"] = 100 * q[col].pct_change()
    return q.reset_index()


def latest_complete_quarter(national: pd.DataFrame) -> str:
    """D-10: headline tables use the latest *complete* quarter, so rankings are fair."""
    return national.loc[~national["partial"], "quarter"].max()


def top_facilities(monthly: pd.DataFrame, quarter: str, n: int = 10) -> pd.DataFrame:
    """D-11: 'patient volume' = deliveries. It is the only volume measure in this export
    (no outpatient or ANC counts)."""
    q = monthly[monthly["quarter"] == quarter]
    by_fac = q.groupby(["facility_id", "facility_name", "district", "tier_level"])[SUM_COLUMNS].sum()
    by_fac = _add_rates(by_fac).reset_index()
    return by_fac.nlargest(n, "total_deliveries")[
        ["facility_name", "district", "tier_level", "total_deliveries", "live_births", "nmr", "sbr"]
    ]


def facility_performance(frames: dict) -> pd.DataFrame:
    """D-08: completeness only. The export has one completeness value per facility (not per
    quarter), and no timeliness field, so timeliness is reported as 'not available'."""
    gov = frames["governance"][["facility_id", "hmis_reporting_completeness"]]
    fac = frames["facilities"][["facility_id", "facility_name", "district", "tier_level"]]
    perf = fac.merge(gov, on="facility_id")

    def band(value):
        return next(label for floor, label in COMPLETENESS_BANDS if value >= floor)

    perf["band"] = perf["hmis_reporting_completeness"].apply(band)
    return perf.sort_values("hmis_reporting_completeness")


def causes_of_death(monthly: pd.DataFrame, quarter: str) -> pd.DataFrame:
    q = monthly[monthly["quarter"] == quarter][list(DEATH_CAUSES)].sum()
    out = q.rename(DEATH_CAUSES).rename_axis("cause").reset_index(name="deaths")
    out["share_pct"] = 100 * out["deaths"] / out["deaths"].sum()
    return out.sort_values("deaths", ascending=False)


def district_rollup(monthly: pd.DataFrame, quarter: str, frames: dict) -> pd.DataFrame:
    q = monthly[monthly["quarter"] == quarter]
    d = _add_rates(q.groupby(["province", "district"])[SUM_COLUMNS].sum())
    completeness = (
        frames["facilities"][["facility_id", "district"]]
        .merge(frames["governance"][["facility_id", "hmis_reporting_completeness"]], on="facility_id")
        .groupby("district")["hmis_reporting_completeness"].mean()
    )
    d = d.reset_index().merge(completeness.rename("avg_completeness").reset_index(), on="district")
    return d[["province", "district", "total_deliveries", "nmr", "sbr", "avg_completeness"]].sort_values(
        "nmr", ascending=False
    )


def compute_all(frames: dict | None = None) -> dict:
    frames = frames or load_all()
    monthly = prepare(frames)
    national = national_by_quarter(monthly)
    quarter = latest_complete_quarter(national)
    return {
        "quarter": quarter,
        "national": national,
        "top_facilities": top_facilities(monthly, quarter),
        "performance": facility_performance(frames),
        "causes": causes_of_death(monthly, quarter),
        "districts": district_rollup(monthly, quarter, frames),
        "targets": TARGETS,
    }


if __name__ == "__main__":
    pd.set_option("display.width", 160, "display.precision", 1)
    m = compute_all()
    print("Headline quarter:", m["quarter"])
    print(m["national"][["quarter", "months_reported", "partial", "total_deliveries", "deliveries_per_month",
                         "nmr", "sbr", "nmr_change_pct"]].to_string(index=False))
    print("\nTop 10 facilities:\n", m["top_facilities"].to_string(index=False))
    print("\nCauses of death:\n", m["causes"].to_string(index=False))
    print("\nPerformance bands:", m["performance"]["band"].value_counts().to_dict())
    print("\nWorst 5 districts by NMR:\n", m["districts"].head().to_string(index=False))
