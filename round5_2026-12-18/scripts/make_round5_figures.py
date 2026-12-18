#!/usr/bin/env python3
"""Figures for the round-5 report (filling series + transport stage 2)."""
import csv, json
from pathlib import Path
from collections import defaultdict
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
REPO = ROOT.parent
D = ROOT / 'data'
OUT = ROOT / 'figures'
OUT.mkdir(exist_ok=True)
FILL = list(csv.DictReader(open(D / 'filling_series.csv')))
HSE = list(csv.DictReader(open(D / 'hse_gaps.csv')))
ADP = list(csv.DictReader(open(D / 'adp_summary.csv')))


def fig_gap():
    fig, ax = plt.subplots(figsize=(7.6, 4.4))
    series = {'Ca': {}, 'Ba': {}}
    pristine = None
    for r in FILL:
        if r['metal'] in series:
            series[r['metal']][int(r['filling_pct'])] = float(r['dense_gap'])
        elif int(r['filling_pct']) == 0:
            pristine = float(r['dense_gap'])
    series['Ca'][0] = series['Ba'][0] = pristine
    x = [0, 50, 100]
    ax.plot(x, [series['Ca'][p] for p in x], 'o-', color='#2b8cbe', label='Ca qHP (PBE)', lw=1.6)
    ax.plot(x, [series['Ba'][p] for p in x], 's-', color='#e6a020', label='Ba qHP (PBE)', lw=1.6)
    for r in HSE:
        if r['system'] in ('Ca_qHP', 'Ba_qHP') and r['status'] == 'valid':
            m = 'Ca' if 'Ca' in r['system'] else 'Ba'
            ax.plot([100], [float(r['hse_gap'])], marker='D', ms=8, mfc='white',
                    mec='#2b8cbe' if m == 'Ca' else '#e6a020', mew=1.6)
    ax.plot([], [], marker='D', ms=8, mfc='white', mec='k', ls='none', label='HSE06 at 100%')
    ax.annotate('0%: 0.898 eV', (0, 0.898), xytext=(6, 6), textcoords='offset points', fontsize=8)
    ax.annotate('50%: 0.195 eV', (50, 0.19517), xytext=(6, 6), textcoords='offset points', fontsize=8)
    ax.annotate('50%: 0.096 eV', (50, 0.09560), xytext=(6, -14), textcoords='offset points', fontsize=8)
    ax.annotate('HSE 0.328', (100, 0.32745), xytext=(-30, 8), textcoords='offset points', fontsize=8)
    ax.annotate('HSE 0.203', (100, 0.20262), xytext=(-30, 8), textcoords='offset points', fontsize=8)
    ax.text(25, 0.72, '25%: failed', fontsize=9, color='#c0392b')
    ax.text(73, 0.60, '75%: failed', fontsize=9, color='#c0392b')
    ax.set_xticks(x)
    ax.set_xticklabels(['0%\n(pristine)', '50%\n(1 M / 2 cages)', '100%\n(1 M / cage)'])
    ax.set_ylabel('band-edge energy difference (eV)')
    ax.set_title('Ca and Ba in qHP: PBE gap vs filling (HSE at 100%)')
    ax.set_ylim(-0.02, 0.98)
    ax.grid(True, axis='y', alpha=0.3)
    ax.legend(fontsize=8, loc='upper right')
    fig.tight_layout()
    fig.savefig(OUT / 'fig1_gap_vs_filling.png', dpi=180)
    plt.close(fig)


def fig_dos():
    # round-4 DOS (0% and 100%) shifted to the midgap; 50% from data/filling_dos_near_ef.csv
    r4 = {}
    r4csv = REPO / 'round4_2026-12-14' / 'data' / 'transport_stage1.csv'
    if r4csv.exists():
        for r in csv.DictReader(open(r4csv)):
            r4[r['system']] = r
    curves = defaultdict(list)
    r4dos = REPO / 'round4_2026-12-14' / 'data' / 'transport_dos_near_ef.csv'
    if r4dos.exists():
        offsets = {}
        for s, r in r4.items():
            vbm = float(r['pbe_vbm']); cbm = float(r['pbe_cbm']); ef = vbm - float(r['pbe_vbm_rel_ef'])
            offsets[s] = ef - 0.5 * (vbm + cbm)
        for r in csv.DictReader(open(r4dos)):
            s = r['system']
            if s in offsets and s in ('qHP_pristine', 'Ca_qHP', 'Ba_qHP'):
                curves[s].append((float(r['energy_rel_ef']) + offsets[s], float(r['dos'])))
    for r in csv.DictReader(open(D / 'filling_dos_near_ef.csv')):
        curves[r['system']].append((float(r['energy_rel_midgap']), float(r['dos'])))
    fig, axes = plt.subplots(1, 2, figsize=(12.0, 4.4), sharey=False)
    for ax, metal, color in [(axes[0], 'Ca', '#2b8cbe'), (axes[1], 'Ba', '#e6a020')]:
        for label, sysname, ls in [('0% (qHP)', 'qHP_pristine', ':'),
                                   ('50%', metal + '_qHP_50pct', '-'),
                                   ('100%', metal + '_qHP', '--')]:
            pts = sorted(curves.get(sysname, []))
            if not pts:
                continue
            e = [p[0] for p in pts]; dd = [p[1] for p in pts]
            ax.plot(e, dd, ls=ls, lw=1.3 if label == '50%' else 1.0,
                    color=color if label == '50%' else ('k' if label == '0%' else '#7f7f7f'),
                    label=label, alpha=0.9)
        ax.set_xlim(-0.6, 0.6)
        ax.set_xlabel('E - midgap (eV)')
        ax.set_title(metal + ' in qHP', fontsize=10)
        ax.grid(True, alpha=0.3)
        ax.legend(fontsize=8)
    axes[0].set_ylabel('DOS (states/eV/cell)')
    fig.suptitle('Density of states aligned at the midgap (PBE, dense k)', fontsize=10)
    fig.tight_layout()
    fig.savefig(OUT / 'fig2_dos_filling.png', dpi=180)
    plt.close(fig)


