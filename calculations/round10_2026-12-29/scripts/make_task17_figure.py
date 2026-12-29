#!/usr/bin/env python3
"""figures/fig3_17_wrong_steps.png from the tables written by check_large_cells.py."""
import csv, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROUND = os.path.dirname(HERE)
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.abspath(f'{ROUND}/../../figures'))
import paper_style  # noqa: F401  (fonts and line widths)
import matplotlib.pyplot as plt

read = lambda n: list(csv.DictReader(open(f'{ROUND}/data/{n}')))
S = [r for r in read('large_cells_task17_steps.csv') if r['run'] != 'start']; T = read('large_cells_same_twice.csv')
BLUE, ORANGE, RED, INK, GREY = '#2a6fbb', '#e08214', '#c0392b', '#222222', '#8a8a8a'
fig, (a, b) = plt.subplots(1, 2, figsize=(7.2, 2.9), gridspec_kw=dict(width_ratios=[1.75, 1], wspace=.36))
plt.rcParams['axes.unicode_minus'] = False

x = range(1, len(S) + 1); total = [float(r['sum_of_forces_eV_A']) for r in S]; largest = [float(r['largest_force_eV_A']) for r in S]; bad = [i for i, r in zip(x, S) if r['verdict'] == 'wrong']
for i in bad: a.axvspan(i - .5, i + .5, color=RED, alpha=.13, lw=0)
a.axhline(.3, color=ORANGE, lw=.8, ls=(0, (4, 3))); a.axhline(.02, color=BLUE, lw=.8, ls=(0, (4, 3)))
a.plot(x, total, 's-', color=ORANGE, ms=4, lw=1.2, label='sum of the forces on all atoms (must be 0)'); a.plot(x, largest, 'o-', color=BLUE, ms=4, lw=1.2, label='largest force on one atom')
for k in range(1, len(S)):
    if S[k]['run'] != S[k - 1]['run']: a.axvline(k + .5, color=GREY, lw=.7, ls=':')
for name in sorted({r['run'] for r in S}): i = [k for k, r in zip(x, S) if r['run'] == name]; a.text(sum(i) / len(i), 150, name.replace('_', ' '), ha='center', va='center', fontsize=6.5, color=GREY)
a.text(len(S) + 1.1, .3, 'limit\n0.3', fontsize=6.5, color=INK, ha='left', va='center'); a.text(len(S) + 1.1, .02, 'goal\n0.02', fontsize=6.5, color=INK, ha='left', va='center')
a.set_yscale('log'); a.set_ylim(.009, 260); a.set_xlim(.4, len(S) + .9); a.set_xticks([1, 5, 10, 15, 20]); a.set_xlabel('Ionic step of task 17 (Ba@qHP, 25%, 241 atoms)'); a.set_ylabel('Force (eV/Å)')
a.plot([], [], 's', color=RED, alpha=.2, ms=7, mew=0, label='wrong step'); a.legend(loc='upper center', bbox_to_anchor=(.46, -.17), ncol=2, frameon=False, fontsize=6.5, handlelength=1.6, columnspacing=1.4)

name = lambda p: ('Ba' if 'Ba_' in p else 'Ca') + ('25' if '25pct' in p else '75') + '%'
P = [r for r in T if r['ALGO_1'] == r['ALGO_2']]; colors = dict(zip(['Ba25%', 'Ca25%', 'Ba75%', 'Ca75%'], ['#2a6fbb', '#1b9e77', '#7b5ea7', '#b5651d'])); marks = dict(zip(colors, 'osD^')); floor = 1e-7
for r in sorted(P, key=lambda r: int(r['atoms'])):
    y = [max(float(r[f'energy_difference_step_{i}_eV']), floor) for i in (1, 2, 3, 4)]
    if int(r['atoms']) < 200: b.plot((1, 2, 3, 4), y, 'x-', color=INK, ms=5, lw=1.2, label='empty qHP, 120 atoms', zorder=5)
    else: n = name(r['calculation_1']); b.plot((1, 2, 3, 4), y, marks[n] + '-', color=colors[n], ms=4, lw=1.2, label=f'{n[:2]}@qHP {n[2:]}, {r["atoms"]} atoms')
b.set_yscale('log'); b.set_ylim(3e-8, 30); b.set_yticks([1e-7, 1e-5, 1e-3, 1e-1, 10]); b.set_yticklabels(['0', '10$^{-5}$', '10$^{-3}$', '10$^{-1}$', '10']); b.minorticks_off(); b.set_xticks([1, 2, 3, 4]); b.set_xlim(.8, 4.2)
b.set_xlabel('Electronic step (fixed density)'); b.set_ylabel('Energy difference (eV)'); b.legend(loc='upper center', bbox_to_anchor=(.44, -.17), ncol=2, frameon=False, fontsize=6.5, handlelength=1.6, columnspacing=1.2)
a.set_title('a   Wrong steps although VASP reports convergence', loc='left', fontsize=8, fontweight='bold'); b.set_title('b   The same cell calculated twice', loc='left', fontsize=8, fontweight='bold')
fig.savefig(f'{ROUND}/figures/fig3_17_wrong_steps.png', dpi=300, bbox_inches='tight'); print('fig3_17_wrong_steps.png', 'wrong steps', bad)
