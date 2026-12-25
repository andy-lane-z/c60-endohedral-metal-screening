#!/usr/bin/env python3
"""Figures for the round-7 report (transport stage 4 + electronic screening)."""
import csv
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


def fig_qTP2():
    Q = list(csv.DictReader(open(D / 'qTP2_full_filling.csv')))
    names = [r['system'].split('@')[0] for r in Q]
    pbe = [float(r['pbe_dense_gap']) for r in Q]
    hse = [float(r['hse_gap']) for r in Q]
    x = np.arange(len(names))
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.8, 4.3))
    ax1.bar(x - 0.18, pbe, 0.36, label='PBE dense', color='#8fbcd4', edgecolor='k', linewidth=0.5)
    ax1.bar(x + 0.18, hse, 0.36, label='HSE06', color='#2b8cbe', edgecolor='k', linewidth=0.5)
    ax1.axhline(0.2, color='#c0392b', ls='--', lw=1.0)
    ax1.text(2.35, 0.21, '0.2 eV screening', color='#c0392b', fontsize=7, ha='right')
    ax1.set_xticks(x); ax1.set_xticklabels(names)
    ax1.set_ylabel('band gap (eV)')
    ax1.set_title('Full-filling M@qTP2: PBE vs HSE06 (4x4x1)', fontsize=10)
    ax1.axhline(0, color='k', lw=0.6)
    for xi, p, h in zip(x, pbe, hse):
        ax1.text(xi - 0.18, p + 0.015 if p >= 0 else p - 0.06, '%.3f' % p, ha='center', fontsize=7)
        ax1.text(xi + 0.18, h + 0.015, '%.3f' % h, ha='center', fontsize=7)
    ax1.set_ylim(-0.18, 0.64)
    ax1.grid(True, axis='y', alpha=0.3)
    ax1.legend(fontsize=8, loc='upper left')
    # HSE qHP vs qTP2
    h5 = {}
    with open(REPO / 'round5_2026-12-18' / 'data' / 'hse_gaps.csv') as fh:
        for r in csv.DictReader(fh):
            h5[r['system']] = r['hse_gap']
    qhp = [float(h5['Ca_qHP']), float(h5['Sr_qHP']), float(h5['Ba_qHP'])]
    ax2.bar(x - 0.18, qhp, 0.36, label='M@qHP (100%)', color='#e6a020', edgecolor='k', linewidth=0.5)
    ax2.bar(x + 0.18, hse, 0.36, label='M@qTP2 (100%)', color='#2b8cbe', edgecolor='k', linewidth=0.5)
    ax2.axhline(0.2, color='#c0392b', ls='--', lw=1.0)
    for xi, a, b in zip(x, qhp, hse):
        ax2.text(xi - 0.18, a + 0.01, '%.3f' % a, ha='center', fontsize=7)
        ax2.text(xi + 0.18, b + 0.01, '%.3f' % b, ha='center', fontsize=7)
    ax2.set_xticks(x); ax2.set_xticklabels(names)
    ax2.set_ylabel('HSE06 gap (eV)')
    ax2.set_title('HSE06: qHP vs qTP2 full filling', fontsize=10)
    ax2.set_ylim(0, 0.56)
    ax2.grid(True, axis='y', alpha=0.3); ax2.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(OUT / 'fig1_qTP2_gaps.png', dpi=180)
    plt.close(fig)


def fig_ca50():
    rows = defaultdict(list)
    for r in csv.DictReader(open(D / 'band_path_Ca50.csv')):
        rows[int(r['band'])].append((int(r['k_index']), float(r['energy_rel_ef'])))
    fig, ax = plt.subplots(figsize=(8.8, 4.4))
    for b in sorted(rows):
        pts = sorted(rows[b])
        ax.plot([p[0] for p in pts], [p[1] for p in pts], color='#2b8cbe' if b <= 245 else '#e6a020', lw=1.1)
    for t in [0, 39, 79, 119, 159]:
        ax.axvline(t, color='k', lw=0.6, alpha=0.35)
    ax.axhline(0, color='k', lw=0.8, ls='--')
    ax.set_xticks([0, 39, 79, 119, 159]); ax.set_xticklabels(['Gamma', 'X', 'U', 'Y', 'Gamma'])
    ax.set_xlim(0, 159); ax.set_ylim(-0.5, 0.5)
    ax.set_ylabel('E - E_F (eV)')
    # locate VBM/CBM from the plotted bands
    vbm = max((e for b in rows if b <= 245 for _, e in rows[b]))
    cbm = min((e for b in rows if b > 245 for _, e in rows[b]))
    vbm_k = [k for b in rows if b <= 245 for k, e in rows[b] if e == vbm][0]
    cbm_k = [k for b in rows if b > 245 for k, e in rows[b] if e == cbm][0]
    ax.set_title('Ca@qHP 50%: PBE band structure (gap 0.1950 eV; VBM at k=0.295, CBM at Y)')
    ax.annotate('VBM (k=0.295)', (vbm_k, vbm), xytext=(5, -0.34), fontsize=8, arrowprops=dict(arrowstyle='->', lw=0.7))
    ax.annotate('CBM at Y', (cbm_k, cbm), xytext=(92, 0.30), fontsize=8, arrowprops=dict(arrowstyle='->', lw=0.7))
    ax.grid(True, alpha=0.25)
    fig.tight_layout()
    fig.savefig(OUT / 'fig2_ca50_bandpath.png', dpi=180)
    plt.close(fig)


