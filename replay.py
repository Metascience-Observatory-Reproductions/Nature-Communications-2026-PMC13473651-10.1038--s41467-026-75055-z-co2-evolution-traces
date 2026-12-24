"""Replay the 0.025 mA/cm2 CO2 evolution-rate trace of Fig. S15b (Source Data, sheet "Figure S15",
column I, rows 4-1821) as a baseline curve plus NumPy legacy normal draws from seed 101.

    rate[i] = baseline(time[i]) + noise_scale * z[3062 + i]

z: np.random.seed(101), one random_sample(), then standard normal draws (NumPy's legacy
RandomState stream, unchanged across NumPy versions). The baseline is the fitted piecewise-cubic
curve in baseline_pieces.csv (written by fit_baseline.py); its constants and noise_scale are fitted
to the published values, the draws are not.

Writes compare.csv (published, generated, diff for every cell). Exits 1 if any cell differs from
the generated value by more than one unit of its last printed digit (the 5th decimal for the two
cells printed with 8 decimals), or if fewer cells than EXPECTED_EXACT equal the generated value at
the printed precision.
"""
import csv
import sys

import numpy as np

SEED, OFFSET = 101, 3062
EXPECTED_EXACT = 1765
RATE = "0.025 mA/cm2 CO2 Evolution Rate (nmol/s)"


def decimals(text):
    """Printed decimals. The column is written to 5 decimals with trailing zeros dropped
    (29.6937 is 29.69370), so fewer than 5 counts as 5; two cells below 0.001 carry 8."""
    return max(5, len(text.split(".")[1]) if "." in text else 0)


rows = list(csv.DictReader(open("figure_s15b_source_data.csv")))
rows = [r for r in rows if r[RATE] != ""]
pieces = list(csv.DictReader(open("baseline_pieces.csv")))
scale = float(pieces[0]["noise_scale"])

rs = np.random.RandomState(SEED)
rs.random_sample(1)
z = rs.standard_normal(OFFSET + len(rows))[OFFSET:]

out = []
exact = near = 0
fine = []
worst = 0.0
for i, r in enumerate(rows):
    row = int(r["sheet_row"])
    p = next(p for p in pieces if int(p["first_sheet_row"]) <= row <= int(p["last_sheet_row"]))
    u = (float(r["0.025 mA/cm2 Time (s)"]) - float(p["t_start_s"])) / 1000.0
    base = float(p["c0"]) + float(p["c1"]) * u + float(p["c2"]) * u ** 2 + float(p["c3"]) * u ** 3
    gen = base + scale * z[i]
    pub = float(r[RATE])
    d = decimals(r[RATE])
    if round(gen, d) == pub:
        exact += 1
    elif d > 5 and round(gen, 5) == round(pub, 5):
        fine.append(row)          # printed with more decimals than the column's 5
    elif abs(round(gen, d) - pub) <= 1.0001 * 10.0 ** -d:
        near += 1
    worst = max(worst, abs(pub - gen) / 10.0 ** -min(d, 5))
    diff = pub - gen
    out.append([row, r["0.025 mA/cm2 Time (s)"], OFFSET + i, r[RATE], repr(gen), "0" if diff == 0 else f"{diff:.2e}"])

with open("compare.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["sheet_row", "time_s", "draw", "published", "generated", "diff"])
    w.writerows(out)

n = len(rows)
print(f"Fig. S15b, 0.025 mA/cm2 trace: {n} cells, sheet rows {rows[0]['sheet_row']}-{rows[-1]['sheet_row']}")
print(f"noise: NumPy RandomState({SEED}), one random_sample(), normal draws {OFFSET}-{OFFSET + n - 1}, scale {scale:.7f}")
print(f"baseline: {len(pieces)} fitted cubic pieces (baseline_pieces.csv)")
print(f"largest |published - generated| = {worst:.2f} units of the 5th decimal")
print(f"{len(fine)} cells printed with 8 decimals (sheet rows {', '.join(map(str, fine))}) equal the generated value at 5 decimals only")
print(f"{n - exact - near - len(fine)} cells differ by more than one unit of the last printed digit")
print(f"{exact} of {n} cells reproduced at the printed precision; {near} more within one unit of the last digit.")
sys.exit(0 if (exact >= EXPECTED_EXACT and exact + near + len(fine) == n) else 1)
