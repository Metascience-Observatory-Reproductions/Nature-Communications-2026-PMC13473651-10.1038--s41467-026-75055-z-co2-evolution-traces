"""Compare the Fig. S15b source data with the published Fig. S15b (Supplementary Information PDF,
page 14, panel b, a vector figure).

Reads sources/41467_2026_75055_MOESM1_ESM.pdf (the Supplementary Information, download link in the
README), figure_s15b_source_data.csv and compare.csv (run replay.py first).

1. Axis calibration from the panel's own major tick marks and their labels (x: 0 and 8, in
   1000 s; y: 0 and 60 nmol/s). No fitting to the data.
2. The two plotted lines (orange: 0.100 mA/cm2, blue: 0.025 mA/cm2) are read as line segments.
   The PDF stores coordinates on a grid of about 0.13 pt (11 s by 0.09 nmol/s) and draws fewer
   vertices than there are data points, so a file value counts as plotted when it lies within
   TOL_PT = 0.3 pt of its line. Plotted vertices farther than that from the line through the
   file's values are counted too, and so is each value's distance to the other line (a control).
3. Writes figure_comparison.csv and figure_points.csv (the extracted line vertices, in axis units).
4. Images. The article is CC BY-NC-ND 4.0, so the committed image overlays/figure_S15b_replot.png
   shows no published pixels: it draws the extracted segments (the published lines) and the file
   values, with the reproduced cells in red. The overlay on the published panel itself is written
   to sources/overlays_local/figure_S15b_overlay.png, for local reference only.
"""
import csv
import os

import fitz
import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

import fetch_sources

fetch_sources.fetch()   # downloads what this script reads into sources/, if it is not there

PDF = "sources/41467_2026_75055_MOESM1_ESM.pdf"
PAGE = 13                                     # 0-based: printed page 14
PANEL = fitz.Rect(296, 86, 428, 202)          # panel b, with axis labels
PLOT = fitz.Rect(315.0, 95.0, 425.0, 186.0)   # inside the axes
LINES = {"0.1": (0.929, 0.490, 0.192), "0.025": (0.267, 0.447, 0.769)}
LEGEND = fitz.Rect(380, 95, 425, 112)       # legend swatches, top right
AXIS_RIGHT, AXIS_BOTTOM = 424.21, 185.05      # axis frame (pt)
TOL_PT = 0.3                                  # match tolerance: about 2 steps of the PDF's coordinate grid
COLS = {"0.1": ("0.1 mA/cm2 Time (s)", "0.1 mA/cm2 CO2 Evolution Rate (nmol/s)"),
        "0.025": ("0.025 mA/cm2 Time (s)", "0.025 mA/cm2 CO2 Evolution Rate (nmol/s)")}


def same(c, ref):
    return c is not None and all(abs(a - b) < 0.01 for a, b in zip(c, ref))


def calibration(page):
    """Major ticks: short black lines on the axes, paired with the numeric label next to them."""
    words = [w for w in page.get_text("words") if PANEL.contains(fitz.Rect(w[:4]))]
    xt, yt = {}, {}
    for g in page.get_drawings():
        if not same(g.get("color"), (0, 0, 0)):
            continue
        for it in g["items"]:
            if it[0] != "l" or not (PANEL.contains(it[1]) and PANEL.contains(it[2])):
                continue
            a, b = it[1], it[2]
            if abs(a.x - b.x) < 1e-3 and 1.2 < abs(a.y - b.y) < 1.6 and a.y > 184:     # x major tick
                lab = [w for w in words if abs((w[0] + w[2]) / 2 - a.x) < 2.5 and 185 < w[1] < 194]
                if lab:
                    xt[float(lab[0][4])] = a.x
            if abs(a.y - b.y) < 1e-3 and 1.2 < abs(a.x - b.x) < 1.6 and a.x < 317:     # y major tick
                lab = [w for w in words if abs((w[1] + w[3]) / 2 - a.y) < 2.5 and w[2] < 314]
                if lab:
                    yt[float(lab[0][4])] = a.y
    x0, x1 = min(xt), max(xt)
    y0, y1 = min(yt), max(yt)
    fx = lambda t: xt[x0] + (xt[x1] - xt[x0]) * (t / 1000.0 - x0) / (x1 - x0)
    fy = lambda v: yt[y0] + (yt[y1] - yt[y0]) * (v - y0) / (y1 - y0)
    ix = lambda px: 1000.0 * (x0 + (px - xt[x0]) * (x1 - x0) / (xt[x1] - xt[x0]))
    iy = lambda py: y0 + (py - yt[y0]) * (y1 - y0) / (yt[y1] - yt[y0])
    return fx, fy, ix, iy, xt, yt