def fig_adp():
    A = list(csv.DictReader(open(D / 'adp_stage4_core.csv')))
    labels = [('%s %s' % (r['system'].replace('_qHP', ''), r['axis'])) for r in A]
    x = np.arange(len(A))
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.0, 4.2))
    ax1.bar(x, [float(r['C2D_N_per_m']) for r in A], color='#2b8cbe', edgecolor='k', linewidth=0.5)
    ax1.set_xticks(x); ax1.set_xticklabels(labels)
    ax1.set_ylabel('C2D (N/m)')
    ax1.set_title('2D elastic constant (5-point fits, core reference)', fontsize=10)
    ax1.set_ylim(0, 220)
    for xi, r in zip(x, A):
        ax1.text(xi, float(r['C2D_N_per_m']) + 3, '%.1f' % float(r['C2D_N_per_m']), ha='center', fontsize=8)
    ax1.grid(True, axis='y', alpha=0.3)

    e = [float(r['E1_e']) for r in A]; h = [float(r['E1_h']) for r in A]
    re_ = [float(r['E1_e_R2']) for r in A]; rh = [float(r['E1_h_R2']) for r in A]
    ax2.bar(x - 0.18, e, 0.36, label='electron', color='#2b8cbe', edgecolor='k', linewidth=0.5)
    ax2.bar(x + 0.18, h, 0.36, label='hole', color='#e6a020', edgecolor='k', linewidth=0.5)
    ax2.axhline(0, color='k', lw=0.6)
    for xi, ev, hv, rr, rhh in zip(x, e, h, re_, rh):
        ax2.text(xi - 0.18, ev + (0.04 if ev >= 0 else -0.09), 'R2 %.2f' % rr, ha='center', fontsize=6.5)
        ax2.text(xi + 0.18, hv + (0.04 if hv >= 0 else -0.09), 'R2 %.2f' % rhh, ha='center', fontsize=6.5)
    ax2.set_xticks(x); ax2.set_xticklabels(labels)
    ax2.set_ylabel('E1 (eV)')
    ax2.set_title('Deformation potential E1 (R2 < 0.9 is not usable)', fontsize=10)
    ax2.set_ylim(-1.0, 1.9)
    ax2.grid(True, axis='y', alpha=0.3); ax2.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(OUT / 'fig3_ADP_stage4.png', dpi=180)
    plt.close(fig)


def fig_b():
    rows = list(csv.DictReader(open(D / 'b_group_fmax.csv')))
    by = defaultdict(list)
    for r in rows:
        by[r['system']].append((int(r['ionic_step']), float(r['fmax_eV_A'])))
    fig, ax = plt.subplots(figsize=(7.6, 4.2))
    for name, col in [('zigzag (2x1)', '#2b8cbe'), ('double (1x2)', '#e6a020')]:
        pts = sorted(by[name])
        ax.plot([p[0] for p in pts], [p[1] for p in pts], 'o-', color=col, ms=4, lw=1.2, label=name)
    ax.axhline(0.02, color='#c0392b', ls='--', lw=1.0)
    ax.text(1, 0.0208, 'convergence threshold 0.02 eV/A', color='#c0392b', fontsize=8)
    ax.set_xlabel('ionic step')
    ax.set_ylabel('max force (eV/A)')
    ax.set_title('Ba@qHP 50% alternative arrangements: Fmax history before EDWAV')
    ax.set_yscale('log')
    ax.set_ylim(0.015, 5.0)
    ax.text(1, 0.021, 'convergence threshold 0.02 eV/A', color='#c0392b', fontsize=8)
    ax.grid(True, which='both', alpha=0.25); ax.legend(fontsize=8, loc='upper right')
    ax.annotate('EDWAV at step 25 (last 24)', xy=(24, 0.02525), xytext=(9, 0.10), fontsize=8,
                arrowprops=dict(arrowstyle='->', lw=0.7))
    ax.annotate('EDWAV at step 33 (last 32)', xy=(32, 0.03103), xytext=(22, 0.40), fontsize=8,
                arrowprops=dict(arrowstyle='->', lw=0.7))
    fig.tight_layout()
    fig.savefig(OUT / 'fig4_B_group_fmax.png', dpi=180)
    plt.close(fig)


if __name__ == '__main__':
    fig_qTP2()
    fig_ca50()
    fig_adp()
    fig_b()
    print('wrote figures to', OUT)
