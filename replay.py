"""Regenerate the Fig. 4b and Supplementary Fig. 8g source-data values of Kim, Jung & Lee (2026)
with NumPy's default generator (np.random.default_rng, PCG64) and compare every cell.

Published values: fig4b_source_data.csv and figS8_source_data.csv, transcribed from the Source
Data workbook 41467_2026_79605_MOESM5_ESM.xlsx (sheets Fig.4b and Fig.S8g).

Writes compare.csv (published, generated, diff for every cell) and exits non-zero unless every
published cell equals the generated value rounded as the workbook prints it.
"""

import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent

# ---- the generating recipe --------------------------------------------------------------
# Fig. 4b, column "Inter-device (impostor)": seed 2025, draws 0-199
rng = np.random.default_rng(2025)
impostor = rng.normal(0.5, 0.05, 200)

# Fig. 4b, column "Intra-device (genuine)": seed 42, draws 200-399
rng = np.random.default_rng(42)
draws_0_199 = rng.normal(size=200)          # not found anywhere in the paper
genuine = rng.normal(0.02, 0.006, 200)

# Supplementary Fig. 8g, column "Randomness score": seed 7, draws 0-99, capped at 1
rng = np.random.default_rng(7)
score = rng.normal(0.95, 0.025, 100)

# ---- compare ------------------------------------------------------------------------------
def read(name):
    with open(HERE / name, newline='', encoding='utf-8') as f:
        return list(csv.DictReader(f))


fig4b = read('fig4b_source_data.csv')
figs8 = read('figS8_source_data.csv')

blocks = [
    # sheet, column (paper's name), cell column, rows, generated values, seed, first draw, decimals, cap
    ('Fig.4b', 'Inter-device (impostor)', 'A', fig4b, impostor, 2025, 0, 5, None),
    ('Fig.4b', 'Intra-device (genuine)', 'B', fig4b, genuine, 42, 200, 4, None),
    ('Fig.S8g', 'Randomness score', 'A', figs8, score, 7, 0, 5, 1.0),
]
src_col = {'Fig.4b': {'Inter-device (impostor)': 'Inter-device (impostor)',
                      'Intra-device (genuine)': 'Intra-device (genuine)'},
           'Fig.S8g': {'Randomness score': 'Fig.S8g Randomness score'}}

out = []
summary = []
total_ok = total_n = 0
for sheet, column, letter, rows, gen, seed, first, decimals, cap in blocks:
    ok = capped = 0
    worst = 0.0
    for i, row in enumerate(rows):
        pub = float(row[src_col[sheet][column]])
        g = float(gen[i])
        printed = round(min(g, cap) if cap is not None else g, decimals)
        rule = f'round to {decimals} decimals'
        if cap is not None and g > cap:
            rule = f'capped at {cap:g}'
            capped += 1
        match = pub == printed
        ok += match
        worst = max(worst, abs(pub - g)) if rule.startswith('round') else worst
        d = pub - g
        out.append({'sheet': sheet, 'cell': f'{letter}{row["sheet_row"]}', 'column': column,
                    'seed': seed, 'draw': first + i, 'rule': rule,
                    'published': repr(pub), 'generated': repr(g),
                    'diff': '0' if d == 0 else f'{d:.2e}'})
    n = len(rows)
    total_ok += ok
    total_n += n
    note = f'; {capped} value above {cap:g} printed as {cap:g}' if capped else ''
    summary.append(f'{sheet} "{column}" ({letter}2:{letter}{n + 1}): {ok} of {n} reproduced '
                   f'by default_rng({seed}) draws {first}-{first + n - 1}{note}; '
                   f'rounded cells differ by at most {worst:.2e}')

with open(HERE / 'compare.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, list(out[0]))
    w.writeheader()
    w.writerows(out)

print('Source Data file 41467_2026_79605_MOESM5_ESM.xlsx, NumPy default_rng (PCG64)')
for line in summary:
    print(line)
print(f'\n{total_ok} of {total_n} published values reproduced.')
sys.exit(0 if total_ok == total_n else 1)
