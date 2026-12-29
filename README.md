# Reproducing data in "Buried stochastic interfaces enabling depth-multiplexed optical physical unclonable functions" with a random number generator

**Summary**

- The Source Data workbook gives Fig. 4b as two columns of 200 normalized Hamming distances, "Inter-device (impostor)" and "Intra-device (genuine)", and Supplementary Fig. 8g as 100 "Randomness score" values. All 500 values equal normal draws from NumPy's `np.random.default_rng`: `normal(0.5, 0.05, 200)` after seed 2025 (impostor), `normal(0.02, 0.006, 200)` after 200 earlier draws from seed 42 (genuine), and `normal(0.95, 0.025, 100)` after seed 7 (randomness score, with the one draw above 1 printed as 1).
- The paper presents Fig. 4b as measured verification results: "Genuine distances compared queries with the matching template; impostor distances used non-matching templates" (Methods). Supplementary Fig. 8g is "a morphology-based randomness score computed from 100 AFM topographies of the first buried interface". No sentence in the article, the Supplementary Information or the authors' code says these values were simulated.
- The published histograms plot exactly these values: every bar of Fig. 4b (52 impostor and 7 genuine bins) and of Supplementary Fig. 8g (20 bins) is within half a count of the file's count in bins 0.006 wide.
- The Fig. 4b impostor values have SD 0.0557. The paper's all-pairs inter-device Hamming distance (Fig. 4g, 8128 values) has SD 0.0060, and 57 of the 200 Fig. 4b impostor values lie below the paper's verifier threshold τ = 0.4705.

## Paper

Taeyeong Kim, Kibum Jung and Jungchul Lee, "Buried stochastic interfaces enabling depth-multiplexed optical physical unclonable functions", *Nature Communications* 17, article 12109 (2026). DOI: [10.1038/s41467-026-79605-3](https://doi.org/10.1038/s41467-026-79605-3). Europe PMC: [PMC13816937](https://europepmc.org/article/PMC/PMC13816937).

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## How to reproduce

1. **Find the published values.** Open the article at https://doi.org/10.1038/s41467-026-79605-3 and download the "Source data" file under Supplementary information (`41467_2026_79605_MOESM5_ESM.xlsx`; the same file is in the PMC Open Access copy, PMC13816937). The values are in:
   - sheet `Fig.4b`, column `Inter-device (impostor)`, cells A2:A201, and column `Intra-device (genuine)`, cells B2:B201;
   - sheet `Fig.S8g`, column `Randomness score`, cells A2:A101.

   `fig4b_source_data.csv` and `figS8_source_data.csv` in this repository transcribe those sheets (with the sheet row of each value; the second file also holds sheet `Fig.S8j`), so you can check them against the workbook.
2. **Get the code.**
   ```
   git clone https://github.com/Metascience-Observatory-Reproductions/Nature-Communications-2026-PMC13816937-10.1038--s41467-026-79605-3-puf-hamming-distances.git
   cd Nature-Communications-2026-PMC13816937-10.1038--s41467-026-79605-3-puf-hamming-distances
   ```
3. **Install.** You need Python 3. Then run:
   ```
   pip install -r requirements.txt
   ```
   The replay uses NumPy's `np.random.default_rng` (PCG64 with NumPy's ziggurat normal sampler), which NumPy keeps stable across versions.
4. **Run the replay.**
   ```
   python replay.py
   ```
   It prints:
   ```
   Source Data file 41467_2026_79605_MOESM5_ESM.xlsx, NumPy default_rng (PCG64)
   Fig.4b "Inter-device (impostor)" (A2:A201): 200 of 200 reproduced by default_rng(2025) draws 0-199; rounded cells differ by at most 5.00e-06
   Fig.4b "Intra-device (genuine)" (B2:B201): 200 of 200 reproduced by default_rng(42) draws 200-399; rounded cells differ by at most 4.99e-05
   Fig.S8g "Randomness score" (A2:A101): 100 of 100 reproduced by default_rng(7) draws 0-99; 1 value above 1 printed as 1; rounded cells differ by at most 4.99e-06

   500 of 500 published values reproduced.
   ```
   Success means the last line reads `500 of 500 published values reproduced` and the exit status is 0. It also writes `compare.csv`, with the published value, the generated value and their difference for every cell.
