"""Supporting observations for the Fig. S15b (and Fig. S14d) CO2 traces. NumPy only.

Run after replay.py (observation 3 reads baseline_pieces.csv) and make_overlays.py (observation
10 reads figure_comparison.csv).
"""
import csv

import numpy as np

from fit_baseline import PIECE_START_ROWS, load

LI2CO3 = 73.89          # g/mol
n_obs = 0


def obs(text):
    global n_obs
    n_obs += 1
    print(f"{n_obs}. {text}")


def normals(seed, skip_uniform, n):
    rs = np.random.RandomState(seed)
    if skip_uniform:
        rs.random_sample(1)
    return rs.standard_normal(n)


def rough(x):
    """median |second difference|: a smooth curve gives values near the rounding step"""
    return float(np.median(np.abs(np.diff(x, 2))))


def scale_fit(v, z):
    """noise scale from second differences, ignoring the few kinks (robust, 4 passes)"""
    a, b = np.diff(v, 2), np.diff(z, 2)
    keep = np.ones(len(a), bool)
    for _ in range(4):
        s = np.sum(a[keep] * b[keep]) / np.sum(b[keep] ** 2)
        e = np.abs(a - s * b)
        keep = e < 5 * np.median(e)
    return float(s)


def trapz(y, x):
    return float(np.sum((y[1:] + y[:-1]) / 2 * np.diff(x)))


def decimals(x):
    """5 decimals, trailing zeros dropped in the sheet; two cells below 0.001 carry 8"""
    t = repr(float(x))
    return max(5, len(t.split(".")[1]) if "." in t else 0)


def fit_count(t, v, noise, starts):
    """least-squares piecewise-cubic baseline (+ noise column if given): exact cells, largest error"""
    n = len(v)
    piece = np.searchsorted(starts, np.arange(n), side="right") - 1
    cols = []
    for j, s0 in enumerate(starts):
        u = (t - t[s0]) / 1000.0
        on = (piece == j).astype(float)
        cols += [on, on * u, on * u ** 2, on * u ** 3]
    if noise is not None:
        cols.append(noise)
    A = np.stack(cols, axis=1)
    p, *_ = np.linalg.lstsq(A, v, rcond=None)
    g = A @ p
    exact = sum(round(g[i], decimals(v[i])) == v[i] for i in range(n))
    return exact, float(np.abs(v - g).max())


row, t, v = load()
n = len(v)
z_all = normals(101, True, 10000)
z = z_all[3062:3062 + n]
s = scale_fit(v, z)

# 1. alignment
r0, r1, rm, rp = rough(v), rough(v - s * z), rough(v - s * z_all[3061:3061 + n]), rough(v - s * z_all[3063:3063 + n])
obs(f"Fig. S15b 0.025 mA/cm2 trace ({n} cells): median |second difference| is {r0:.3f} nmol/s as published, "
    f"{r1:.6f} after subtracting {s:.7f} x NumPy seed-101 normal draws 3062-{3062 + n - 1} (sheet row 4 = draw 3062), "
    f"and {rm:.3f} / {rp:.3f} with the draws shifted by -1 / +1. Only this alignment leaves a smooth curve.")

# 2. constant scale along the trace
a, b = np.diff(v, 2), np.diff(z, 2)
loc = []
for i in range(0, len(a) - 30, 30):
    aa, bb = a[i:i + 30], b[i:i + 30]
    keep = np.abs(aa - s * bb) < 2e-4
    if keep.sum() >= 20:
        loc.append(np.sum(aa[keep] * bb[keep]) / np.sum(bb[keep] ** 2))
obs(f"The noise scale fitted in {len(loc)} separate 30-row windows ranges {min(loc):.6f}-{max(loc):.6f} "
    f"(whole trace {s:.7f}): the same scale from the baseline (about 0 nmol/s) through the peak (about 48 nmol/s).")

# 3. kinks
base = v - s * z
slope = np.diff(base) / np.diff(t)
kinks = np.where(np.abs(np.diff(slope)) > 8e-6)[0]
groups = np.split(kinks, np.where(np.diff(kinks) > 1)[0] + 1)
obs(f"After the noise is subtracted, the curve's slope changes abruptly at {len(groups)} places "
    f"(between sheet rows {', '.join(f"{int(g[0]) + 5}/{int(g[0]) + 6}" for g in groups)}), and is smooth between them: "
    f"the baseline is piecewise, not a single function.")

# 4. control fits
starts = np.searchsorted(row, PIECE_START_ROWS)
e_true = fit_count(t, v, z, starts)
e_none = fit_count(t, v, None, starts)
e_m1 = fit_count(t, v, z_all[3061:3061 + n], starts)
e_p1 = fit_count(t, v, z_all[3063:3063 + n], starts)
e_other = fit_count(t, v, normals(100, True, 10000)[3062:3062 + n], starts)
obs(f"Control for the {4 * len(starts)}-constant baseline: with the seed-101 draws it reproduces {e_true[0]} of {n} cells "
    f"(largest error {e_true[1]:.1e}); with no noise term {e_none[0]} (largest error {e_none[1]:.2f}); with the draws "
    f"shifted -1 / +1, {e_m1[0]} / {e_p1[0]} (largest {e_m1[1]:.2f} / {e_p1[1]:.2f}); with seed 100 at the same "
    f"position, {e_other[0]} (largest {e_other[1]:.2f}). The baseline constants alone do not reproduce the cells.")

