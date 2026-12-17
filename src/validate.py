"""Data-quality checks, run before any bulletin metric is calculated.

Each check returns a Finding. Findings go into the data-quality report, so the
Ministry sees *why* a number might be wrong, not only the number.
We flag problems; we never silently change source records (see D-01, D-04).
"""
from dataclasses import dataclass, field
from math import asin, cos, radians, sin, sqrt

import pandas as pd

from load import load_all

# Severity levels
ERROR = "error"      # affects bulletin numbers; must be resolved with the data owner
WARNING = "warning"  # wrong metadata or suspicious values; numbers still usable
PASS = "pass"


@dataclass
class Finding:
    check: str
    severity: str
    count: int
    detail: str
    action: str
    examples: list = field(default_factory=list)


# ---------------------------------------------------------------- clinical data

def check_duplicate_months(clinical: pd.DataFrame) -> Finding:
    keys = ["facility_id", "reporting_month"]
    dupes = clinical[clinical.duplicated(keys, keep=False)]
    groups = dupes.groupby(keys).size()
    if groups.empty:
        return Finding("Repeated month labels", PASS, 0, "Each facility reports once per month.", "")
    months = sorted({str(m) for _, m in groups.index})
    conflicting = (dupes.drop(columns="source_row").groupby(keys).nunique() > 1).any(axis=1).sum()
    return Finding(
        "Repeated month labels",
        ERROR,
        int(len(groups)),
        f"{len(groups)} facility-months appear twice (months: {', '.join(months)}); "
        f"{conflicting} of them have different values in each copy.",
        "Kept the first row for each facility-month (D-01). Confirm with the DHIS2 administrator "
        "whether the months are mislabelled: the labels match a 30-day date step in the export.",
        [f"{f} {m}" for f, m in groups.index[:5]],
    )


def check_missing_months(clinical: pd.DataFrame) -> Finding:
    year = clinical["reporting_month"].dt.year.max()
    expected = pd.period_range(f"{year}-01", f"{year}-12", freq="M")
    present = set(clinical["reporting_month"].unique())
    missing = [str(m) for m in expected if m not in present]
    if not missing:
        return Finding("Months with no rows", PASS, 0, f"All 12 months of {year} present.", "")
    return Finding(
        "Months with no rows",
        ERROR,
        len(missing),
        f"No rows are labelled: {', '.join(missing)}.",
        "Probably mislabelled rather than missing (D-01). Until confirmed, Q1 and Q4 are marked 'partial' (D-05).",
        missing,
    )


def check_births_balance(clinical: pd.DataFrame) -> Finding:
    bad = clinical[clinical["total_deliveries"] != clinical["live_births"] + clinical["stillbirths"]]
    return _rule("Deliveries = live births + stillbirths", bad, ERROR,
                 "Return rows to the facility for correction.")


def check_cause_of_death_sum(clinical: pd.DataFrame) -> Finding:
    causes = ["death_birth_asphyxia", "death_prematurity", "death_sepsis", "death_congenital", "death_other"]
    total = clinical["neonatal_deaths_0_7d"] + clinical["neonatal_deaths_8_28d"]
    bad = clinical[clinical[causes].sum(axis=1) != total]
    return _rule("Deaths by cause add up to total neonatal deaths", bad, ERROR,
                 "Return rows to the facility for correction.")


def check_no_negatives(clinical: pd.DataFrame) -> Finding:
    numeric = clinical.select_dtypes("number").drop(columns="source_row")
    bad = clinical[(numeric < 0).any(axis=1)]
    return _rule("No negative counts", bad, ERROR, "Return rows to the facility for correction.")


def check_deaths_not_above_births(clinical: pd.DataFrame) -> Finding:
    deaths = clinical["neonatal_deaths_0_7d"] + clinical["neonatal_deaths_8_28d"]
    bad = clinical[deaths > clinical["live_births"]]
    return _rule("Neonatal deaths not greater than live births", bad, ERROR,
                 "Return rows to the facility for correction.")


def _rule(name: str, bad: pd.DataFrame, severity: str, action: str) -> Finding:
    if bad.empty:
        return Finding(name, PASS, 0, "All rows pass.", "")
    examples = [f"{r.facility_id} {r.reporting_month}" for r in bad.head(5).itertuples()]
    return Finding(name, severity, len(bad), f"{len(bad)} rows fail.", action, examples)


# ---------------------------------------------------------------- facility master list

def check_facility_ids(facilities: pd.DataFrame, clinical: pd.DataFrame) -> Finding:
    unknown = set(clinical["facility_id"]) - set(facilities["facility_id"])
    silent = set(facilities["facility_id"]) - set(clinical["facility_id"])
    if not unknown and not silent:
        return Finding("Facility IDs match the master list", PASS, 0,
                       "Every reporting facility is in the master list, and every listed facility reports.", "")
    return Finding("Facility IDs match the master list", ERROR, len(unknown) + len(silent),
                   f"{len(unknown)} reporting IDs not in master list; {len(silent)} listed facilities never report.",
                   "Reconcile with the master facility list owner.", sorted(unknown | silent)[:5])