5. **Check it by hand, without this repository's code.** Paste this into a Python session that has NumPy:
   ```python
   import numpy as np
   rng = np.random.default_rng(2025)
   print(np.round(rng.normal(0.5, 0.05, 4), 5))     # Fig.4b impostor
   rng = np.random.default_rng(42)
   rng.normal(size=200)                             # draws 0-199, not in the paper
   print(np.round(rng.normal(0.02, 0.006, 4), 4))   # Fig.4b genuine
   rng = np.random.default_rng(7)
   print(np.round(rng.normal(0.95, 0.025, 4), 5))   # Fig.S8g
   ```
   It prints:
   ```
   [0.38894 0.5013  0.47305 0.44354]
   [0.022  0.0284 0.0205 0.0239]
   [0.95003 0.95747 0.94315 0.92774]
   ```
   These are sheet `Fig.4b` cells A2–A5 (0.38894, 0.5013, 0.47305, 0.44354) and B2–B5 (0.022, 0.0284, 0.0205, 0.0239), and sheet `Fig.S8g` cells A2–A5 (0.95003, 0.95747, 0.94315, 0.92774).

## Dataset

- **Fig. 4b.** Caption: "b Genuine–impostor Hamming-distance distributions under the enrollment–verification protocol. Repeated genuine readouts remain tightly clustered near zero, whereas non-matching device responses are centered near 0.5, demonstrating high readout reliability and a large authentication margin."
- Results ("Cryptographic key extraction and spoofing-resilient authentication"): "Under the enrollment–verification protocol, repeated query readouts compared with their corresponding enrolled templates yield genuine Hamming distances tightly clustered near zero, whereas comparisons with non-matching device templates yield impostor Hamming distances centered near 0.5."
- Methods ("Enrollment, verification, ROC analysis, and pre-ECC response-budget accounting"): "For authentication, each device was measured five times per gate at enrollment, and a template was formed by majority voting in quantized-symbol space. Genuine distances compared queries with the matching template; impostor distances used non-matching templates. Equal-sized genuine/impostor sets were used only to visualize baseline verifier separation".
- **Supplementary Fig. 8g** (Supplementary Information, `41467_2026_79605_MOESM1_ESM.pdf`, caption of Supplementary Figure 8): "(g) Distribution of a morphology-based randomness score computed from 100 AFM topographies of the first buried interface, with values clustered near unity." The caption adds: "The scores in panels g and j are descriptive morphology statistics, rather than estimates of cryptographic min-entropy or evidence of strict statistical independence."
- Data availability: "Source data are provided with this paper." Code availability: "The code used in this study is provided in the accompanying supplementary files."
- **Disclosure.** The paper's simulations are phase-field and optical models and a Monte Carlo analysis of process-tolerant pass probabilities (Supplementary Fig. 1c–f); its random seeds are those of the generative-spoofing model training ("Model weights were independently initialized and trained for each reported model-training run using the specified random seeds", Methods; seeds 0–4 in the Supplementary Information). The authors' code (Supplementary Software 1, `41467_2026_79605_MOESM3_ESM.zip`) uses `np.random.default_rng` only for bootstrap resampling and training-subset order, draws normal numbers only with `torch.randn` (the latent noise of the generative spoofing model), and contains none of the seeds 2025, 42 or 7. No passage describes the Fig. 4b or Supplementary Fig. 8g values as simulated.

## Finding

The complete program, in the order of the draws:

```python
import numpy as np

# Fig. 4b, sheet Fig.4b, column "Inter-device (impostor)", cells A2:A201
rng = np.random.default_rng(2025)
impostor = rng.normal(0.5, 0.05, 200)
impostor = np.round(impostor, 5)

# Fig. 4b, sheet Fig.4b, column "Intra-device (genuine)", cells B2:B201
rng = np.random.default_rng(42)
first_draws = rng.normal(size=200)            # draws 0-199: not found in the paper
genuine = rng.normal(0.02, 0.006, 200)        # draws 200-399
genuine = np.round(genuine, 4)

# Supplementary Fig. 8g, sheet Fig.S8g, column "Randomness score", cells A2:A101
rng = np.random.default_rng(7)
score = rng.normal(0.95, 0.025, 100)
score = np.minimum(score, 1.0)                # draw 49 is 1.0000104; the cell holds 1
score = np.round(score, 5)

for i in range(200):
    print(impostor[i], genuine[i])
for i in range(100):
    print(score[i])
```

- **Distributions.** Impostor: normal, mean 0.5, SD 0.05, printed to 5 decimals. Genuine: normal, mean 0.02, SD 0.006, printed to 4 decimals. Randomness score: normal, mean 0.95, SD 0.025, printed to 5 decimals, with the one draw above 1 (draw 49, cell A51) stored as 1.
- **Stream positions.** Three seeds. The impostor and score columns are the first draws after seeding. The genuine column starts at draw 200 of seed 42, so 200 normal draws came before it from the same generator (see Technical notes); they appear nowhere in the workbook.
- **Derived values.** None: each cell is one draw.
- The paper does not say that these values were simulated.

