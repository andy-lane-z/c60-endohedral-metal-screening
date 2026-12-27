#!/usr/bin/env python3
"""Do the electronic steps keep the number of electrons?  Reads every OUTCAR of this repository with at least 60 atoms.
    python3 calculations/round9_2026-12-27/scripts/electron_count.py
VASP prints "number of electron" after every electronic step.  Orthonormal orbitals give NELECT; a difference shows how far the
orbitals have lost their orthonormality.  In the delay steps (NELMDL, 5 or 12) the density of free atoms is kept, so the first
value that says something is the one of the last delay step.  Writes data/electron_count.csv (one line per run) and figures/fig4_electron_count.png.
"""
import csv, gzip, os, re
import numpy as np
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__)); ROUND = os.path.dirname(HERE); CALC = os.path.dirname(ROUND)
NAME = {38: 'Normal', 68: 'Fast', 48: 'VeryFast', 58: 'All', 53: 'Damped'}


def runs():
    for d, _, files in sorted(os.walk(CALC)):
        f = next((x for x in ('OUTCAR', 'OUTCAR.gz') if x in files), None)
        if f: yield os.path.relpath(d, CALC), f'{d}/{f}'


def parse(path):
    with (gzip.open(path, 'rt', errors='replace') if path.endswith('.gz') else open(path, errors='replace')) as f: t = f.read()
    g = lambda p: (re.search(p, t) or [0, 0])[1]
    n = int(g(r'NIONS =\s+(\d+)'))
    if n < 60 or 'cation' in path: return None                          # the charged cell: VASP prints the neutral number
    ne = float(g(r'NELECT =\s+([\d.]+)')); steps = []; m = None
    for b in re.split(r'-+ Iteration\s+', t)[1:]:
        m = re.match(r'(\d+)\(\s*(\d+)\)', b); x = re.search(r'number of electron\s+(-?[\d.]+)', b)
        if x: steps.append((int(m[1]), int(m[2]), abs(float(x[1]) - ne)))
    return dict(atoms=n, electrons=ne, minimiser=NAME.get(int(g(r'IALGO\s+=\s+(\d+)')), '?'), fixed=int(g(r'ICHARG =\s+(\d+)')) > 10, delay=max(1, -int(g(r'NELMDL=\s*(-?\d+)'))), steps=steps, last=m and (int(m[1]), int(m[2])),
                ended='General timing' in t, converged='aborting loop because EDIFF is reached' in t)


def ending(r, folder):
    log = f'{CALC}/{folder}/vasp.log'; log = open(log, errors='replace').read() if os.path.exists(log) else ''
    if 'EDWAV' in log: return 'EDWAV at electronic step %d of ionic step %d' % r['last'][::-1]
    if r['steps'][-1][2] > 1: return 'diverged'
    return 'finished' if r['ended'] else 'stopped'


rows, line = [], {}
for folder, path in runs():
    r = parse(path)
    if not r or not r['steps'] or r['fixed']: continue                  # with a fixed density the printed number is that of the density
    first = [d for i, k, d in r['steps'] if i == r['steps'][0][0]]; n0 = 5 if r['minimiser'] == 'All' else r['delay']; at = lambda k: '%.1e' % first[n0 + k - 1] if len(first) >= n0 + k else ''
    rows.append([folder, r['atoms'], '%.0f' % r['electrons'], r['minimiser'], len(r['steps']), n0, at(0), at(1), at(2), at(3), '%.1e' % max(d for _, _, d in r['steps']), ending(r, folder)])
    line[folder] = (n0, first)
rows.sort(key=lambda r: (r[1] <= 200, r[3], r[0]))
with open(f'{ROUND}/data/electron_count.csv', 'w', newline='') as f:
    w = csv.writer(f, lineterminator='\n'); w.writerow(['folder', 'atoms', 'electrons', 'minimiser', 'electronic_steps', 'first_step_with_a_new_density', 'error_there', 'error_1_step_later', 'error_2_steps_later', 'error_3_steps_later', 'largest_error', 'ending']); w.writerows(rows)
large = [r for r in rows if r[1] > 200]; small = [r for r in rows if r[1] <= 200]
print(len(small), 'runs with 60 to 200 atoms, largest error', max(float(r[10]) for r in small)); print(len(large), 'runs with more than 200 atoms')
for r in large: print(*r[1:], r[0], sep=' | ')

# ---------------------------------------------------------------- figure
plt.rcParams.update({'font.family': 'sans-serif', 'font.sans-serif': ['Arial', 'Liberation Sans', 'DejaVu Sans'], 'font.size': 8, 'axes.linewidth': .8, 'mathtext.default': 'regular'})
fig, ax = plt.subplots(figsize=(5.2, 3.2)); floor = 1e-7; LAST = 24
KIND = {'Normal': ('#2a78d6', 'Davidson (ALGO = Normal): diverges'), 'fail': ('#d1495b', 'ALGO = All, stops with EDWAV at step 6'), 'work': ('#4a4a4a', 'ALGO = All, runs')}
for r in large:
    n0, y = line[r[0]]; kind = 'Normal' if r[3] == 'Normal' else 'fail' if len(y) == 5 and 'EDWAV' in r[11] else 'work' if r[3] == 'All' else None
    if not kind: continue
    k = np.arange(n0, min(len(y), LAST) + 1); ax.plot(k, np.maximum(y[n0 - 1:LAST], floor), color=KIND[kind][0], lw=1.4, marker='o', ms=3.6, mec='w', mew=.5, zorder=4 if kind == 'fail' else 3 if kind == 'Normal' else 2)
ax.axhspan(floor * .3, max(float(r[10]) for r in small if float(r[10]) < 1e-3) * 1.3, color='#e8e8e4', lw=0, zorder=0)
ax.text(LAST, 5e-7, 'all %d runs with up to 122 atoms' % len(small), ha='right', va='bottom', fontsize=7, color='#5c5c57')
ax.set_yscale('log'); ax.set_ylim(2.5e-8, 1e4); ax.set_xlim(4.4, LAST + .6); ax.set_xticks(range(5, LAST + 1, 2)); ax.set_xlabel('Electronic step'); ax.set_ylabel('Error in the number of electrons')
ax.spines[['top', 'right']].set_visible(False); ax.tick_params(length=3)
for (c, t), y in zip((KIND['Normal'], KIND['fail'], KIND['work']), (.96, .90, .84)):
    ax.plot([.02], [y], marker='o', ms=5, color=c, mec='w', mew=.6, transform=ax.transAxes, clip_on=False); ax.text(.04, y, t, transform=ax.transAxes, va='center', fontsize=7)
fig.tight_layout(); fig.savefig(f'{ROUND}/figures/fig4_electron_count.png', dpi=300)