def segments(page):
    """Line segments of the two plotted lines, in PDF points (the legend swatches are left out)."""
    out = {k: [] for k in LINES}
    for g in page.get_drawings():
        r = g["rect"]
        if not (PLOT.x0 <= r.x0 and r.x1 <= PLOT.x1 and PLOT.y0 <= r.y0 and r.y1 <= PLOT.y1):
            continue
        if r.x0 > LEGEND.x0 and r.y1 < LEGEND.y1:
            continue
        for k, col in LINES.items():
            if same(g.get("color"), col):
                out[k] += [(it[1].x, it[1].y, it[2].x, it[2].y) for it in g["items"] if it[0] == "l"]
    return {k: np.array(v) for k, v in out.items()}


def distance(px, py, seg):
    """Shortest distance from each point to a set of segments (x1, y1, x2, y2)."""
    x1, y1, x2, y2 = seg[:, 0], seg[:, 1], seg[:, 2], seg[:, 3]
    dx, dy = x2 - x1, y2 - y1
    u = np.clip(((px[:, None] - x1) * dx + (py[:, None] - y1) * dy) / (dx * dx + dy * dy + 1e-12), 0, 1)
    return np.sqrt((x1 + u * dx - px[:, None]) ** 2 + (y1 + u * dy - py[:, None]) ** 2).min(axis=1)


