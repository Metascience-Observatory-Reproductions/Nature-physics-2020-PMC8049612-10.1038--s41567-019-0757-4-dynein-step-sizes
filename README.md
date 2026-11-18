# Reproducing data in "Dynein Harnesses Active Fluctuations of Microtubules for Faster Movement" with a random number generator

**Summary**

- All **5,098** values in the 13 force columns of the source-data sheet `S. Fig 4b` (the "Step size distribution" data of Extended Data Fig. 4b) are reproduced by one run of NumPy's legacy generator, seed 5489 (MATLAB's default stream): 5,098 of 5,098 values, equal to within 5.7e-14.
- The recipe is a single program drawing in order: skip 6,804 uniform draws, then for each force column (-1.4 pN first, 12.5 pN last) and each 2-unit-wide bin, ascending, draw one uniform number per value in that bin and write `lo + 2 * u`. The 5,098 draws are consecutive (0-based stream positions 6804-11901).
- The paper presents these columns as measured data: "Step size distribution of dynein under assisting and hindering forces" (Extended Data Fig. 4 legend). Nothing in the article says the values were simulated, resampled or generated.
- The number of values per column equals the legend's list of n for all 13 columns (5,098 steps in total).
- The workbook's typed "mean" cells differ from the means of the columns above them in 5 of 13 columns, by 0.05-0.11 (see observation 4).

## Paper

