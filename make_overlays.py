"""Compare the Source Data values with the published histograms of Fig. 4b and Supplementary
Fig. 8g, which are raster images in the PDFs.

Reads
  sources/10.1038--s41467-026-79605-3.pdf     article PDF (Fig. 4 is one raster image on page 7)
  sources/41467_2026_79605_MOESM1_ESM.pdf      Supplementary Information (Supplementary Fig. 8, page 34)
  fig4b_source_data.csv, figS8_source_data.csv, compare.csv
Writes
  figure_points.csv        one row per histogram bin: bar height read off the figure, file count
  figure_comparison.csv    one row per histogram
  overlays/figure_4b_replot.png, overlays/figure_S8g_replot.png
                           the file's histograms with the bar heights measured on the published
                           panels (no published pixels: the article is CC BY-NC-ND 4.0)
  sources/overlays_local/  the same comparison drawn on the published panels (not committed)

Axis calibration: two labelled ticks per axis, measured as pixel positions in each PDF's embedded
image and written below as constants. Nothing is fitted to the data.
"""

import csv
from pathlib import Path

import fitz  # PyMuPDF
import matplotlib
import numpy as np

matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402

import fetch_sources

fetch_sources.fetch()   # downloads what this script reads into sources/, if it is not there

HERE = Path(__file__).resolve().parent
SRC = HERE / 'sources'
LOCAL = SRC / 'overlays_local'
OUT = HERE / 'overlays'

# ---- histogram bins ----------------------------------------------------------------------
# The bar outlines in all three histograms sit on one grid: edges at 0.004 + 0.006 k
# (checked below against the outline positions measured in each image). The edges are built
# as np.arange(start, stop, 0.006), whose floating-point rounding decides the bin of the
# 8 file values that lie exactly on an edge (see checks.py).
BIN_WIDTH = 0.006
BIN_ORIGIN = 0.004
BINS = {'Inter-device (impostor)': (0.352, 0.664),
        'Intra-device (genuine)': (-0.002, 0.046),
        'Randomness score': (0.886, 1.012)}

# ---- Fig. 4b: article PDF, page 7, the Fig. 4 image (3764 x 2227 px) ---------------------
# x axis, right segment: tick "0.3" at column 3260.0, tick "0.6" at column 3635.0
# x axis, left segment (after the axis break, only one labelled tick): "0.0" at column 3059.5;
#   the segment is drawn at the right segment's scale (its bar outlines are 7.5 px = 0.006 apart)
# y axis: tick "20" at row 435.5, tick "60" at row 151.0
F4_X = (0.3, 3260.0, 0.6, 3635.0)
F4_X_LEFT0 = 3059.5
F4_Y = (20.0, 435.5, 60.0, 151.0)
F4_BASE_ROW = 575          # last row above the x-axis line (rows 576-579)
F4_TOP_ROW = 150           # the legend sits above this row in the right segment
F4_CROP = (2935, 0, 3764, 640)   # left, top, right, bottom (px) for the local overlay

# ---- Supplementary Fig. 8g: Supplementary Information PDF, page 34 (1582 x 975 px) ------
# x axis: tick "0.92" at column 1408.0, tick "0.96" at column 1470.0
# y axis: tick "5" at row 537.5, tick "15" at row 406.0
S8_X = (0.92, 1408.0, 0.96, 1470.0)
S8_Y = (5.0, 537.5, 15.0, 406.0)
S8_BASE_ROW = 601          # last row above the x-axis line (rows 602-604)
S8_TOP_ROW = 383
S8_CROP = (1280, 370, 1572, 665)


def axis(cal):
    v1, p1, v2, p2 = cal
    k = (p2 - p1) / (v2 - v1)
    return (lambda v: p1 + (np.asarray(v) - v1) * k), (lambda p: v1 + (np.asarray(p) - p1) / k)


def page_image(pdf, page_no):
    doc = fitz.open(pdf)
    page = doc[page_no]
    xref = max(page.get_images(full=True), key=lambda im: im[2] * im[3])[0]
    pix = fitz.Pixmap(doc, xref)
    if pix.n != 3:
        pix = fitz.Pixmap(fitz.csRGB, pix)
    return np.frombuffer(pix.samples, np.uint8).reshape(pix.height, pix.width, 3).astype(int)


def read_csv(name):
    with open(HERE / name, newline='', encoding='utf-8') as f:
        return list(csv.DictReader(f))


def bar_heights(img, edges_px, y_of_px, base_row, top_row, outline):
    """Height (axis units) of the bar in each bin: the top outline of the bar, read in the
    interior columns. Where a fitted curve covers the top outline, fall back to the top of the
    non-white run above the axis (flagged 'curve', +-0.5 units)."""
    mx, mn, sm = img.max(2), img.min(2), img.sum(2)
    if outline == 'grey':
        is_outline = (mx - mn < 25) & (sm < 350) & (sm > 60)
    else:  # dark outline in a JPEG image
        is_outline = sm < 330
    white = (img > 235).all(2)
    res = []
    for a, b in zip(edges_px[:-1], edges_px[1:]):
        cols = range(int(np.ceil(a)) + 2, int(np.floor(b)) - 1)
        tops = []
        for x in cols:
            ys = [y for y in range(top_row, base_row - 1) if is_outline[y, x] and not white[y + 1, x]]
            if ys:
                tops.append(min(ys))
        if tops:
            res.append((float(y_of_px(max(tops))), 'outline'))
            continue
        runs = []
        for x in cols:
            y = base_row
            while y > top_row and not white[y, x]:
                y -= 1
            runs.append(y + 1)
        h = float(y_of_px(max(runs))) if runs else 0.0
        res.append((h, 'curve') if h >= 0.75 else (0.0, 'none'))
    return res