def main():
    page = fitz.open(PDF)[PAGE]
    fx, fy, ix, iy, xt, yt = calibration(page)
    S = segments(page)
    rows = list(csv.DictReader(open("figure_s15b_source_data.csv")))
    cmp = {int(r["sheet_row"]): r for r in csv.DictReader(open("compare.csv"))}
    xmax = ix(AXIS_RIGHT)            # right-hand end of the x axis, 9 (x 1000 s)
    tol_x = TOL_PT * (ix(1) - ix(0))
    tol_y = TOL_PT * abs(iy(1) - iy(0))
    comp, pts, file_pts = [], [], {}
    for k, (tc, vc) in COLS.items():
        sel = [r for r in rows if r[vc] != ""]
        t = np.array([float(r[tc]) for r in sel])
        v = np.array([float(r[vc]) for r in sel])
        # reproduced = replay.py's test: the generated value rounded as printed equals the cell
        rep = np.array([k == "0.025" and round(float(cmp[int(r["sheet_row"])]["generated"]), max(5, len(r[vc].split(".")[1])))
                        == float(r[vc]) for r in sel])
        inside = t <= xmax
        px, py = fx(t), fy(v)
        d = np.full(len(t), np.inf)
        d[inside] = distance(px[inside], py[inside], S[k])
        other = "0.025" if k == "0.1" else "0.1"
        d_other = distance(px[inside], py[inside], S[other])
        file_line = np.c_[px[inside][:-1], py[inside][:-1], px[inside][1:], py[inside][1:]]
        vx = np.r_[S[k][:, 0], S[k][-1, 2]]
        vy = np.r_[S[k][:, 1], S[k][-1, 3]]
        orphan = int((distance(vx, vy, file_line) > TOL_PT).sum())
        on = d <= TOL_PT
        file_pts[k] = (t, v, rep, inside)
        pts += [[k, f"{ix(x_):.1f}", f"{iy(y_):.4f}"] for x_, y_ in zip(vx, vy)]
        comp.append([f"S15b {k} mA/cm2", len(vx), int(inside.sum()), int(on.sum()), int((on & rep).sum()),
                     int((inside & rep).sum()), orphan, int((~inside).sum()), f"{np.max(d[inside]) / TOL_PT * tol_y:.3f}",
                     f"{np.median(d[inside]) / TOL_PT * tol_y:.3f}", f"{np.median(d_other) / TOL_PT * tol_y:.3f}",
                     f"{TOL_PT} pt ({tol_y:.2f} nmol/s or {tol_x:.0f} s)"])
    with open("figure_comparison.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["panel_line", "plotted_vertices", "file_values_in_x_range", "file_values_on_line",
                    "reproduced_cells_on_line", "reproduced_cells_in_x_range", "vertices_without_file_value",
                    "file_values_beyond_axis_end", "max_distance_nmol_s", "median_distance_nmol_s",
                    "median_distance_to_other_line_nmol_s", "tolerance"])
        w.writerows(comp)
    with open("figure_points.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["line_mA_cm2", "time_s", "rate_nmol_s"])
        w.writerows(pts)
    for c in comp:
        print(f"{c[0]}: {c[3]} of {c[2]} file values in the axis range lie on the plotted line "
              f"({c[4]} of {c[5]} reproduced cells); {c[6]} of {c[1]} plotted vertices are farther than the tolerance "
              f"from the file's line; {c[7]} file values lie beyond the axis end; largest distance {c[8]} nmol/s "
              f"(median {c[9]}; median to the other line {c[10]}); tolerance {c[11]}")

    # committed replot: no published pixels (CC BY-NC-ND)
    os.makedirs("overlays", exist_ok=True)
    fig, ax = plt.subplots(figsize=(7.5, 5.2), dpi=150)
    for k, col in LINES.items():
        for j, sg in enumerate(S[k]):
            ax.plot([ix(sg[0]) / 1000, ix(sg[2]) / 1000], [iy(sg[1]), iy(sg[3])], "-", lw=1.6, color=col, alpha=0.55,
                    solid_capstyle="round", label=f"published line, {k} mA cm$^{{-2}}$ (read from the PDF)" if j == 0 else None)
    t, v, rep, inside = file_pts["0.1"]
    ax.plot(t / 1000, v, "o", ms=1.0, mfc="none", mew=0.35, color="tab:blue",
            label="Source Data, 0.1 mA cm$^{-2}$ (not reproduced)")
    t, v, rep, inside = file_pts["0.025"]
    ax.plot(t[rep] / 1000, v[rep], "o", ms=1.0, mfc="none", mew=0.35, color="red",
            label=f"Source Data, 0.025 mA cm$^{{-2}}$: {rep.sum():,} cells reproduced")
    ax.plot(t[~rep] / 1000, v[~rep], "o", ms=1.0, mfc="none", mew=0.35, color="tab:blue")
    ax.set_xlim(0, 9)
    ax.set_ylim(iy(AXIS_BOTTOM), 60)
    ax.set_xlabel("Time (× 1000 s)")
    ax.set_ylabel("CO$_2$ evolution rate (nmol s$^{-1}$)")
    c1, c2 = comp
    ax.set_title(f"Fig. S15b, replotted from the Source Data: {c2[3]:,} of {c2[2]:,} (0.025) and {c1[3]:,} of {c1[2]:,} (0.1)\n"
                 f"file values lie on the published lines (within {c2[11]})", fontsize=8.5)
    ax.legend(fontsize=6.5, loc="upper right", frameon=False, markerscale=3)
    fig.tight_layout()
    fig.savefig("overlays/figure_S15b_replot.png")
    plt.close(fig)

    # local overlay on the published panel (not committed: CC BY-NC-ND)
    os.makedirs("sources/overlays_local", exist_ok=True)
    zoom = 6
    pix = page.get_pixmap(matrix=fitz.Matrix(zoom, zoom), clip=PANEL)
    img = np.frombuffer(pix.samples, np.uint8).reshape(pix.height, pix.width, pix.n)[:, :, :3]
    fig, axs = plt.subplots(1, 2, figsize=(12, 5.4), dpi=110)
    for a in axs:
        a.imshow(img, extent=(PANEL.x0, PANEL.x1, PANEL.y1, PANEL.y0))
        a.axis("off")
    axs[0].set_title("Fig. S15b as published", fontsize=9)
    for k, (t, v, rep, inside) in file_pts.items():
        axs[1].plot(fx(t[inside & rep]), fy(v[inside & rep]), ",", color="red")
        axs[1].plot(fx(t[inside & ~rep]), fy(v[inside & ~rep]), ",", color="blue")
    axs[1].set_title("with Source Data values drawn on top (red: reproduced cells, blue: other values)", fontsize=9)
    fig.tight_layout()
    fig.savefig("sources/overlays_local/figure_S15b_overlay.png")
    plt.close(fig)


if __name__ == "__main__":
    main()
