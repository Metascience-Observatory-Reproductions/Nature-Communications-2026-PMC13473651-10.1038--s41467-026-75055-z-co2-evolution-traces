"""Fit the smooth baseline under the 0.025 mA/cm2 CO2 trace of Fig. S15b.

The published column (sheet "Figure S15", column I) is treated as

    rate[i] = baseline(time[i]) + NOISE_SCALE * z[3062 + i]

where z are NumPy legacy normal draws after np.random.seed(101) and one random_sample(). The noise
term is fixed by the generator. The baseline is not: its formula was not recovered, so this script
describes it by least squares as a curve made of cubic pieces in time (one piece per stretch between
the slope changes listed in PIECE_START_ROWS). The noise scale is fitted at the same time.

Writes baseline_pieces.csv (one row per piece), which replay.py reads. Needs only NumPy.
Every constant in the file is fitted to the published values: see README, "Finding".
"""
import csv

import numpy as np

SEED, OFFSET = 101, 3062
# Sheet rows where a new piece starts. The first 22 (marked K) are where the slope of
# (published - noise) changes abruptly; the other 7 (marked E) were added where one cubic
# piece did not describe the stretch to the printed precision.
PIECE_START_ROWS = [4,      # K first row
                    167,    # E
                    206, 236, 266, 289, 313, 361, 415, 498,   # K
                    504,    # E (time column skips one step between rows 503 and 504)
                    557, 563, 610, 688, 718,                  # K
                    799,    # E (time column skips one step between rows 798 and 799)
                    824, 985, 1003, 1110,                     # K
                    1230,   # E
                    1402,   # K
                    1406,   # E
                    1420,   # K
                    1523,   # E
                    1659,   # K
                    1682,   # E
                    1807]   # K


def load():
    rows = list(csv.DictReader(open("figure_s15b_source_data.csv")))
    sheet_row = np.array([int(r["sheet_row"]) for r in rows])
    t = np.array([float(r["0.025 mA/cm2 Time (s)"]) for r in rows])
    v = np.array([float(r["0.025 mA/cm2 CO2 Evolution Rate (nmol/s)"]) for r in rows])
    return sheet_row, t, v


def draws(n):
    rs = np.random.RandomState(SEED)
    rs.random_sample(1)
    return rs.standard_normal(OFFSET + n)[OFFSET:]


def main():
    sheet_row, t, v = load()
    n = len(v)
    z = draws(n)
    starts = np.searchsorted(sheet_row, PIECE_START_ROWS)
    piece = np.searchsorted(starts, np.arange(n), side="right") - 1
    cols = []
    for j, s0 in enumerate(starts):
        u = (t - t[s0]) / 1000.0
        on = (piece == j).astype(float)
        cols += [on, on * u, on * u ** 2, on * u ** 3]
    cols.append(z)
    A = np.stack(cols, axis=1)
    p, *_ = np.linalg.lstsq(A, v, rcond=None)
    scale = p[-1]
    ends = list(starts[1:] - 1) + [n - 1]
    with open("baseline_pieces.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["first_sheet_row", "last_sheet_row", "t_start_s", "c0", "c1", "c2", "c3", "noise_scale"])
        for j, s0 in enumerate(starts):
            w.writerow([int(sheet_row[s0]), int(sheet_row[ends[j]]), repr(float(t[s0]))] + [repr(float(c)) for c in p[4 * j:4 * j + 4]]
                       + [repr(float(scale))])
    resid = v - A @ p
    print(f"{len(starts)} cubic pieces, {4 * len(starts)} baseline constants; noise scale {scale:.10f}")
    print(f"largest |published - fitted| = {np.abs(resid).max():.2e} nmol/s")
    print("wrote baseline_pieces.csv")


if __name__ == "__main__":
    main()