def outline_columns(img, row, x0, x1):
    sm = img.sum(2)
    cols = [x for x in range(x0, x1) if sm[row, x] < 450]
    groups, cur = [], [cols[0]]
    for x in cols[1:]:
        if x - cur[-1] <= 1:
            cur.append(x)
        else:
            groups.append(cur)
            cur = [x]
    groups.append(cur)
    return [float(np.mean(g)) for g in groups if len(g) <= 3]


def grid_offset(edges_value):
    """Largest distance (axis units) of measured outline positions from the 0.004 + 0.006 k grid."""
    e = np.asarray(edges_value)
    k = np.round((e - BIN_ORIGIN) / BIN_WIDTH)
    return float(np.max(np.abs(e - (BIN_ORIGIN + k * BIN_WIDTH))))


def edges_for(label):
    return np.arange(*BINS[label], BIN_WIDTH)


def counts(values, edges):
    return np.histogram(values, edges)[0]


def main():
    LOCAL.mkdir(parents=True, exist_ok=True)
    OUT.mkdir(exist_ok=True)
    fig4b = read_csv('fig4b_source_data.csv')
    figs8 = read_csv('figS8_source_data.csv')
    reproduced = {(r['sheet'], r['column']): 0 for r in read_csv('compare.csv')}
    for r in read_csv('compare.csv'):
        reproduced[(r['sheet'], r['column'])] += 1

    series = []   # (panel, label, values, edges, heights, px_of_x)
    # ---- Fig. 4b ----
    img4 = page_image(SRC / '10.1038--s41467-026-79605-3.pdf', 6)
    px_r, x_of_px_r = axis(F4_X)
    k = (F4_X[3] - F4_X[1]) / (F4_X[2] - F4_X[0])
    px_l = lambda v: F4_X_LEFT0 + np.asarray(v) * k          # noqa: E731
    y_px4, y_of_px4 = axis(F4_Y)
    imp = np.array([float(r['Inter-device (impostor)']) for r in fig4b])
    gen = np.array([float(r['Intra-device (genuine)']) for r in fig4b])
    out_r = [float(x_of_px_r(c)) for c in outline_columns(img4, 573, 3340, 3720)]
    out_l = [(c - F4_X_LEFT0) / k for c in outline_columns(img4, 573, 3062, 3115)]
    e_imp = edges_for('Inter-device (impostor)')
    e_gen = edges_for('Intra-device (genuine)')
    h_imp = bar_heights(img4, px_r(e_imp), y_of_px4, F4_BASE_ROW, F4_TOP_ROW, 'grey')
    h_gen = bar_heights(img4, px_l(e_gen), y_of_px4, F4_BASE_ROW, 20, 'grey')
    series.append(('Fig. 4b', 'Inter-device (impostor)', imp, e_imp, h_imp, px_r, grid_offset(out_r),
                   reproduced[('Fig.4b', 'Inter-device (impostor)')], '#1f77b4'))
    series.append(('Fig. 4b', 'Intra-device (genuine)', gen, e_gen, h_gen, px_l, grid_offset(out_l),
                   reproduced[('Fig.4b', 'Intra-device (genuine)')], '#d6266e'))
    # ---- Supplementary Fig. 8g ----
    img8 = page_image(SRC / '41467_2026_79605_MOESM1_ESM.pdf', 33)
    px_s, x_of_px_s = axis(S8_X)
    y_px8, y_of_px8 = axis(S8_Y)
    sc = np.array([float(r['Fig.S8g Randomness score']) for r in figs8])
    out_s = [float(x_of_px_s(c)) for c in outline_columns(img8, 596, 1352, 1545)]
    e_sc = edges_for('Randomness score')
    h_sc = bar_heights(img8, px_s(e_sc), y_of_px8, S8_BASE_ROW, S8_TOP_ROW, 'dark')
    series.append(('Supplementary Fig. 8g', 'Randomness score', sc, e_sc, h_sc, px_s, grid_offset(out_s),
                   reproduced[('Fig.S8g', 'Randomness score')], '#d6266e'))

    # ---- tables ----
    points, comp = [], []
    for panel, label, vals, edges, hts, _, goff, nrep, _ in series:
        n = counts(vals, edges)
        agree = 0
        for lo, hi, c, (h, how) in zip(edges[:-1], edges[1:], n, hts):
            ok = abs(h - c) <= 0.5
            agree += ok
            points.append({'panel': panel, 'series': label, 'bin_lo': f'{lo:.3f}', 'bin_hi': f'{hi:.3f}',
                           'file_count': int(c), 'bar_height_read': f'{h:.2f}', 'read_from': how,
                           'within_0.5': int(ok)})
        bars = sum(h >= 0.5 for h, _ in hts)
        comp.append({'panel': panel, 'series': label, 'file_values': len(vals), 'file_values_reproduced': nrep,
                     'bins': len(n), 'bins_with_file_values': int((n > 0).sum()), 'bars_in_figure': bars,
                     'bins_agreeing': agree, 'tolerance': '0.5 axis units (half of one value)',
                     'bar_outline_offset_from_grid': f'{goff:.4f}',
                     'bins_read_under_curve': sum(how == 'curve' for _, how in hts)})
    with open(HERE / 'figure_points.csv', 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, list(points[0]))
        w.writeheader()
        w.writerows(points)
    with open(HERE / 'figure_comparison.csv', 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, list(comp[0]))
        w.writeheader()
        w.writerows(comp)
    for c in comp:
        print(f"{c['panel']}, {c['series']}: {c['bins_agreeing']} of {c['bins']} bins agree "
              f"(bar height within 0.5 of the file's count); {c['bars_in_figure']} bars in the figure, "
              f"{c['bins_with_file_values']} non-empty bins in the file")

    # ---- committed replots (no published pixels) ----
    def replot(ax, s, xlim, ylim):
        _, label, vals, edges, hts, _, _, _, colour = s
        n = counts(vals, edges)
        ax.stairs(n, edges, color='red', lw=1.4, label='Source Data values (all reproduced), bins of 0.006')
        cen = (edges[:-1] + edges[1:]) / 2
        h = np.array([x for x, _ in hts])
        m = h >= 0.5
        ax.plot(cen[m], h[m], '_', color='black', ms=7, mew=1.6, label='bar height read off the published panel')
        ax.set_xlim(*xlim)
        ax.set_ylim(*ylim)
        ax.set_title(label, fontsize=9)

    c4 = [c for c in comp if c['panel'] == 'Fig. 4b']
    fig, axs = plt.subplots(1, 2, figsize=(9, 3.6), gridspec_kw={'width_ratios': [1, 2.2]}, sharey=True)
    replot(axs[0], series[1], (-0.006, 0.05), (0, 80))
    replot(axs[1], series[0], (0.28, 0.70), (0, 80))
    axs[0].set_ylabel('Normalized frequency (axis of the published panel)')
    axs[1].set_xlabel('Normalized Hamming distance')
    axs[1].legend(fontsize=8, loc='upper right')
    fig.suptitle(f"Fig. 4b replotted from the Source Data: {c4[0]['bins_agreeing']} of {c4[0]['bins']} impostor "
                 f"and {c4[1]['bins_agreeing']} of {c4[1]['bins']} genuine bins agree (±0.5)", fontsize=10)
    fig.tight_layout()
    fig.savefig(OUT / 'figure_4b_replot.png', dpi=130)
    plt.close(fig)

    c8 = [c for c in comp if c['panel'] == 'Supplementary Fig. 8g'][0]
    fig, ax = plt.subplots(figsize=(5.2, 3.8))
    replot(ax, series[2], (0.874, 1.012), (0, 17))
    ax.set_xlabel('Randomness score')
    ax.set_ylabel('Count')
    ax.legend(fontsize=7, loc='upper left')
    fig.suptitle(f"Suppl. Fig. 8g replotted from the Source Data: {c8['bins_agreeing']} of {c8['bins']} bins agree",
                 fontsize=9)
    fig.tight_layout()
    fig.savefig(OUT / 'figure_S8g_replot.png', dpi=130)
    plt.close(fig)

    # ---- local overlays on the published panels (sources/, not committed) ----
    def overlay(img, crop, segs, y_px, title, fname):
        l, t, r, b = crop
        sub = img[t:b, l:r].astype(np.uint8)
        fig, axs = plt.subplots(1, 2, figsize=(12, 12 * (b - t) / (2 * (r - l)) + 0.6))
        for a in axs:
            a.imshow(sub, extent=(l, r, b, t))
            a.set_axis_off()
        for s in segs:
            vals, edges, pxf = s[2], s[3], s[5]
            n = counts(vals, edges)
            xs = pxf(edges)
            for x0, x1, c in zip(xs[:-1], xs[1:], n):
                if c:
                    axs[1].plot([x0, x0, x1, x1], [y_px(0), y_px(c), y_px(c), y_px(0)], color='red', lw=0.9)
        axs[1].plot([], [], color='red', label='Source Data histogram (all values reproduced)')
        axs[1].legend(loc='lower right', fontsize=8)
        axs[0].set_title('as published')
        axs[1].set_title(title, fontsize=9)
        fig.tight_layout()
        fig.savefig(LOCAL / fname, dpi=110)
        plt.close(fig)

    overlay(img4, F4_CROP, series[:2], y_px4, 'with the Source Data counts drawn on top', 'figure_4b_overlay.png')
    overlay(img8, S8_CROP, series[2:], y_px8, 'with the Source Data counts drawn on top', 'figure_S8g_overlay.png')


if __name__ == '__main__':
    main()
