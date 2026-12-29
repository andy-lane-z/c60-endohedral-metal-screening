#!/usr/bin/env python3
"""Figures for round 10: Y@qHP cage weights and task 17 partial relaxation."""
import csv, re
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
ROOT = Path(__file__).resolve().parent.parent; D = ROOT / 'data'; OUT = ROOT / 'figures'; OUT.mkdir(exist_ok=True)
CALC = ROOT / 'calculations'

def fig_y():
    rows = list(csv.DictReader(open(D / 'y_cage_weights.csv')))
    fig, axes = plt.subplots(1, 2, figsize=(9.6, 3.8), sharey=True)
    for ax, sp in zip(axes, ('1', '2')):
        sub = [r for r in rows if r['spin'] == sp]
        x = np.arange(len(sub)); c1 = [float(r['cage1_pct']) for r in sub]; c2 = [float(r['cage2_pct']) for r in sub]; met = [float(r['metal_pct']) for r in sub]
        ax.bar(x, c1, 0.6, label='cage 1', color='#239b76'); ax.bar(x, c2, 0.6, bottom=c1, label='cage 2', color='#a9d8c9'); ax.bar(x, met, 0.6, bottom=[a + b for a, b in zip(c1, c2)], label='metal atom', color='#d4691f')
        for xi, a, b, m, r in zip(x, c1, c2, met, sub):
            ax.text(xi, a / 2, '%.0f' % a, ha='center', va='center', color='white', fontsize=7.5); ax.text(xi, a + b / 2, '%.0f' % b, ha='center', va='center', color='#333', fontsize=7.5); ax.text(xi, a + b + m / 2 + 1.0, '%.1f' % m, ha='center', va='bottom', color='#8a6d1f', fontsize=7)
        ax.set_xticks(x); ax.set_xticklabels(['%s\nocc %.2f' % (r['band'], float(r['occupation'])) for r in sub]); ax.set_ylim(0, 112); ax.set_title('spin %s' % ('up' if sp == '1' else 'down'), fontsize=9); ax.grid(True, axis='y', alpha=0.25)
        if sp == '1': ax.set_ylabel('share of the atomic projection (%)'); ax.legend(fontsize=7, loc='upper center', ncol=3, bbox_to_anchor=(0.5, -0.22), frameon=False)
    fig.suptitle('Y@qHP 100% (metallic): both cages carry the states near E_F equally; metal atom ~7–9%', fontsize=10)
    fig.tight_layout(); fig.savefig(OUT / 'fig1_Y_cage_weights.png', dpi=180); plt.close(fig)

def fig_17():
    runs = [('start', CALC / '17_Ba_qHP_25pct/1_relax/start'), ('run_1', CALC / '17_Ba_qHP_25pct/1_relax/run_1'), ('run_2', CALC / '17_Ba_qHP_25pct/1_relax/run_2'), ('run_3', CALC / '17_Ba_qHP_25pct/1_relax/run_3'), ('run_4', CALC / '17_Ba_qHP_25pct/1_relax/run_4'), ('main', CALC / '17_Ba_qHP_25pct/1_relax')]
    xs = []; ys = []; marks = []; step = 0
    for name, folder in runs:
        vals = [float(x) for x in re.findall(r'F=\s*(-?\.?\d+E[+-]\d+)', (folder / 'OSZICAR').read_text())]
        for v in vals:
            step += 1; xs.append(step); ys.append(v)
        marks.append((step, name))
    fig, ax = plt.subplots(figsize=(8.0, 3.6))
    ax.plot(xs, ys, 'o-', color='#2b8cbe', ms=4.2, lw=1.2)
    start = next((v for x, v in zip(xs, ys) if x == 1), None)
    first = 0
    for s, name in marks:                                   # name of the run in the middle of its steps
        if s < step: ax.axvline(s + 0.5, color='#bbbbbb', lw=0.8, ls=':')
        ax.text((first + 1 + s) / 2, -2147.62, name, fontsize=6.3, va='top', ha='center', color='#666'); first = s
    if start is not None:
        ax.text(2.4, -2148.93, 'start run (ALGO = Fast, not converged on purpose): %.1f eV, below the scale' % start, fontsize=7, color='#666')
    ax.set_xlabel('ionic step (concatenated runs)'); ax.set_ylabel('F (eV)'); ax.set_ylim(-2149.0, -2147.55); ax.set_xlim(0.2, 22.8)
    ax.set_title('Task 17 (Ba@qHP 25%): 22 ionic steps, 4 EDWAV restarts; 4 steps have wrong forces (Figure 3)', fontsize=9)
    ax.grid(True, alpha=0.25); fig.tight_layout(); fig.savefig(OUT / 'fig2_17_relax.png', dpi=180); plt.close(fig)

if __name__ == '__main__':
    fig_y(); fig_17(); print('figures written', OUT)
