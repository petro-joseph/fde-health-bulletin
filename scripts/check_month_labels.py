"""Evidence for D-01: are the month labels in the export wrong, and would it matter?

Run:  python scripts/check_month_labels.py
"""
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

import load
import metrics

frames = load.load_all()
clinical = frames["clinical_neonatal"]
n = len(frames["facilities"])
labels = [str(clinical["reporting_month"].iloc[i * n]) for i in range(12)]
stepped = [f"{pd.Timestamp('2024-01-01') + pd.Timedelta(days=30 * i):%Y-%m}" for i in range(12)]
print("Labels in file order:      ", labels)
print("1 January + 30-day steps:  ", stepped)
print("Identical:                 ", labels == stepped)

# What if the 12 blocks are really January to December, in order?
relabelled = {name: df.copy() for name, df in frames.items()}
relabelled["clinical_neonatal"]["reporting_month"] = pd.PeriodIndex(
    [f"2024-{i + 1:02d}" for i in range(12) for _ in range(n)], freq="M")

columns = ["quarter", "months_reported", "total_deliveries", "nmr", "sbr"]
top = {}
for name, data in [("As labelled (used in the bulletin)", frames), ("If relabelled January-December", relabelled)]:
    print(f"\n{name}\n{metrics.compute_all(data)['national'][columns].round(1).to_string(index=False)}")
    top[name] = set(metrics.top_facilities(metrics.prepare(data), "2024Q3")["facility_name"])
a, b = top.values()
print(f"\nQ3 top 10: {len(a & b)} of 10 facilities are the same either way.")
