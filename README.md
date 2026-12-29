# Reproducing data in "Li–air chemistry inspired electrodialysis for direct lithium carbonate production from seawater" with a random number generator

**Summary**

- The paper's Source Data file plots, in Fig. S15b, the CO2 evolution rate during acid titration of the precipitate from the 0.025 mA cm⁻² run (sheet `Figure S15`, column I, 1,818 cells). Every cell equals a smooth baseline curve plus 0.5759 × a NumPy normal draw from `np.random.seed(101)`, draws 3062–4879 in row order. With the baseline described by 29 fitted cubic pieces, 1,765 of 1,818 cells are reproduced at the printed 5 decimals. Another 51 are within one unit of the last digit, and the 2 cells printed with 8 decimals match at 5.
- The noise scale is fitted together with the baseline, but the noise draws are not. They come from the generator: with the draws shifted by one position, or from seed 100, the same baseline fit reproduces 4 cells.
- The paper presents the trace as a mass-spectrometry measurement and uses it to report a purity of about 90%. The file's trace integrates to 74.99 µmol CO2, the "75 μmol" of the figure caption.
- A second trace, Fig. S14d, equals a smooth curve plus 0.25 × NumPy `seed(42)` normal draws 271–1328. The curve was not recovered, so no Fig. S14d cell is counted as reproduced.
- All 1,736 file values in the plotted range of each Fig. S15b line lie on the published lines (within 0.21 nmol/s).

## Paper

