"""Search every CO2 evolution trace in the Source Data workbook for NumPy normal noise.

A trace built as smooth curve + c * z has first differences dominated by c * (z[k+1] - z[k]),
so each trace's first differences are correlated (FFT, all alignments) with the first differences
of NumPy legacy normal streams: seeds 0-1100 and 18 other common seeds, with and without one
random_sample() before the normals (the screen's "odd" and "even" alignments), 20,000 draws each.
Prints, for each trace, the three best (correlation, seed, alignment, first draw).

A white-noise trace correlates at about 0.1-0.2 with its best random stream; a trace built from
the stream gives about 0.85-1.

Input: sources/41467_2026_75055_MOESM3_ESM.xlsx, the article's Source Data file (download link in
README). Needs numpy and openpyxl. Takes about 10 minutes on one core. Output saved in
screen/noise_stream_scan.txt.
"""
import numpy as np
import openpyxl

XLSX = "sources/41467_2026_75055_MOESM3_ESM.xlsx"
L, N = 20000, 1 << 16
SEEDS = list(range(0, 1101)) + [1234, 12345, 123456, 2023, 2024, 2025, 2026, 31415, 99999, 54321,
                                 4321, 777, 888, 666, 9999, 2020, 2021, 2022]


def traces():
    wb = openpyxl.load_workbook(XLSX, read_only=True)
    out = []
    for sheet in wb.sheetnames:
        rows = list(wb[sheet].iter_rows(values_only=True))
        ncol = max(len(r) for r in rows)
        for j in range(ncol):
            head = " | ".join(str(rows[k][j]) for k in range(min(3, len(rows))) if j < len(rows[k]) and rows[k][j] is not None)
            col = [r[j] if j < len(r) else None for r in rows]
            run, start = [], None
            for i, x in enumerate(col + [None]):
                if isinstance(x, (int, float)) and not isinstance(x, bool):
                    start = i if start is None else start
                    run.append(float(x))
                else:
                    if start is not None and len(run) >= 30:
                        # CO2 traces; in sheet "Figure S9" the rate columns carry no header text
                        if "CO2" in head or (sheet == "Figure S9" and j in (10, 12, 15, 17, 20, 22, 25, 27)):
                            out.append((f"{sheet} col {openpyxl.utils.get_column_letter(j + 1)} rows {start + 1}-{start + len(run)}",
                                        np.array(run)))
                    run, start = [], None
    return out


def main():
    cols = traces()
    pre = []
    for name, a in cols:
        dx = np.diff(a[:4000])
        dx = dx - dx.mean()
        pre.append((name, len(dx), np.conj(np.fft.rfft(dx, N)), np.sum(dx ** 2), len(a)))
    best = {p[0]: [] for p in pre}
    for seed in SEEDS:
        for align in ("even", "odd"):
            rs = np.random.RandomState(seed)
            if align == "odd":
                rs.random_sample(1)
            dz = np.diff(rs.standard_normal(L))
            F = np.fft.rfft(dz, N)
            cs = np.cumsum(np.r_[0, dz ** 2])
            for name, n, Fx, sx, _ in pre:
                c = np.fft.irfft(F * Fx, N)[:len(dz) - n + 1]
                r = c / np.sqrt((cs[n:] - cs[:-n]) * sx)
                k = int(np.argmax(r))
                best[name].append((float(r[k]), seed, align, k))
    print(f"{len(cols)} CO2 traces x {len(SEEDS)} seeds x 2 alignments, {L} draws each")
    for name, n, _, _, length in pre:
        top = sorted(best[name])[-3:][::-1]
        print(f"{name} ({length} values): " + "; ".join(f"r={r:.3f} seed {s} {a} draw {k}" for r, s, a, k in top))


if __name__ == "__main__":
    main()