# 5. time columns
rows = list(csv.DictReader(open("figure_s15b_source_data.csv")))
for label, col, t0 in (("0.025", "0.025 mA/cm2 Time (s)", 2.141), ("0.1", "0.1 mA/cm2 Time (s)", 2.5578)):
    tt = np.array([float(r[col]) for r in rows if r[col]])
    k = np.r_[0, np.cumsum(np.round(np.diff(tt) / 5.1796))].astype(int)
    grid = np.round(t0 + 5.1796 * k, 3)
    skipped = sorted(set(range(k[-1] + 1)) - set(k))
    obs(f"Time column of the {label} mA/cm2 trace: all {len(tt)} values equal round({t0} + 5.1796 k, 3) "
        f"({int(np.sum(grid == tt))} of {len(tt)}), k = 0-{k[-1]} with step(s) k = {skipped} left out.")

# 6. integrals vs the paper's 75 umol and the purities 90% / 95%
for label, tc, vc, mass, claim in (("0.025", "0.025 mA/cm2 Time (s)", "0.025 mA/cm2 CO2 Evolution Rate (nmol/s)", 6.2, "90%"),
                                   ("0.1", "0.1 mA/cm2 Time (s)", "0.1 mA/cm2 CO2 Evolution Rate (nmol/s)", 5.8, "95%")):
    tt = np.array([float(r[tc]) for r in rows if r[tc]])
    vv = np.array([float(r[vc]) for r in rows if r[vc]])
    umol = trapz(vv, tt) / 1000.0
    pur = umol * 1e-6 * LI2CO3 * 1000 / mass * 100
    extra = ""
    if label == "0.025":
        extra = f"; the generated noise term alone integrates to {trapz(s * z, t) / 1000:+.2f} umol"
    obs(f"Integral of the {label} mA/cm2 trace (trapezoid, no background correction): {umol:.2f} umol CO2 = "
        f"{umol * LI2CO3 / 1000:.3f} mg Li2CO3, {pur:.1f}% of the {mass} mg precipitate (paper: {claim}){extra}.")

# 7. Fig. S14d
r14 = list(csv.DictReader(open("figure_s14d_source_data.csv")))
t14 = np.array([float(r["Time (s)"]) for r in r14])
v14 = np.array([float(r["CO2 Evolution Rate (nmol/s)"]) for r in r14])
z42 = normals(42, False, 5000)
m = len(v14)
s14 = scale_fit(v14, z42[271:271 + m])
res = v14 - 0.25 * z42[271:271 + m]
d1 = np.diff(res)
obs(f"Fig. S14d ({m} cells, sheet 'Figure S14' column M): fitted scale on NumPy seed-42 normal draws 271-{271 + m - 1} "
    f"(no uniform first) = {s14:.4f}. Median |second difference| {rough(v14):.3f} as published, "
    f"{rough(res):.4f} after subtracting 0.25 x those draws, {rough(v14 - 0.25 * z42[270:270 + m]):.3f} / "
    f"{rough(v14 - 0.25 * z42[272:272 + m]):.3f} with the draws shifted -1 / +1. What remains is a smooth curve "
    f"(lag-1 correlation of its first differences {np.corrcoef(d1[:-1], d1[1:])[0, 1]:.3f}) whose formula was not "
    f"recovered, so no cell is counted as reproduced. Integral {trapz(v14, t14) / 1000:.1f} umol "
    f"(paper: 35.7 umol).")

# 8. Fig. 2d (air) and Fig. S13
f2 = list(csv.DictReader(open("figure_2d_air_and_s13_traces.csv")))
a = np.array([float(r["Fig 2d Air CO2 Evolution Rate (nmol/s) [col S]"]) for r in f2])
b = np.array([float(r["Fig S13 CO2 Evolution Rate (nmol/s) [col B]"]) for r in f2])
ta = np.array([float(r["Fig 2d Air Time (s) [sheet Figure 2 col R]"]) for r in f2])
tb = np.array([float(r["Fig S13 Time (s) [sheet Figure S13 col A]"]) for r in f2])
k, c = np.polyfit(a, b, 1)
obs(f"Fig. 2d (air) and Fig. S13 traces ({len(a)} rows each): identical time columns ({int(np.sum(ta == tb))} of {len(a)}); "
    f"their point-to-point changes correlate at {np.corrcoef(np.diff(a), np.diff(b))[0, 1]:.7f}, and Fig. S13 = "
    f"{k:.4f} x Fig. 2d + {c:.4f} to within {np.abs(b - (k * a + c)).max():.3f} nmol/s. No generator is involved.")

# 9. the other traces
obs("No other CO2 trace in the Source Data correlates with a NumPy normal stream (seeds 0-1100 and 18 others, both "
    "alignments): best r = 0.08-0.22 for the 17 other traces, against 0.983 (Fig. S15b, 0.025) and 0.859 (Fig. S14d); "
    "screen/noise_stream_scan.txt. The rngdetect CPU screen of the 0.1 mA/cm2 trace reports no hit "
    "(screen/figure_s15b_0.1_trace/).")

# 10. figure comparison
try:
    for c in csv.DictReader(open("figure_comparison.csv")):
        obs(f"Fig. S15b, {c['panel_line'].split()[1]} mA/cm2 line: {c['file_values_on_line']} of "
            f"{c['file_values_in_x_range']} file values in the plotted range lie on the published line "
            f"(largest distance {c['max_distance_nmol_s']} nmol/s, median {c['median_distance_nmol_s']}; median to the "
            f"other line {c['median_distance_to_other_line_nmol_s']}); {c['vertices_without_file_value']} of "
            f"{c['plotted_vertices']} plotted vertices are off the file's line; {c['file_values_beyond_axis_end']} "
            f"values lie beyond the axis end (9000 s).")
except FileNotFoundError:
    obs("figure_comparison.csv not found: run make_overlays.py")