def check_tier_vs_name(facilities: pd.DataFrame) -> Finding:
    """The facility type in the name should agree with the recorded tier, in both directions."""
    name = facilities["facility_name"]
    tier = facilities["tier_level"]
    hospital_as_hc = name.str.contains("Hospital") & (tier == "Health Center")
    hc_as_high_tier = name.str.contains("Health Center") & tier.isin(["Referral", "Provincial"])
    bad = facilities[hospital_as_hc | hc_as_high_tier]
    if bad.empty:
        return Finding("Facility name matches tier", PASS, 0, "No conflicts.", "")
    return Finding(
        "Facility name matches tier",
        WARNING,
        len(bad),
        f"{int(hospital_as_hc.sum())} facilities are named 'Hospital' but have tier 'Health Center'; "
        f"{int(hc_as_high_tier.sum())} are named 'Health Center' but have tier 'Provincial' or 'Referral'.",
        "Tier is used as recorded (D-06). Confirm the correct tier with the master facility list owner.",
        (bad["facility_name"] + " (" + bad["tier_level"] + ")").head(5).tolist(),
    )


# Approximate centre of each province (seat of the provincial capital). Assumption, see D-07.
PROVINCE_CENTRES = {
    "Kigali City": (-1.95, 30.06),
    "Southern": (-2.35, 29.74),   # Nyanza
    "Western": (-2.06, 29.35),    # Karongi
    "Northern": (-1.50, 29.63),   # Musanze
    "Eastern": (-1.95, 30.43),    # Rwamagana
}
MAX_KM_FROM_CENTRE = 80


def _km(lat1, lon1, lat2, lon2) -> float:
    """Great-circle distance in km (haversine)."""
    lat1, lon1, lat2, lon2 = map(radians, (lat1, lon1, lat2, lon2))
    a = sin((lat2 - lat1) / 2) ** 2 + cos(lat1) * cos(lat2) * sin((lon2 - lon1) / 2) ** 2
    return 2 * 6371 * asin(sqrt(a))


def check_gps_matches_province(facilities: pd.DataFrame) -> Finding:
    def distance(row):
        centre = PROVINCE_CENTRES.get(row["province"])
        return _km(row["gps_lat"], row["gps_lon"], *centre) if centre else float("nan")

    km = facilities.apply(distance, axis=1)
    bad = facilities[km > MAX_KM_FROM_CENTRE]
    if bad.empty:
        return Finding("GPS location inside its province", PASS, 0, "All facilities plausible.", "")
    return Finding(
        "GPS location inside its province",
        WARNING,
        len(bad),
        f"{len(bad)} of {len(facilities)} facilities are more than {MAX_KM_FROM_CENTRE} km from the centre "
        "of their recorded province.",
        "Not used for maps until verified (D-07). Re-collect coordinates during supervision visits.",
        bad["facility_id"].head(5).tolist(),
    )


def check_percent_ranges(frames: dict) -> Finding:
    from load import PERCENT_COLUMNS
    problems = []
    for name, cols in PERCENT_COLUMNS.items():
        for col in cols:
            s = frames[name][col]
            n = int(((s < 0) | (s > 100) | s.isna()).sum())
            if n:
                problems.append(f"{name}.{col}: {n}")
    if not problems:
        return Finding("Percentages between 0 and 100", PASS, 0, "All percentage fields valid.", "")
    return Finding("Percentages between 0 and 100", ERROR, len(problems), "; ".join(problems),
                   "Check the source form.")


# ---------------------------------------------------------------- run everything

def run_checks(frames: dict) -> list[Finding]:
    clinical, facilities = frames["clinical_neonatal"], frames["facilities"]
    return [
        check_duplicate_months(clinical),
        check_missing_months(clinical),
        check_births_balance(clinical),
        check_cause_of_death_sum(clinical),
        check_no_negatives(clinical),
        check_deaths_not_above_births(clinical),
        check_facility_ids(facilities, clinical),
        check_tier_vs_name(facilities),
        check_gps_matches_province(facilities),
        check_percent_ranges(frames),
    ]


def deduplicate(clinical: pd.DataFrame) -> pd.DataFrame:
    """D-01: keep the first row for each facility-month, in file order.

    We do not guess that the second copy is a different month. Guessing would put
    numbers in the bulletin that nobody can trace back to a confirmed source.
    """
    return clinical.sort_values("source_row").drop_duplicates(["facility_id", "reporting_month"], keep="first")


if __name__ == "__main__":
    for f in run_checks(load_all()):
        print(f"[{f.severity.upper():7s}] {f.check}: {f.detail}")
        if f.action:
            print(f"          -> {f.action}")