"How to reproduce" above shows how to run it and check it.

## Published vs generated values

First and last rows of each column, from `compare.csv` (which has all 500).

<table>
<tr><th>sheet</th><th>column</th><th>cell</th><th>seed, draw</th><th>published</th><th>generated (rounded as printed)</th><th>generated (full)</th></tr>
<tr><td>Fig.4b</td><td>Inter-device (impostor)</td><td>A2</td><td>2025, 0</td><td>0.38894</td><td>0.38894</td><td>0.38893730621273115</td></tr>
<tr><td>Fig.4b</td><td>Inter-device (impostor)</td><td>A3</td><td>2025, 1</td><td>0.5013</td><td>0.50130</td><td>0.5012999826324791</td></tr>
<tr><td>Fig.4b</td><td>Inter-device (impostor)</td><td>A4</td><td>2025, 2</td><td>0.47305</td><td>0.47305</td><td>0.4730515489823537</td></tr>
<tr><td colspan="7">&#8942;</td></tr>
<tr><td>Fig.4b</td><td>Inter-device (impostor)</td><td>A200</td><td>2025, 198</td><td>0.51513</td><td>0.51513</td><td>0.5151338674058847</td></tr>
<tr><td>Fig.4b</td><td>Inter-device (impostor)</td><td>A201</td><td>2025, 199</td><td>0.55222</td><td>0.55222</td><td>0.5522244978867347</td></tr>
<tr><td>Fig.4b</td><td>Intra-device (genuine)</td><td>B2</td><td>42, 200</td><td>0.022</td><td>0.0220</td><td>0.022025447292793602</td></tr>
<tr><td>Fig.4b</td><td>Intra-device (genuine)</td><td>B3</td><td>42, 201</td><td>0.0284</td><td>0.0284</td><td>0.028444891167882302</td></tr>
<tr><td>Fig.4b</td><td>Intra-device (genuine)</td><td>B4</td><td>42, 202</td><td>0.0205</td><td>0.0205</td><td>0.020543509441410472</td></tr>
<tr><td colspan="7">&#8942;</td></tr>
<tr><td>Fig.4b</td><td>Intra-device (genuine)</td><td>B200</td><td>42, 398</td><td>0.0232</td><td>0.0232</td><td>0.023180388233608802</td></tr>
<tr><td>Fig.4b</td><td>Intra-device (genuine)</td><td>B201</td><td>42, 399</td><td>0.0158</td><td>0.0158</td><td>0.015771960422780708</td></tr>
<tr><td>Fig.S8g</td><td>Randomness score</td><td>A2</td><td>7, 0</td><td>0.95003</td><td>0.95003</td><td>0.950030753833937</td></tr>
<tr><td>Fig.S8g</td><td>Randomness score</td><td>A3</td><td>7, 1</td><td>0.95747</td><td>0.95747</td><td>0.9574686384377117</td></tr>
<tr><td>Fig.S8g</td><td>Randomness score</td><td>A4</td><td>7, 2</td><td>0.94315</td><td>0.94315</td><td>0.9431465536159445</td></tr>
<tr><td colspan="7">&#8942;</td></tr>
<tr><td>Fig.S8g</td><td>Randomness score</td><td>A51</td><td>7, 49</td><td>1.0</td><td>1 (capped)</td><td>1.0000104136585606</td></tr>
<tr><td colspan="7">&#8942;</td></tr>
<tr><td>Fig.S8g</td><td>Randomness score</td><td>A100</td><td>7, 98</td><td>0.90779</td><td>0.90779</td><td>0.9077948970658364</td></tr>
<tr><td>Fig.S8g</td><td>Randomness score</td><td>A101</td><td>7, 99</td><td>0.89912</td><td>0.89912</td><td>0.8991167763765017</td></tr>
</table>

## Figure 4b and Supplementary Figure 8g compared with the source data

Both panels are histograms in raster images (Fig. 4 is one image in the article PDF; Supplementary Fig. 8 is one image in the Supplementary Information PDF). `make_overlays.py` calibrates each axis on two labelled ticks, reads the top outline of every bar, and compares its height with the number of file values in the same bin (`figure_points.csv`, `figure_comparison.csv`). The bar outlines sit on a grid of edges at 0.004 + 0.006 k (within 0.0006–0.0020 axis units), so the file values are binned on that grid.