Sixie Yang, Bo Chang, Chang Wang, Yigang Wang, Zhang Wen, Yiwen Liu, Haoshen Zhou, Ping He. "Li–air chemistry inspired electrodialysis for direct lithium carbonate production from seawater". *Nature Communications* 17, 8362 (2026). DOI: [10.1038/s41467-026-75055-z](https://doi.org/10.1038/s41467-026-75055-z). Europe PMC: [PMC13473651](https://europepmc.org/article/PMC/PMC13473651).

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## How to reproduce

1. **Find the published values.** Download the article's Source Data file, `41467_2026_75055_MOESM3_ESM.xlsx` (from the article page at https://doi.org/10.1038/s41467-026-75055-z under "Source data", or from the PMC Open Access copy at https://pmc-oa-opendata.s3.amazonaws.com/PMC13473651.1/41467_2026_75055_MOESM3_ESM.xlsx). Open sheet `Figure S15`. The matched values are the 0.025 mA/cm2 trace of Fig. S15b: column H "Time (s)" and column I "CO2 Evolution Rate (nmol/s)", cells H4:I1821. `figure_s15b_source_data.csv` in this repository transcribes sheet columns F–I (both Fig. S15b traces), rows 4–1821, so you can check it against the original.
2. **Get the code.**
   ```
   git clone https://github.com/Metascience-Observatory-Reproductions/Nature-Communications-2026-PMC13473651-10.1038--s41467-026-75055-z-co2-evolution-traces.git
   cd Nature-Communications-2026-PMC13473651-10.1038--s41467-026-75055-z-co2-evolution-traces
   ```
3. **Install.** Python 3, then:
   ```
   pip install -r requirements.txt
   ```
   The replay uses NumPy's legacy `RandomState` (Mersenne Twister), whose stream has not changed between NumPy versions.
4. **Run the replay.**
   ```
   python replay.py
   ```
   It prints:
   ```
   Fig. S15b, 0.025 mA/cm2 trace: 1818 cells, sheet rows 4-1821
   noise: NumPy RandomState(101), one random_sample(), normal draws 3062-4879, scale 0.5759021
   baseline: 29 fitted cubic pieces (baseline_pieces.csv)
   largest |published - generated| = 0.65 units of the 5th decimal
   2 cells printed with 8 decimals (sheet rows 1698, 1735) equal the generated value at 5 decimals only
   0 cells differ by more than one unit of the last printed digit
   1765 of 1818 cells reproduced at the printed precision; 51 more within one unit of the last digit.
   ```
   Success is the last line `1765 of 1818 ...` with exit status 0. The script writes `compare.csv` with the published value, the generated value and their difference for every cell.
5. **Check it by hand, without this repository's code.** Paste into a Python session:
   ```python
   import numpy as np
   np.random.seed(101)
   np.random.random_sample(1)                     # one uniform draw first
   z = np.random.standard_normal(3067)[3062:]     # normal draws 3062-3066
   published = [-0.32961, 0.04878, -0.77242, 0.1672, 0.17072]   # sheet Figure S15, I4:I8
   for p, zi in zip(published, z):
       noise = 0.5759021 * zi
       print(f"published {p:9.5f}   0.5759021*z {noise:9.5f}   difference {p - noise:.5f}")
   ```
   Output:
   ```
   published  -0.32961   0.5759021*z  -0.33361   difference 0.00400
   published   0.04878   0.5759021*z   0.04448   difference 0.00430
   published  -0.77242   0.5759021*z  -0.77703   difference 0.00461
   published   0.16720   0.5759021*z   0.16229   difference 0.00491
   published   0.17072   0.5759021*z   0.16549   difference 0.00523
   ```
   Cells I4 to I8 jump between −0.77 and +0.17. Take away the scaled draws and what is left rises steadily, by about 0.0003 per row: this is the start of the baseline. The full trace behaves the same way (`checks.py`, observation 1).

## Dataset

Fig. S15 caption (Supplementary Information, page 14): "b. CO2 evolution during H2SO4 titration of the filter membrane collected after lithium extraction under the above conditions, showing 75 μmol of CO2 being released, corresponding to a Li2CO3 collection yield of 54.2% and a purity of approximately 90%. Source data for Figure S15 are provided as a Source Data file."

Main text (Electrochemical, economic, and environmental assessment): "As shown in Fig. S15b, H2SO4 titration revealed a carbonate content of 95% at 0.1 mA cm−2, decreasing slightly to 90% at the lower current density of 0.025 mA cm−2."

Methods (Yield quantification): "This measurement was carried out using an online mass spectrometry system (PrismaPro, Pfeiffer Vacuum)", and "The total amount of CO2 released was determined by integrating the background-corrected CO2 concentration over time until the signal returned to baseline, indicating completion of the reaction."

Data availability: "All data are available in the main text or the supplementary materials. Source data are provided with this paper."

The paper mentions "simulated seawater", the feed solution. It does not say that any titration trace was simulated, smoothed or generated.

## Finding

```python
import numpy as np

# Noise: NumPy's legacy generator, seed 101
np.random.seed(101)
np.random.random_sample(1)              # one uniform draw first
np.random.standard_normal(3062)         # normal draws 0-3061 (not used in this trace)
z = np.random.standard_normal(1818)     # normal draws 3062-4879, one per row
NOISE_SCALE = 0.5759021449835968

# Time axis: one point every 5.1796 s; steps 500 and 796 are left out
steps = [k for k in range(1820) if k != 500 and k != 796]
time = [round(2.141 + 5.1796 * k, 3) for k in steps]

# Baseline: one cubic piece per stretch, in u = (time - t_start) / 1000.
# These constants are fitted to the published values (fit_baseline.py).
# (first sheet row, t_start, c0, c1, c2, c3)
PIECES = [
    (4, 2.141, 0.003993892801211289, 0.05921266283943543, 0.006418687497674602, -0.0018292838951097234),
    (167, 846.416, 0.05745726479317259, 0.06613927285109611, 0.001418885903373024, -0.001335971499127453),
    (206, 1048.42, 0.0718461940338686, 0.3672849786900798, 0.002258385636502158, -0.009037092723559681),
    (236, 1203.808, 0.7006011016539804, 136.6689223897674, -0.0016572623471953207, 0.004871522085962199),
    (266, 1359.196, 22.132494601359337, 174.6316874043489, 0.0016463022622339452, -0.019110208809006934),
    (289, 1478.327, 42.84299655829359, 44.85918374123202, -0.00013894812645176557, -0.00802697969082189),
    (313, 1602.637, 48.33779823677138, -10.342868575885742, -0.002040858133376844, -0.0024644401950348893),
    (361, 1851.258, 45.71299208995339, -28.099108851911254, -0.004151345508802251, 0.0003272774703049208),
    (415, 2130.957, 37.87246286769679, -24.04317353600066, -0.004362901090399163, -0.0005712461705833505),
    (498, 2560.863, 27.532654362639747, -25.264671726075566, 0.022467991767444385, -0.6933579716418037),
    (504, 2597.121, 26.616553849239125, -25.264995082181372, -0.005215586441631448, 0.0004490376713927047),
    (557, 2871.639, 19.700448816327327, -20.361128719065242, 0.06337235646941881, -2.14762414932648),
    (563, 2902.717, 19.040743647764604, -26.679667011976207, -0.00471845969770035, 0.00011976631466548149),
    (610, 3146.158, 12.555242150332703, -10.464134937192537, -0.004364579939382551, 0.0007936386935212258),
    (688, 3550.167, 8.337169839769663, -7.139876121398913, -0.0008978824836649579, -0.008868822857972414),
    (718, 3705.555, 7.239751551537811, -4.127749853511162, -0.0024987157980778107, 0.0009718455327858422),
    (799, 4130.282, 5.486175710289462, -4.129232291637264, -0.00057381246209251, -0.0047896679403109065),
    (824, 4259.772, 4.953070697235361, -3.41211511313411, -0.00043439871124562046, 0.0014345756166203039),
    (985, 5093.688, 2.115605514975819, -0.00784856409008805, 0.010612824188843628, -0.050882552795014926),
    (1003, 5186.921, 2.1103723784246773, -1.6625542859840436, 0.0031760594785126273, 0.0009728240137523159),
    (1110, 5741.138, 1.191402029506449, -0.3314038380361346, 0.0046442474534451605, 0.000416436059698988),
    (1230, 6362.69, 0.9873122879453788, -0.3252083791966669, 0.005406078493912503, -4.2250196891302494e-05),
    (1402, 7253.581, 0.7018414602984606, -0.8215531714634521, -1.1378432976762223, 26.628108949733804),
    (1406, 7274.299, 0.6845822458986177, -0.8361258565749068, 0.024689063862909907, -0.19051026698439952),
    (1420, 7346.814, 0.6240897395396843, -0.6857794443361911, 0.005217177816987828, 0.00020848226615477472),
    (1523, 7880.313, 0.2597414809859586, -0.6799989333657166, 0.005459713323135773, 0.0006886920604607383),
    (1659, 8584.738, -0.21429790116670944, 0.028675086043315923, 0.00357234247501792, 0.02086448293163064),
    (1682, 8703.869, -0.21080011128650256, 0.0302864516705057, 0.007479710206565571, 0.0016991857067587546),
    (1807, 9351.319, -0.27076239783743716, -0.3790066244013248, -0.23166636168048568, -0.09884171342633587),
]

# Sheet "Figure S15", columns H (time) and I (rate), rows 4-1821
for i in range(1818):
    sheet_row = 4 + i
    for first, t_start, c0, c1, c2, c3 in PIECES:
        if first <= sheet_row:
            piece = (t_start, c0, c1, c2, c3)
    t_start, c0, c1, c2, c3 = piece
    u = (time[i] - t_start) / 1000
    baseline = c0 + c1 * u + c2 * u ** 2 + c3 * u ** 3
    rate = baseline + NOISE_SCALE * z[i]
    print(sheet_row, time[i], round(rate, 5))
```

- **Noise.** Each cell's departure from the smooth curve is 0.5759022 × a standard normal draw from NumPy's legacy generator seeded with 101. One `random_sample()` comes first, which the screen calls the "odd" alignment. Sheet row 4 takes normal draw 3062 and each later row takes the next draw, with no gaps, to draw 4879 in row 1821. The screen found 12 blocks totalling 401 cells (rows 1656–1807, 174–206, 62–93 and others). All of them lie on this one alignment. The screen's replay kit (`rngdetect_replay_kit/`, "Generator details" below) fits a flat level to each block, so it reproduces only 2 of its 392 claimed cells. Here a sloping baseline takes the place of those flat levels. The scale fitted separately in each of 60 windows of 30 rows is 0.575893–0.575908, so it does not change between the flat start and the 48 nmol/s peak (observation 2). The value 0.5759022 is not a round number, and how it was chosen is not known.
- **Baseline.** Once the noise is subtracted, what remains is a curve that is smooth except at 21 places where its slope changes abruptly (observation 3). We did not recover its formula. Here it is described by least squares as 29 cubic pieces in time, 116 constants in all (`fit_baseline.py`, `baseline_pieces.csv`): 22 pieces bounded by those slope changes, plus 7 extra breaks where a single cubic missed by more than the printed precision. These constants describe the curve. They are not a recovered recipe.
- **Why this is not just curve fitting.** The same 116-constant fit reproduces 1,765 cells with the seed-101 draws. It reproduces 4 cells with no noise term, 4 with the draws shifted by one position, and 4 with seed 100 (observation 4). Only the generator's draws turn the fitted curve into the published cells.
- **Time column.** All 1,818 times equal round(2.141 + 5.1796 k, 3), with k = 500 and 796 left out (observation 5). The 0.1 mA cm⁻² trace's time column has the same step (round(2.5578 + 5.1796 k, 3)). This step is consistent with an instrument's sampling interval, so the time column is not counted as a finding.
- The paper does not say that this trace was simulated or that noise was added to it.
- To run the program and compare it with the paper, see "How to reproduce".

## Published vs generated values

<table>
<tr><th rowspan="2">sheet row</th><th rowspan="2">Time (s)</th><th rowspan="2">draw</th><th colspan="2">CO2 Evolution Rate (nmol/s), 0.025 mA/cm2</th></tr>
<tr><th>published</th><th>generated</th></tr>
<tr><td>4</td><td>2.141</td><td>3062</td><td>-0.32961</td><td>-0.32961</td></tr>
<tr><td>5</td><td>7.321</td><td>3063</td><td>0.04878</td><td>0.04878</td></tr>
<tr><td>6</td><td>12.5</td><td>3064</td><td>-0.77242</td><td>-0.77242</td></tr>
<tr><td>7</td><td>17.68</td><td>3065</td><td>0.1672</td><td>0.16720</td></tr>
<tr><td>8</td><td>22.859</td><td>3066</td><td>0.17072</td><td>0.17072</td></tr>
<tr><td colspan="5" align="center">(rows omitted; all 1,818 in compare.csv)</td></tr>
<tr><td>309</td><td>1581.919</td><td>3367</td><td>47.83923</td><td>47.83923</td></tr>
<tr><td>310</td><td>1587.099</td><td>3368</td><td>48.63051</td><td>48.63051</td></tr>
<tr><td>311</td><td>1592.278</td><td>3369</td><td>47.4034</td><td>47.40340</td></tr>
<tr><td>312</td><td>1597.458</td><td>3370</td><td>48.05884</td><td>48.05884</td></tr>
<tr><td>313</td><td>1602.637</td><td>3371</td><td>47.91933</td><td>47.91933</td></tr>
<tr><td colspan="5" align="center">(rows omitted; all 1,818 in compare.csv)</td></tr>
<tr><td>1817</td><td>9403.115</td><td>4875</td><td>-0.34299</td><td>-0.34299</td></tr>
<tr><td>1818</td><td>9408.295</td><td>4876</td><td>-0.22091</td><td>-0.22091</td></tr>
<tr><td>1819</td><td>9413.474</td><td>4877</td><td>0.49709</td><td>0.49709</td></tr>
<tr><td>1820</td><td>9418.654</td><td>4878</td><td>-0.14235</td><td>-0.14235</td></tr>
<tr><td>1821</td><td>9423.833</td><td>4879</td><td>0.71894</td><td>0.71894</td></tr>
</table>

Two cells smaller than 0.001 are printed with 8 decimals (rows 1698 and 1735: 0.00033777 and −0.00025471). They equal the generated values at 5 decimals, the precision of every other cell, but not at 8. The column drops trailing zeros (29.6937 is 29.69370), and the replay compares such cells at 5 decimals.

## Figure S15b compared with the source data

`make_overlays.py` reads both lines of Fig. S15b from the vector figure in the Supplementary Information (page 14). It calibrates the axes on the panel's own tick marks (x 0 and 8 × 1000 s, y 0 and 60 nmol s⁻¹) and measures how far each file value lies from its plotted line (`figure_comparison.csv`).

| line | plotted vertices | file values in plotted range | on the line (±0.3 pt = 0.21 nmol/s) | reproduced cells on the line | largest distance (nmol/s) | median to the other line (nmol/s) | beyond the axis end (9,000 s) |
|---|---|---|---|---|---|---|---|
| 0.100 mA cm⁻² (orange) | 1,623 | 1,736 | 1,736 | not reproduced | 0.182 | 0.148 | 24 |
| 0.025 mA cm⁻² (blue) | 1,697 | 1,736 | 1,736 | 1,688 of 1,688 | 0.193 | 0.679 | 82 |

- **0.025 mA cm⁻²:** the panel plots the file's values. All 1,736 values up to 9,000 s lie on the blue line, and only 1 of its 1,697 vertices is farther than the tolerance from the line through the file's values. The 82 values after 9,000 s are past the axis end.
- **0.100 mA cm⁻²:** the panel also plots the file's values, with 1,736 of 1,736 on the orange line and every vertex on the file's line. This trace is not reproduced by any generator we tried (observation 11).

## Figure overlays

The article is licensed CC BY-NC-ND 4.0, so no published image is reproduced here. The image below draws the two published lines as read from the PDF (thick, pale) together with the Source Data values: red marks the cells that `replay.py` reproduces and blue marks all other values.

![Fig. S15b: published lines read from the PDF, with the Source Data values drawn on top](overlays/figure_S15b_replot.png)

Lines of Fig. S15b of Yang et al. 2026 (CC BY-NC-ND 4.0), read from the PDF and replotted, with the Source Data values drawn on top.

## Supporting observations

`python checks.py` prints 13 numbered observations. The main ones:

1. **Only one alignment leaves a smooth curve.** The median absolute second difference of column I is 0.922 nmol/s as published. It falls to 0.000007 after subtracting the scaled seed-101 draws 3062–4879, and is 1.744 with the draws shifted by one either way.
2. **The deposited trace gives the published purity.** Integrating column I over time (trapezoid rule, no background correction) gives 74.99 µmol CO2. That is 5.541 mg Li2CO3, or 89.4% of the 6.2 mg precipitate; the caption says "75 μmol" and "approximately 90%". The 0.1 mA cm⁻² trace gives 74.39 µmol, 94.8% of 5.8 mg (paper: 95%). The generated noise term integrates to −0.03 µmol, so the integral comes from the baseline.
3. **A second trace with seeded noise: Fig. S14d.** This is sheet `Figure S14`, column M, rows 3–1060, 1,058 cells: the "CO2 release profiles during titration of the filter membrane" with a Li⁺-free catholyte (Supplementary Information, Fig. S14 caption). Its fitted noise scale on NumPy `seed(42)` normal draws 271–1328 (no uniform first) is 0.2501. Subtracting 0.25 × those draws lowers the median second difference from 0.404 to 0.0030, against 0.738 and 0.735 with the draws shifted by one. What remains is smooth, but not to the printed precision of any formula we tried, so no Fig. S14d cell is counted as reproduced. The trace integrates to 36.4 µmol; the paper reports "a CO2 evolution corresponding to 35.7 μmol" (Ion separation enhanced by Li–air chemistry). The automated screen did not flag this column.
4. **Fig. 2d (air) and Fig. S13 share their point-to-point fluctuations.** Fig. 2d is a Super P electrode discharged in air. Fig. S13 is solids recovered from the catholyte, from a different experiment. The two traces have identical time columns, and their point-to-point changes correlate at 0.9999996. Fig. S13 equals 0.4863 × Fig. 2d + 0.1790 to within 0.025 nmol/s. No generator is involved. We note this because it concerns the same kind of CO2 trace.
5. **No other trace matches.** None of the other 17 CO2 traces in the workbook correlates with a NumPy normal stream (seeds 0–1100 and 18 others, both alignments): their best correlations are 0.08–0.22, against 0.983 for Fig. S15b and 0.859 for Fig. S14d (`search_noise_streams.py`, output in `screen/noise_stream_scan.txt`). The rngdetect CPU screen of the 0.1 mA cm⁻² trace reports no hit (`screen/figure_s15b_0.1_trace/`).
6. **Peer review.** The 0.025 mA cm⁻² experiment was added during revision. In the second round (Version 1), Reviewer #3 wrote that "the purity could change under different conditions, for example, different current densities (figure 4f)", and asked for the precipitate mass and ICP lithium content. The authors replied: "As suggested, we investigated the purity of the precipitate under a lower current density of 0.025 mA cm−2 (compared to the 0.1 mA cm−2 in the original manuscript)", and gave "Acid titration released 75 μmol of CO2, corresponding to a Li2CO3 collection yield of 54.2% and a purity of approximately 90%" (Figure R1). In the third round (Version 2), Reviewer #3 suggested that "it would be nice to mention the amount of released CO2 in the caption of Figure S15". No reviewer asked for the raw traces or commented on their noise. Source: the Transparent Peer Review file, `41467_2026_75055_MOESM2_ESM.pdf`, from the [article page](https://doi.org/10.1038/s41467-026-75055-z).

## Not explained

- **The baseline of Fig. S15b (0.025 mA cm⁻²).** It is a curve with 21 abrupt slope changes and slight curvature between them. Its formula was not recovered: it may have been drawn by hand, interpolated through chosen points, or derived from another measurement. 51 cells miss the printed 5th decimal by less than one unit (largest 0.65 units), which is within what a fitted description of the curve can achieve.
- **The noise scale 0.5759022** is not a round number. It is constant along the whole trace.
- **Draws 0–3061** of the seed-101 stream, and one uniform draw before them, are used by no value we found. Draws 0–270 of the seed-42 stream (Fig. S14d) are not used either.
- **The Fig. S14d baseline**, which leaves no Fig. S14d cell reproduced at the printed precision.
- **The 0.1 mA cm⁻² trace of Fig. S15b**, which matches no generator we tested.

## Open checks

- Search the other CO2 traces with generators other than NumPy's (R, MATLAB, Python `random`), and with noise that was filtered before it was added.
- Look for a preprint or thesis version of the work. None was searched.
- Recover the baseline formulas, for example by testing interpolation through round time or rate values.

## Status

- Found with `rngdetect` version 0.6.1 (PMC Open Access supplementary-spreadsheet screen, 2026-12-24).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- This repository documents a reproducible numerical match. It does not establish how or why the values entered the paper.

## About this reproduction

> This repository documents one paper. A short script reproduces values that the paper
> presents as data or results exactly from a standard random-number generator with a
> well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the
> authors probably used that language), so you do not need to trust any detection tool: run
> them and compare the output with the published values.
>
> The match was replayed independently and reviewed against the paper's text. The scripts and
> this write-up were prepared with AI assistance (Claude Opus 5.5); `replay.py` fails unless every
> cell it reports as reproduced equals the published value, and any published cell that does
> not reproduce is listed under "Not explained".
>
> **Reading it.** A reproduced column shows that the published numbers equal a generator's
> output. It does not show how they got there. There can be innocent explanations, such as a
> placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed
> anonymisation. The sections above state what the paper says about the values and what is
> still unexplained.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | 41467_2026_75055_MOESM3_ESM.xlsx [Figure S15] | `np.random.seed(101)`, then `np.random.random_sample()`, then `np.random.normal(-0.2083265642922122, 0.576132475337862, 4778)` | — | 4714–4777 | 0 of 63 |
| F1B2 | 41467_2026_75055_MOESM3_ESM.xlsx [Figure S15] | `np.random.seed(101)`, then `np.random.random_sample()`, then `np.random.normal(-0.20157986853754392, 0.5750440460863684, 4832)` | — | 4779–4831 | 0 of 52 |
| F1B3 | 41467_2026_75055_MOESM3_ESM.xlsx [Figure S15] | `np.random.seed(101)`, then `np.random.random_sample()`, then `np.random.normal(-0.19182088630120736, 0.575791739636934, 4865)` | — | 4825–4864 | 0 of 39 |
| F1B4 | 41467_2026_75055_MOESM3_ESM.xlsx [Figure S15] | `np.random.seed(101)`, then `np.random.random_sample()`, then `np.random.normal(0.06501983935302501, 0.5765323313449932, 3264)` | — | 3232–3263 | 0 of 32 |
| F1B5 | 41467_2026_75055_MOESM3_ESM.xlsx [Figure S15] | `np.random.seed(101)`, then `np.random.random_sample()`, then `np.random.normal(0.027202757438159243, 0.5761922106828026, 3151)` | — | 3120–3150 | 0 of 31 |
| F1B6 | 41467_2026_75055_MOESM3_ESM.xlsx [Figure S15] | `np.random.seed(101)`, then `np.random.random_sample()`, then `np.random.normal(0.00855471650071406, 0.5769896011029881, 3092)` | — | 3062–3091 | 1 of 29 |
| F1B7 | 41467_2026_75055_MOESM3_ESM.xlsx [Figure S15] | `np.random.seed(101)`, then `np.random.random_sample()`, then `np.random.normal(0.017410825494762902, 0.57607820126131, 3120)` | — | 3090–3119 | 0 of 30 |
| F1B8 | 41467_2026_75055_MOESM3_ESM.xlsx [Figure S15] | `np.random.seed(101)`, then `np.random.random_sample()`, then `np.random.normal(0.037289441454271315, 0.5765580930887995, 3181)` | — | 3151–3180 | 0 of 29 |
| F1B9 | 41467_2026_75055_MOESM3_ESM.xlsx [Figure S15] | `np.random.seed(101)`, then `np.random.random_sample()`, then `np.random.normal(0.04657951497367822, 0.5762096274071982, 3209)` | — | 3179–3208 | 0 of 29 |
| F1B10 | 41467_2026_75055_MOESM3_ESM.xlsx [Figure S15] | `np.random.seed(101)`, then `np.random.random_sample()`, then `np.random.normal(0.05570915008427192, 0.5756339685328391, 3236)` | — | 3206–3235 | 1 of 28 |
| F1B11 | 41467_2026_75055_MOESM3_ESM.xlsx [Figure S15] | `np.random.seed(101)`, then `np.random.random_sample()`, then `np.random.normal(2.114806879502597, 0.5771946477437846, 4062)` | — | 4043–4061 | 0 of 18 |
| F1B12 | 41467_2026_75055_MOESM3_ESM.xlsx [Figure S15] | `np.random.seed(101)`, then `np.random.random_sample()`, then `np.random.normal(1.1756905946638299, 0.5689988982403587, 4186)` | — | 4174–4185 | 0 of 12 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
- **Normal draws** count standard-normal values (NumPy's legacy polar method, generated in pairs).
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `README.md` | this write-up |
| `figure_s15b_source_data.csv` | sheet `Figure S15`, columns F–I, rows 4–1821 (both Fig. S15b traces), transcribed |
| `figure_s14d_source_data.csv` | sheet `Figure S14`, columns L–M, rows 3–1060 (Fig. S14d) |
| `figure_2d_air_and_s13_traces.csv` | sheet `Figure 2` columns R–S and sheet `Figure S13` columns A–B (observation 10) |
| `fit_baseline.py` | fits the piecewise-cubic baseline and noise scale; writes `baseline_pieces.csv` |
| `baseline_pieces.csv` | the 29 fitted baseline pieces |
| `replay.py` | regenerates column I and compares every cell; writes `compare.csv` |
| `compare.csv` | sheet row, time, draw, published, generated, diff |
| `checks.py` | the numbered supporting observations |
| `make_overlays.py` | reads Fig. S15b from the Supplementary Information PDF; writes `figure_comparison.csv`, `figure_points.csv` and `overlays/figure_S15b_replot.png` |
| `fetch_sources.py` | downloads the published PDF that the figure scripts read into `sources/` (public PMC Open Access copy, SHA-256 checked); the scripts call it themselves |
| `figure_comparison.csv`, `figure_points.csv` | the figure comparison and the plotted line vertices in axis units |
| `search_noise_streams.py` | the correlation search of all 19 CO2 traces against NumPy normal streams |
| `screen/` | output of that search and of the rngdetect CPU screen of the 0.1 mA cm⁻² trace |
| `requirements.txt` | Python packages |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
python make_overlays.py   # first downloads what it reads into sources/ (fetch_sources.py)
cd rngdetect_replay_kit && python replay.py
```

**Funding stated** (Funding). "This research was supported by the National Key R&D Program of China (2022YFB2502104 (P. He)), the National Natural Science Foundation of China (22179059 (P. He), 92372201(H. Zhou), 22239002 (H. Zhou), 22409085 (S. Yang)), the Natural Science Foundation of Jiangsu Province (BK20253019 (P. He), BK20241207 (S. Yang)), Science and Technology Innovation Fund for Emission Peak and Carbon Neutrality of Jiangsu province (BK20231512 (P. He)), Major Science and Technology Project of Jiangsu Province (BG2025026 (S. Yang)) and the Program for Outstanding PhD Candidates of Nanjing University (2025A12 (Y. Wang))."