Yasin Ezber, Vladislav Belyy, Sinan Can, Ahmet Yildiz. "Dynein Harnesses Active Fluctuations of Microtubules for Faster Movement". *Nature Physics* 16, 312-316 (2020).
DOI: [10.1038/s41567-019-0757-4](https://doi.org/10.1038/s41567-019-0757-4) · Europe PMC: [PMC8049612](https://europepmc.org/article/PMC/PMC8049612) (author manuscript NIHMS1543378).

## Dataset

The values are in the supplementary source-data workbook `NIHMS1543378-supplement-source_data7.xlsx`, sheet `S. Fig 4b` (cells B2:N493, plus typed `mean` and `s.e.` rows). The header row holds 13 forces in pN (12.5, 8.4, 5.6, 4.9, 4.2, 3.5, 2.8, 2.1, 1.4, 0.7, -0.7, -1.05, -1.4); each column holds 291-492 values between about -40 and +40. The sheet is labelled "S. Fig 4b" in the source data; the article's Extended Data Fig. 4b legend reads:

> "b. Step size distribution of dynein under assisting and hindering forces (n = 447, 428, 492, 430, 440, 460, 442, 291, 314, 381, 335, 298, 340 steps from hindering to assisting forces)." (Extended Data Fig. 4)

Other statements (Methods and Results):

> "For step size analysis, trajectories were downsampled to 100 Hz, and fit to a step finding algorithm using the Schwartz Information Criterion". (Methods)
>
> "The average step size in ATP at a given force (d(F)) is measured from individual trajectories under constant load (Extended Data 4)." (Results)
>
> "The data represented in Figures 1–4, and Extended Data 2, 3, 4, and 6 are available as source data in Supplementary Data." (Data Availability)
>
> "Traces were recorded at 5 kHz, downsampled to 500 Hz and visualized using custom software written in MATLAB." (Methods, Data Analysis)

The article's text mentions no simulation, resampling or generated step sizes for these data, and states: "Software and code used in this study are available from the corresponding author upon request." (Code Availability). I did not find the Supplementary Fig. 4 legend itself in the files available here (the supplementary PDF holds the Supplementary Notes only), so the reading of the sheet as the data of Extended Data Fig. 4b rests on the sheet name, the force-labelled columns, and the exact agreement of the column sizes with the legend (observation 2).

## Finding

```matlab
rng('default');                      % Mersenne Twister, seed 5489
rand(6804, 1);                       % 6,804 draws before the first value of the sheet (not explained)
for force = [-1.4 -1.05 -0.7 0.7 1.4 2.1 2.8 3.5 4.2 4.9 5.6 8.4 12.5]
    for lo = -40:2:38                % bins of width 2, ascending
        n = number of values the published column has in [lo, lo+2);
        x = lo + 2 * rand(n, 1);     % these n values appear in the column
    end
end
```

- Each column is ordered by bin (lowest bin first); inside a bin the values are in draw order, not sorted. Only the bin counts are taken from the published column; the numbers themselves are the generator's output.
- The 13 columns use consecutive stretches of one stream, in the order of ascending force, which is the reverse of the sheet's left-to-right order: -1.4 pN uses draws 6804-7250 and 12.5 pN uses draws 11562-11901. No draw is skipped or reused between columns or bins.
- Values range from -40 to +40; the within-bin position `(value - lo) / 2` is the raw uniform draw.
- The paper does not say the values were simulated, resampled or randomly generated.

`python replay.py` (NumPy only) rewrites `compare.csv` and ends with:

```
5098 of 5098 values reproduced.
```

`octave --no-gui --quiet replay.m` (or MATLAB, which needs no state file) ends with `5098 of 5098 values reproduced in MATLAB/Octave.`

Agreement is to the 15 significant digits the workbook stores: 260 values are identical doubles, 4,667 agree within half a unit of the 15th digit, and the largest difference is 5.7e-14 (observation 1).

## Published vs generated values

First two and last value of five of the 13 columns (all 5,098 are in `compare.csv`, with `<force>_published`, `<force>_generated`, `<force>_diff`):

<table>
<tr><th>force column (pN)</th><th>sheet row</th><th>published</th><th>generated (13 decimals)</th><th>diff</th></tr>
<tr><td>-1.4</td><td>2</td><td>-37.9125532022607</td><td>-37.9125532022607</td><td>2.13e-14</td></tr>
<tr><td>-1.4</td><td>3</td><td>-34.4041523466538</td><td>-34.4041523466538</td><td>-2.84e-14</td></tr>
<tr><td colspan="5">&hellip;</td></tr>
<tr><td>-1.4</td><td>448</td><td>38.1674002099813</td><td>38.1674002099813</td><td>-2.84e-14</td></tr>
<tr><td>0.7</td><td>2</td><td>-37.9134004276618</td><td>-37.9134004276618</td><td>-3.55e-14</td></tr>
<tr><td>0.7</td><td>3</td><td>-37.6394757320626</td><td>-37.6394757320626</td><td>7.11e-15</td></tr>
<tr><td colspan="5">&hellip;</td></tr>
<tr><td>0.7</td><td>431</td><td>39.2432011349065</td><td>39.2432011349065</td><td>2.84e-14</td></tr>
<tr><td>2.8</td><td>2</td><td>-36.9769690307127</td><td>-36.9769690307127</td><td>-4.26e-14</td></tr>
<tr><td>2.8</td><td>3</td><td>-35.9171384850956</td><td>-35.9171384850956</td><td>-1.42e-14</td></tr>
<tr><td colspan="5">&hellip;</td></tr>
<tr><td>2.8</td><td>443</td><td>35.2130535453372</td><td>35.2130535453372</td><td>-7.11e-15</td></tr>
<tr><td>5.6</td><td>2</td><td>-35.8579596835781</td><td>-35.8579596835781</td><td>7.11e-15</td></tr>
<tr><td>5.6</td><td>3</td><td>-34.5793877949722</td><td>-34.5793877949722</td><td>-2.13e-14</td></tr>
<tr><td colspan="5">&hellip;</td></tr>
<tr><td>5.6</td><td>336</td><td>32.8395116796928</td><td>32.8395116796928</td><td>-7.11e-15</td></tr>
<tr><td>12.5</td><td>2</td><td>-36.6425944195583</td><td>-36.6425944195583</td><td>-2.84e-14</td></tr>
<tr><td>12.5</td><td>3</td><td>-37.7368796336877</td><td>-37.7368796336877</td><td>2.13e-14</td></tr>
<tr><td colspan="5">&hellip;</td></tr>
<tr><td>12.5</td><td>341</td><td>35.6962596674175</td><td>35.6962596674175</td><td>4.26e-14</td></tr>
</table>

## Supporting observations (`python checks.py`)

1. **Order-free lookup.** Without assuming any order, all 5,098 values equal `lo + 2 * u` for some draw of the seed-5489 stream; their draw numbers run 6804 to 11901 in steps of +1. Five other seeds (0, 1, 42, 2020, 12345) match 0 of 5,098. The differences from the generated values are largest 5.7e-14; 60 values differ by more than one unit of the 15th digit, all of them small values (|value| up to 1.00).
2. **Column sizes.** The 13 columns hold 447, 428, 492, 430, 440, 460, 442, 291, 314, 381, 335, 298, 340 values from -1.4 pN to 12.5 pN, identical to the n list in the Extended Data Fig. 4b legend.
3. **Layout.** In all 13 columns the values are in ascending order of 2-unit bin (34-39 bins used per column), with 131-233 downward steps inside bins per column, so the order inside a bin is not sorted.
4. **Typed summary rows.** The `mean` and `s.e.` rows are typed numbers, not formulas. The mean of the 447 values at -1.4 pN is 14.84 against 14.9 in the sheet; at -0.7 pN 11.89 against 12; at 3.5, 4.2 and 5.6 pN -3.65, -5.64, -6.55 against -3.7, -5.7, -6.6. The other 8 means and 11 of 13 s.e. agree within half a printed unit (the two others, at -1.05 and 2.8 pN, differ by 0.006 or less).
5. **Another sheet of the same source data.** Sheet `S. Fig 3b` (no ATP, same layout, 20 columns) has no value of this form (0 of 4,709), and its columns for 2.25 and 1.5 pN are identical cell for cell, as are those for -5.25 and -6 pN. Its column sizes differ from the Extended Data Fig. 3b legend's n list at 3 of 20 positions (211, 203, 208 in the sheet against 233, 208, 265 in the legend). This needs the downloaded workbook in `sources/`.

## Not explained

- **The 6,804 draws before the sheet.** The stream is positioned at 6804 when the first value is drawn. No match to the seed-5489 stream was found in the other source-data workbooks that were screened (see below), so what the program drew first is unknown.
- **Differences of up to 5.7e-14.** 431 of the 5,098 values (8.5%) differ from the generated value by more than half a unit of the 15th digit, and 60 by more than one unit. This could be floating-point noise from computing the bin edge or from a unit conversion; I did not find which.
- **Why the column values lie uniformly inside bins.** The bin counts could be those of the histogram in Extended Data Fig. 4b, with individual values then generated inside each bin. That is only a hypothesis; I did not compare the counts with the figure.
- **The typed means.** The five means that differ from the columns by 0.05-0.11 may come from the original, unbinned step sizes; this is not checked.

## Open checks

- Compare the 13 bin-count profiles with the histograms in Extended Data Fig. 4b (the figure is an image).
- Ask what the first 6,804 draws were used for, and whether the unbinned step sizes exist.
- Screen the two large workbooks (`source_data1`, `source_data5`, raw and binned trace data) and finish `source_data2` and `source_data6`; the CPU screens ran out of time (see "Other workbooks").
- No earlier version (thesis, preprint) of the work was searched for.

## Other workbooks

`rngdetect screen` (CPU, default matchers, JSON in `screen/`) was run on the other source-data workbooks of this article: `source_data3` (Figures 3d, 3f), `source_data4` (Figures 4c, 4f) and `source_data8` (S. Figs 6b, 6d) finished with 0 hits; `source_data2` (Figures 2b, 2c) and `source_data6` (S. Fig 3b) stopped at the 600 s limit with 0 hits so far, so they are only partly screened; `source_data1` and `source_data5` were not screened. "0 hits" means no sequence reached the screen's evidence threshold; it is not a proof that no value comes from a generator.

## Technical notes

- `numpy.random.RandomState(5489).random_sample()` and MATLAB's `rand` after `rng('default')` give the same doubles: each uses two 32-bit Mersenne Twister words, so the 6,804 skipped draws are 13,608 words. Stream positions in this README are 0-based draw numbers (the first draw is position 0).
- `replay.py` skips draws with `random_sample(6804)`, then calls `random_sample(n)` once per non-empty bin; `checks.py` does not use that order and looks each value up in the first 20,000 draws instead.
- `replay.py` accepts a difference of at most 1e-13 per value. The bin of each published value is `2 * floor(value / 2)`.

## Status

- Found with `rngdetect` version 0.1.0 (PMC Open Access supplementary-spreadsheet screen, 2026-11-14).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- This repository documents a reproducible numerical match; it does not establish how or why the values entered the paper.

## About this reproduction

> This repository documents one paper. A short script reproduces values that the paper
> presents as data or results exactly from a standard random-number generator with a
> well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the
> authors probably used that language), so you do not need to trust any detection tool: run
> them and compare the output with the published values.
>
> The match was replayed independently and reviewed against the paper's text. The scripts and
> this write-up were prepared with AI assistance (Claude Sonnet 5.5); `replay.py` fails unless every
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
| F1B1 | NIHMS1543378-supplement-source_data7.xlsx [S. Fig 4b], column '-0.7' | `np.random.seed(5489)`, then `14 + 2 * np.random.random_sample(7968)` | `rng('default')`, then `14 + 2 * rand(7968, 1)` | 7916–7967 | 52 of 52 |
| F1B2 | NIHMS1543378-supplement-source_data7.xlsx [S. Fig 4b], column '-0.7' | `np.random.seed(5489)`, then `16 + 2 * np.random.random_sample(8018)` | `rng('default')`, then `16 + 2 * rand(8018, 1)` | 7968–8017 | 50 of 50 |
| F1B3 | NIHMS1543378-supplement-source_data7.xlsx [S. Fig 4b], column '-1.4' | `np.random.seed(5489)`, then `16 + 2 * np.random.random_sample(7047)` | `rng('default')`, then `16 + 2 * rand(7047, 1)` | 7005–7046 | 42 of 42 |
| F1B4 | NIHMS1543378-supplement-source_data7.xlsx [S. Fig 4b], column '-1.05' | `np.random.seed(5489)`, then `12 + 2 * np.random.random_sample(7470)` | `rng('default')`, then `12 + 2 * rand(7470, 1)` | 7429–7469 | 41 of 41 |
| F1B5 | NIHMS1543378-supplement-source_data7.xlsx [S. Fig 4b], column '0.7' | `np.random.seed(5489)`, then `22 + 2 * np.random.random_sample(8525)` | `rng('default')`, then `22 + 2 * rand(8525, 1)` | 8484–8524 | 41 of 41 |
| F1B6 | NIHMS1543378-supplement-source_data7.xlsx [S. Fig 4b], column '-1.05' | `np.random.seed(5489)`, then `16 + 2 * np.random.random_sample(7535)` | `rng('default')`, then `16 + 2 * rand(7535, 1)` | 7495–7534 | 40 of 40 |
| F1B7 | NIHMS1543378-supplement-source_data7.xlsx [S. Fig 4b], column '-1.4' | `np.random.seed(5489)`, then `14 + 2 * np.random.random_sample(7005)` | `rng('default')`, then `14 + 2 * rand(7005, 1)` | 6965–7004 | 40 of 40 |
| F1B8 | NIHMS1543378-supplement-source_data7.xlsx [S. Fig 4b], column '-1.4' | `np.random.seed(5489)`, then `18 + 2 * np.random.random_sample(7085)` | `rng('default')`, then `18 + 2 * rand(7085, 1)` | 7047–7084 | 38 of 38 |
| F1B9 | NIHMS1543378-supplement-source_data7.xlsx [S. Fig 4b], column '2.8' | `np.random.seed(5489)`, then `16 + 2 * np.random.random_sample(9844)` | `rng('default')`, then `16 + 2 * rand(9844, 1)` | 9808–9843 | 36 of 36 |
| F1B10 | NIHMS1543378-supplement-source_data7.xlsx [S. Fig 4b], column '-0.7' | `np.random.seed(5489)`, then `18 + 2 * np.random.random_sample(8053)` | `rng('default')`, then `18 + 2 * rand(8053, 1)` | 8018–8052 | 35 of 35 |
| F1B11 | NIHMS1543378-supplement-source_data7.xlsx [S. Fig 4b], column '0.7' | `np.random.seed(5489)`, then `12 + 2 * np.random.random_sample(8386)` | `rng('default')`, then `12 + 2 * rand(8386, 1)` | 8351–8385 | 35 of 35 |
| F1B12 | NIHMS1543378-supplement-source_data7.xlsx [S. Fig 4b], column '-0.7' | `np.random.seed(5489)`, then `12 + 2 * np.random.random_sample(7916)` | `rng('default')`, then `12 + 2 * rand(7916, 1)` | 7882–7915 | 34 of 34 |
| F1B13 | NIHMS1543378-supplement-source_data7.xlsx [S. Fig 4b], column '-1.4' | `np.random.seed(5489)`, then `20 + 2 * np.random.random_sample(7119)` | `rng('default')`, then `20 + 2 * rand(7119, 1)` | 7085–7118 | 34 of 34 |
| F1B14 | NIHMS1543378-supplement-source_data7.xlsx [S. Fig 4b], column '2.1' | `np.random.seed(5489)`, then `24 + 2 * np.random.random_sample(9452)` | `rng('default')`, then `24 + 2 * rand(9452, 1)` | 9419–9451 | 33 of 33 |
| F1B15 | NIHMS1543378-supplement-source_data7.xlsx [S. Fig 4b], column '1.4' | `np.random.seed(5489)`, then `16 + 2 * np.random.random_sample(8874)` | `rng('default')`, then `16 + 2 * rand(8874, 1)` | 8841–8873 | 33 of 33 |
| F1B16 | NIHMS1543378-supplement-source_data7.xlsx [S. Fig 4b], column '1.4' | `np.random.seed(5489)`, then `24 + 2 * np.random.random_sample(8969)` | `rng('default')`, then `24 + 2 * rand(8969, 1)` | 8936–8968 | 33 of 33 |
| F1B17 | NIHMS1543378-supplement-source_data7.xlsx [S. Fig 4b], column '5.6' | `np.random.seed(5489)`, then `-8 + 2 * np.random.random_sample(11118)` | `rng('default')`, then `-8 + 2 * rand(11118, 1)` | 11086–11117 | 32 of 32 |
| F1B18 | NIHMS1543378-supplement-source_data7.xlsx [S. Fig 4b], column '-1.05' | `np.random.seed(5489)`, then `6 + 2 * np.random.random_sample(7385)` | `rng('default')`, then `6 + 2 * rand(7385, 1)` | 7354–7384 | 31 of 31 |
| F1B19 | NIHMS1543378-supplement-source_data7.xlsx [S. Fig 4b], column '1.4' | `np.random.seed(5489)`, then `22 + 2 * np.random.random_sample(8936)` | `rng('default')`, then `22 + 2 * rand(8936, 1)` | 8905–8935 | 31 of 31 |
| F1B20 | NIHMS1543378-supplement-source_data7.xlsx [S. Fig 4b], column '-0.7' | `np.random.seed(5489)`, then `6 + 2 * np.random.random_sample(7831)` | `rng('default')`, then `6 + 2 * rand(7831, 1)` | 7801–7830 | 30 of 30 |
| F1B21 | NIHMS1543378-supplement-source_data7.xlsx [S. Fig 4b], column '-1.05' | `np.random.seed(5489)`, then `4 + 2 * np.random.random_sample(7354)` | `rng('default')`, then `4 + 2 * rand(7354, 1)` | 7324–7353 | 30 of 30 |
| F1B22 | NIHMS1543378-supplement-source_data7.xlsx [S. Fig 4b], column '-1.05' | `np.random.seed(5489)`, then `18 + 2 * np.random.random_sample(7565)` | `rng('default')`, then `18 + 2 * rand(7565, 1)` | 7535–7564 | 30 of 30 |
| F1B23 | NIHMS1543378-supplement-source_data7.xlsx [S. Fig 4b], column '2.8' | `np.random.seed(5489)`, then `14 + 2 * np.random.random_sample(9808)` | `rng('default')`, then `14 + 2 * rand(9808, 1)` | 9778–9807 | 30 of 30 |
| F1B24 | NIHMS1543378-supplement-source_data7.xlsx [S. Fig 4b], column '2.1' | `np.random.seed(5489)`, then `18 + 2 * np.random.random_sample(9382)` | `rng('default')`, then `18 + 2 * rand(9382, 1)` | 9352–9381 | 30 of 30 |
| F1B25 | NIHMS1543378-supplement-source_data7.xlsx [S. Fig 4b], column '1.4' | `np.random.seed(5489)`, then `-8 + 2 * np.random.random_sample(8723)` | `rng('default')`, then `-8 + 2 * rand(8723, 1)` | 8693–8722 | 30 of 30 |
| F1B26 | NIHMS1543378-supplement-source_data7.xlsx [S. Fig 4b], column '4.9' | `np.random.seed(5489)`, then `-8 + 2 * np.random.random_sample(10772)` | `rng('default')`, then `-8 + 2 * rand(10772, 1)` | 10743–10771 | 29 of 29 |
| F1B27 | NIHMS1543378-supplement-source_data7.xlsx [S. Fig 4b], column '0.7' | `np.random.seed(5489)`, then `14 + 2 * np.random.random_sample(8415)` | `rng('default')`, then `14 + 2 * rand(8415, 1)` | 8386–8414 | 29 of 29 |
| F1B28 | NIHMS1543378-supplement-source_data7.xlsx [S. Fig 4b], column '0.7' | `np.random.seed(5489)`, then `24 + 2 * np.random.random_sample(8554)` | `rng('default')`, then `24 + 2 * rand(8554, 1)` | 8525–8553 | 29 of 29 |
| F1B29 | NIHMS1543378-supplement-source_data7.xlsx [S. Fig 4b], column '2.1' | `np.random.seed(5489)`, then `-8 + 2 * np.random.random_sample(9194)` | `rng('default')`, then `-8 + 2 * rand(9194, 1)` | 9166–9193 | 28 of 28 |
| F1B30 | NIHMS1543378-supplement-source_data7.xlsx [S. Fig 4b], column '2.1' | `np.random.seed(5489)`, then `8 + 2 * np.random.random_sample(9272)` | `rng('default')`, then `8 + 2 * rand(9272, 1)` | 9244–9271 | 28 of 28 |
| F1B31 | NIHMS1543378-supplement-source_data7.xlsx [S. Fig 4b], column '0.7' | `np.random.seed(5489)`, then `16 + 2 * np.random.random_sample(8443)` | `rng('default')`, then `16 + 2 * rand(8443, 1)` | 8415–8442 | 28 of 28 |
| F1B32 | NIHMS1543378-supplement-source_data7.xlsx [S. Fig 4b], column '-0.7' | `np.random.seed(5489)`, then `10 + 2 * np.random.random_sample(7882)` | `rng('default')`, then `10 + 2 * rand(7882, 1)` | 7856–7881 | 26 of 26 |
| F1B33 | NIHMS1543378-supplement-source_data7.xlsx [S. Fig 4b], column '-0.7' | `np.random.seed(5489)`, then `22 + 2 * np.random.random_sample(8104)` | `rng('default')`, then `22 + 2 * rand(8104, 1)` | 8078–8103 | 26 of 26 |
| F1B34 | NIHMS1543378-supplement-source_data7.xlsx [S. Fig 4b], column '-1.4' | `np.random.seed(5489)`, then `6 + 2 * np.random.random_sample(6921)` | `rng('default')`, then `6 + 2 * rand(6921, 1)` | 6895–6920 | 26 of 26 |
| F1B35 | NIHMS1543378-supplement-source_data7.xlsx [S. Fig 4b], column '2.8' | `np.random.seed(5489)`, then `12 + 2 * np.random.random_sample(9778)` | `rng('default')`, then `12 + 2 * rand(9778, 1)` | 9752–9777 | 26 of 26 |
| F1B36 | NIHMS1543378-supplement-source_data7.xlsx [S. Fig 4b], column '-0.7' | `np.random.seed(5489)`, then `4 + 2 * np.random.random_sample(7801)` | `rng('default')`, then `4 + 2 * rand(7801, 1)` | 7776–7800 | 25 of 25 |
| F1B37 | NIHMS1543378-supplement-source_data7.xlsx [S. Fig 4b], column '-0.7' | `np.random.seed(5489)`, then `8 + 2 * np.random.random_sample(7856)` | `rng('default')`, then `8 + 2 * rand(7856, 1)` | 7831–7855 | 25 of 25 |
| F1B38 | NIHMS1543378-supplement-source_data7.xlsx [S. Fig 4b], column '-0.7' | `np.random.seed(5489)`, then `20 + 2 * np.random.random_sample(8078)` | `rng('default')`, then `20 + 2 * rand(8078, 1)` | 8053–8077 | 25 of 25 |
| F1B39 | NIHMS1543378-supplement-source_data7.xlsx [S. Fig 4b], column '-1.05' | `np.random.seed(5489)`, then `14 + 2 * np.random.random_sample(7495)` | `rng('default')`, then `14 + 2 * rand(7495, 1)` | 7470–7494 | 25 of 25 |
| F1B40 | NIHMS1543378-supplement-source_data7.xlsx [S. Fig 4b], column '-1.4' | `np.random.seed(5489)`, then `4 + 2 * np.random.random_sample(6895)` | `rng('default')`, then `4 + 2 * rand(6895, 1)` | 6870–6894 | 25 of 25 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
- **MATLAB.** `rng(seed); rand` gives the same stream as NumPy's `RandomState(seed).random_sample`;
  `rng('default')` is seed 5489. `replay.m` runs in MATLAB and in GNU Octave (Octave loads the
  MT19937 state file).
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `Nature-physics-2020-PMC8049612-10.1038--s41567-019-0757-4-dynein-step-sizes.csv` | the sheet `S. Fig 4b` transcribed (15 significant digits as stored), with the paper's column names |
| `replay.py` | NumPy-only regeneration of all 5,098 values; writes `compare.csv`; exits non-zero on any mismatch |
| `replay.m`, `mt19937_seed5489_state.txt` | the same recipe in MATLAB / GNU Octave |
| `checks.py` | order-free lookup, control seeds, column sizes, layout, typed summary rows, S. Fig 3b comparison |
| `compare.csv` | published, generated, diff for every value |
| `screen/` | saved `rngdetect screen` output for source_data2, 3, 4, 6, 8 (see "Other workbooks") |
| `requirements.txt` | `numpy` (`openpyxl` only for the optional part of `checks.py`) |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, `replay.m` (MATLAB/Octave), and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
octave --no-gui --quiet replay.m
cd rngdetect_replay_kit && python replay.py && octave --no-gui --quiet replay.m
```

**Funding stated** (Acknowledgments). "This work was funded by grants from the NIH (GM094522), and NSF (MCB-1055017, MCB-1617028) to A.Y. and an NSF Graduate Research Fellowship (DGE 11064000) to V.B."

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.