| panel | series | file values (reproduced) | bins | bars in figure | non-empty file bins | bins agreeing (±0.5 count) |
|---|---|---|---|---|---|---|
| Fig. 4b | Inter-device (impostor) | 200 (200) | 52 | 41 | 41 | 52 of 52 |
| Fig. 4b | Intra-device (genuine) | 200 (200) | 7 | 6 | 6 | 7 of 7 |
| Suppl. Fig. 8g | Randomness score | 100 (100) | 20 | 18 | 18 | 20 of 20 |

- **Fig. 4b plots the file's values.** Each bar's height, in units of the "Normalized frequency" axis, equals the number of file values in its bin: the median of height minus count is +0.06 (impostor) and +0.01 (genuine); one value is one unit of the axis. The impostor bars at 0.388, 0.442 and 0.592 are partly covered by the fitted curve and were read to about ±0.4.
- **Supplementary Fig. 8g plots the file's values.** All 20 bar heights equal the file's counts (height minus count −0.02 to +0.05). The bar at 1.000–1.006 holds the one capped value.
- **Bin edges.** Nine file values lie exactly on a bin edge (one impostor value, 0.526; seven genuine values; the S8g value 1). The published bars place them as `np.arange(start, stop, 0.006)` edges do after floating-point rounding: 0.526 in the bin below, the others in the bin above (observation 6).
- The left segment of Fig. 4b's broken x axis has one labelled tick (0.0); it is read at the right segment's scale, which puts its bar outlines within 0.0020 of the same grid.

## Figure overlays

The article and its Supplementary Information are licensed CC BY-NC-ND 4.0, which does not allow sharing adapted material, so the overlays on the published panels stay in the local `sources/` folder. The images below replot the source-data histograms (red) with the bar heights measured on the published panels (black dashes); they contain no part of the published images.

![Fig. 4b: source data and the measured published bars](overlays/figure_4b_replot.png)

Fig. 4b of Kim et al. 2026 (CC BY-NC-ND 4.0): bar heights measured from the published panel, drawn with the Source Data histograms.

![Supplementary Fig. 8g: source data and the measured published bars](overlays/figure_S8g_replot.png)

Supplementary Fig. 8g of Kim et al. 2026 (CC BY-NC-ND 4.0): bar heights measured from the published panel, drawn with the Source Data histogram.

## Blocks by seed

One generator (NumPy `default_rng`, PCG64) and three seeds, one block each.

| seed | generator | blocks | cells | draws used | where |
|---|---|---|---|---|---|
| 2025 | NumPy `default_rng` (PCG64), normal | 1 | 200 | 0–199 | sheet Fig.4b, "Inter-device (impostor)", A2:A201 |
| 42 | NumPy `default_rng` (PCG64), normal | 1 | 200 | 200–399 | sheet Fig.4b, "Intra-device (genuine)", B2:B201 |
| 7 | NumPy `default_rng` (PCG64), normal | 1 | 100 | 0–99 | sheet Fig.S8g, "Randomness score", A2:A101 |
| **total** | | **3** | **500** | | |

Draws 0–199 of seed 42 are used by no cell; the two Fig. 4b columns come from different seeds although they are drawn in the same panel.

## Supporting observations (`python checks.py`)

1. **Printed precision.** Every impostor and S8g value has at most 5 decimals and every genuine value at most 4 (impostor: 186 with 5, 12 with 4, 2 with 3; genuine: 178 with 4, 21 with 3, 1 with 2), as rounding the draws leaves them.
2. **One capped value.** Fig.S8g cell A51 holds the integer 1; its draw is 1.0000104. No other score exceeds 1 (the next largest is 0.98809).
3. **Summaries.** Impostor mean 0.4983, SD 0.0557; genuine mean 0.0201, SD 0.0061; S8g mean 0.9457, SD 0.0220.
4. **Inter-device spread.** The abstract and Fig. 4g report "an inter-device Hamming distance of 0.5011 ± 0.0060 (mean ± s.d.)". Sheet Fig.4g (`fig4g_source_data.csv`, 8128 values) has mean 0.5011 and SD 0.0060. The Fig. 4b impostor values have an SD 9.2 times larger; 70 lie below and 72 above the Fig. 4g range (0.48132–0.52049). The paper describes the Fig. 4b sets as a separate, equal-sized visualisation.
5. **Threshold.** The verifier threshold τ = 0.4705 was "calibrated from measured impostors" at an FPR of 10⁻³ (Results). 57 of the 200 Fig. 4b impostor distances (0.285) are below it.
6. **Values on bin edges.** Nine values lie exactly on an edge of the 0.006 grid; `np.arange` edges place them as the published bars do.
7. **Figure comparison.** The table above: 52 of 52, 7 of 7 and 20 of 20 bins agree.
8. **Bar heights minus file counts** (axis units, non-empty bins): impostor median +0.06 (−0.04 to +0.36, the largest where the fitted curve covers a bar top); genuine +0.01 (−0.10 to +0.09); S8g +0.01 (−0.02 to +0.05).
9. **Fig. S8j** (100 values, mean 0.9550, SD 0.0181) is not reproduced; see "Not explained".