def fig_hse():
    rows = [r for r in HSE if r['status'] == 'valid']
    labels = [r['system'] for r in rows]
    x = np.arange(len(rows))
    pbe = [float(r['pbe_gap']) for r in rows]
    hse = [float(r['hse_gap']) for r in rows]
    fig, ax = plt.subplots(figsize=(6.6, 4.2))
    ax.bar(x - 0.18, pbe, 0.36, label='PBE', color='#8fbcd4', edgecolor='k', linewidth=0.5)
    ax.bar(x + 0.18, hse, 0.36, label='HSE06', color='#2b8cbe', edgecolor='k', linewidth=0.5)
    for xi, p, h in zip(x, pbe, hse):
        ax.text(xi - 0.18, p + 0.006, '%.3f' % p, ha='center', fontsize=7)
        ax.text(xi + 0.18, h + 0.006, '%.3f' % h, ha='center', fontsize=7)
    ax.set_xticks(x)
    ax.set_xticklabels(labels)
    ax.set_ylabel('band gap (eV)')
    ax.set_title('HSE06 opens the gaps of Ca/Sr/Ba@qHP (4x3x1 k-mesh)')
    ax.legend(fontsize=8)
    ax.grid(True, axis='y', alpha=0.3)
    ax.set_ylim(0, 0.40)
    ax.text(0.02, 0.94, 'qHP pristine HSE failed (mpirun bus error)', transform=ax.transAxes, fontsize=8)
    fig.tight_layout()
    fig.savefig(OUT / 'fig3_hse_vs_pbe.png', dpi=180)
    plt.close(fig)


def fig_adp():
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.6, 4.2))
    systems = [r['system'] for r in ADP]
    x = np.arange(len(systems))
    ax1.bar(x - 0.18, [float(r['x_C2D_N_per_m']) for r in ADP], 0.36, label='x (a)', color='#2b8cbe', edgecolor='k', linewidth=0.5)
    ax1.bar(x + 0.18, [float(r['y_C2D_N_per_m']) for r in ADP], 0.36, label='y (b)', color='#e6a020', edgecolor='k', linewidth=0.5)
    ax1.set_xticks(x); ax1.set_xticklabels(systems)
    ax1.set_ylabel('C2D (N/m)')
    ax1.set_title('2D elastic constant from strain runs', fontsize=10)
    ax1.legend(fontsize=8)
    ax1.grid(True, axis='y', alpha=0.3)
    vals = []
    labels = []
    for r in ADP:
        s = r['system'].replace('_pristine', '')
        for c, ch in [('e', 'e'), ('h', 'h')]:
            for d in ['x', 'y']:
                key = d + '_mu_' + c + '_300'
                if r.get(key):
                    labels.append(s + ' ' + c + '-' + d)
                    vals.append(float(r[key]))
    colors = ['#2b8cbe' if l.endswith('-x') else '#e6a020' for l in labels]
    ypos = np.arange(len(vals))
    ax2.barh(ypos, vals, color=colors, edgecolor='k', linewidth=0.4)
    ax2.set_xscale('log')
    ax2.set_yticks(ypos); ax2.set_yticklabels(labels, fontsize=7)
    ax2.set_xlabel('ADP mobility at 300 K (cm2/Vs)')
    ax2.set_title('ADP mobility (preliminary; qHP e-y mass suspect)', fontsize=9)
    ax2.grid(True, axis='x', alpha=0.3)
    fig.tight_layout()
    fig.savefig(OUT / 'fig4_adp.png', dpi=180)
    plt.close(fig)


if __name__ == '__main__':
    fig_gap()
    fig_dos()
    fig_hse()
    fig_adp()
    print('wrote figures to', OUT)
