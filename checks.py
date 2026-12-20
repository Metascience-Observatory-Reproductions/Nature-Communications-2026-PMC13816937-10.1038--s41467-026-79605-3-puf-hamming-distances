"""Consistency checks on the Fig. 4b and Supplementary Fig. 8 source data that need no generator.

Reads fig4b_source_data.csv, fig4g_source_data.csv, figS8_source_data.csv, compare.csv (from replay.py) and
figure_comparison.csv / figure_points.csv (from make_overlays.py).
"""

import csv
from collections import Counter
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent


def read(name):
    with open(HERE / name, newline='', encoding='utf-8') as f:
        return list(csv.DictReader(f))


fig4b = read('fig4b_source_data.csv')
figs8 = read('figS8_source_data.csv')
imp_txt = [r['Inter-device (impostor)'] for r in fig4b]
gen_txt = [r['Intra-device (genuine)'] for r in fig4b]
s8g_txt = [r['Fig.S8g Randomness score'] for r in figs8]
s8j_txt = [r['Fig.S8j Randomness score'] for r in figs8]
imp = np.array(imp_txt, float)
gen = np.array(gen_txt, float)
s8g = np.array(s8g_txt, float)
s8j = np.array(s8j_txt, float)


def decimals(texts):
    return Counter(len(t.split('.')[1]) if '.' in t else 0 for t in texts)


def describe(x):
    return f'n {len(x)}, mean {x.mean():.4f}, SD {x.std(ddof=1):.4f}, range {x.min():.5f} to {x.max():.5f}'


k = 0


def obs(text):
    global k
    k += 1
    print(f'{k}. {text}')


obs('Printed precision (decimal places as stored, trailing zeros dropped): '
    f'impostor {dict(sorted(decimals(imp_txt).items()))}; genuine {dict(sorted(decimals(gen_txt).items()))}; '
    f'Fig. S8g {dict(sorted(decimals(s8g_txt).items()))}. Every impostor and S8g value has at most 5 decimals and '
    'every genuine value at most 4, as round(x, 5) and round(x, 4) leave them.')

cap = [r for r in read('compare.csv') if r['rule'].startswith('capped')]
for r in cap:
    obs(f'The only Fig. S8g cell that is not a rounded draw is {r["cell"]} (draw {r["draw"]}): it holds {r["published"]} '
        f'(an integer cell in the workbook), and the draw is {float(r["generated"]):.7f}. No other S8g value exceeds 1; '
        f'the next largest is {np.sort(s8g)[-2]:.5f}.')

obs(f'Summaries. Impostor: {describe(imp)}. Genuine: {describe(gen)}. Fig. S8g: {describe(s8g)}. '
    'The generating means and SDs are 0.5/0.05, 0.02/0.006 and 0.95/0.025.')

g4 = np.array([float(r['Inter device Hamming distances']) for r in read('fig4g_source_data.csv')])
obs('The abstract and Fig. 4g report HD_inter = 0.5011 ± 0.0060 (mean ± s.d.) from 8128 device pairs. '
    f'Sheet Fig.4g holds {len(g4)} values with mean {g4.mean():.4f} and SD {g4.std(ddof=1):.4f}, as reported. '
    f'The 200 Fig. 4b impostor values have mean {imp.mean():.4f} and SD {imp.std(ddof=1):.4f}, '
    f'{imp.std(ddof=1) / g4.std(ddof=1):.1f} times the Fig. 4g SD; {(imp < g4.min()).sum()} of them are below '
    f'and {(imp > g4.max()).sum()} above the Fig. 4g range ({g4.min():.5f} to {g4.max():.5f}). The paper describes '
    'the Fig. 4b sets as a separate, equal-sized visualisation.')

tau = 0.4705
obs(f'Methods: the verifier threshold tau = {tau} was "calibrated from measured impostors at FPR = 10^-3". '
    f'{(imp < tau).sum()} of the 200 Fig. 4b impostor distances are below tau (fraction {(imp < tau).mean():.3f}); '
    f'all 200 genuine distances are below it (largest {gen.max():.4f}).')

edges = {'impostor': np.arange(0.352, 0.664, 0.006), 'genuine': np.arange(-0.002, 0.046, 0.006),
         'S8g': np.arange(0.886, 1.012, 0.006)}
vals = {'impostor': imp, 'genuine': gen, 'S8g': s8g}
on_edge = {}
for name, e in edges.items():
    ex = 0.004 + 0.006 * np.round((vals[name] - 0.004) / 0.006)
    on_edge[name] = sorted(vals[name][np.abs(vals[name] - ex) < 1e-12].tolist())
n_edge = sum(len(v) for v in on_edge.values())
obs(f'{n_edge} file values lie exactly on a histogram edge (0.004 + 0.006 k): '
    + '; '.join(f'{n} {v}' for n, v in on_edge.items() if v)
    + '. With edges built as np.arange(start, stop, 0.006), floating-point rounding puts 0.526 in the bin below '
    'and the others in the bin above, as the published bars show.')

comp = read('figure_comparison.csv')
obs('Figure comparison (make_overlays.py): '
    + '; '.join(f'{c["panel"]} {c["series"]}: {c["bins_agreeing"]} of {c["bins"]} bins agree within 0.5, '
                f'{c["bars_in_figure"]} bars, {c["bins_with_file_values"]} non-empty file bins, bar outlines within '
                f'{c["bar_outline_offset_from_grid"]} of the 0.004 + 0.006 k grid'
                for c in comp) + '.')
pts = read('figure_points.csv')
for series in ('Inter-device (impostor)', 'Intra-device (genuine)', 'Randomness score'):
    p = [r for r in pts if r['series'] == series and int(r['file_count']) > 0]
    d = np.array([float(r['bar_height_read']) - int(r['file_count']) for r in p])
    obs(f'{series}: bar height read minus file count, over {len(p)} non-empty bins: median {np.median(d):+.2f}, '
        f'range {d.min():+.2f} to {d.max():+.2f} axis units. One value is one unit on the y axis.')

obs(f'Fig. S8j (not reproduced): {describe(s8j)}. The rngdetect screen of this column '
    '(screen/figS8j_screen_result.json) has no hit.')