## Not explained

- **Supplementary Fig. 8j** ("the morphology-based randomness score computed from 100 AFM topographies of the second buried interface"): no generator reproduces it. The `rngdetect` screen of the column (`screen/figS8j_screen_result.json`, 31 generator families, 1,105 seeds) has no hit, and neither did the original screen of the whole workbook (2,006 sequences tested, 3 matched).
- **Draws 0–199 of seed 42.** The genuine column follows 200 normal draws from the same generator. None of the workbook's columns or rows matches them (mapped to any mean and SD); what they were used for is not known.
- **The fitted curves** in Fig. 4b (a Gaussian over each histogram) were not measured or compared with the file.
- **Other sheets.** The other 2,003 sequences of the workbook screened by `rngdetect` had no match; they were not examined further here.

## Open checks

- Whether the authors have the measured genuine and impostor distances behind Fig. 4b and the AFM-derived scores behind Supplementary Figs. 8g and 8j.
- Whether the Fig. 4h ROC curves or the τ = 0.4705 calibration used the Fig. 4b values (the Fig. 4h sheet was not analysed).
- No earlier version was found: a Europe PMC search for the title and for "unclonable" papers by J. Lee returned only this article. The peer review file (`41467_2026_79605_MOESM4_ESM.pdf`) does not mention Fig. 4b or Supplementary Fig. 8g.

## Technical notes

- `rng.normal(loc, scale, n)` returns `loc + scale·z` with z from NumPy's ziggurat sampler on PCG64; it equals `loc + scale * rng.standard_normal(n)` bit for bit.
- The ziggurat sampler occasionally uses more than one 64-bit word per draw, so the genuine block's position is fixed by the number of earlier normal draws, not words: replacing `rng.normal(size=200)` by `rng.random(200)` does not reproduce the genuine column.

## Status

- Found with `rngdetect` version 0.6.1 (PMC Open Access supplementary-spreadsheet screen, 2026-12-20).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- The repository documents a reproducible numerical match and does not establish how or why the values entered the paper.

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
| F1B1 | 41467_2026_79605_MOESM5_ESM.xlsx, sheet Fig.4b, A2:A201 | `rng = np.random.default_rng(2025)`, then `rng.normal(0.5, 0.05, 200)` | — | 0–199 | 200 of 200 |
| F2B1 | 41467_2026_79605_MOESM5_ESM.xlsx, sheet Fig.4b, B2:B201 | `rng = np.random.default_rng(42)`, then `rng.normal(0.02, 0.006, 400)` | — | 200–399 | 200 of 200 |
| F3B1 | 41467_2026_79605_MOESM5_ESM.xlsx, sheet Fig.S8g, A2:A101 | `rng = np.random.default_rng(7)`, then `rng.normal(0.95, 0.025, 100)` | — | 0–99 | 100 of 100 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
- **Normal draws** count standard-normal values (NumPy's `default_rng` ziggurat sampler, one value per call).
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `README.md` | this write-up |
| `fig4b_source_data.csv` | sheet Fig.4b of the Source Data, transcribed (200 rows, 2 columns) |
| `figS8_source_data.csv` | sheets Fig.S8g and Fig.S8j of the Source Data, transcribed (100 rows each) |
| `fig4g_source_data.csv` | sheet Fig.4g of the Source Data (8128 inter-device Hamming distances), for observation 4 |
| `replay.py` | regenerates the 500 values and compares every cell; writes `compare.csv` |
| `compare.csv` | published, generated and difference for every cell |
| `checks.py` | the supporting observations |
| `make_overlays.py` | reads the published histograms, writes `figure_points.csv`, `figure_comparison.csv` and `overlays/` |
| `fetch_sources.py` | downloads the published PDFs that the figure scripts read into `sources/` (public PMC Open Access copy, SHA-256 checked); the scripts call it themselves |
| `figure_points.csv` | one row per histogram bin: bar height read off the figure, file count |
| `figure_comparison.csv` | per-histogram counts |
| `overlays/` | the two replots |
| `screen/` | the Fig. S8j column and its `rngdetect` screen result |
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

**Funding stated** (Funding). "This work was supported by the National Research Foundation of Korea (NRF) grants funded by the Korean Government (RS-2025-00560250, RS-2024-00416835). This work was also supported by the InnoCORE program of the Ministry of Science and ICT (N10260002)."
