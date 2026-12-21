#!/usr/bin/env python3
"""Figures for the round-6 report (filling stage 3 verification)."""
import csv, json
from pathlib import Path
from collections import defaultdict
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
D = ROOT / 'data'
OUT = ROOT / 'figures'
OUT.mkdir(exist_ok=True)
F = list(csv.DictReader(open(D / 'adp_fits_stage3.csv')))
P = list(csv.DictReader(open(D / 'adp_points_stage3.csv')))
BP = list(csv.DictReader(open(D / 'band_path_Ba50.csv')))


def fig_gaps():
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.4, 4.4))
    x = [0, 50, 100]
    ca_pbe = [0.898041, 0.195170, 0.039622]
    ba_pbe = [0.898041, 0.095601, 0.000925]
    ax1.plot(x, ca_pbe, 'o-', color='#2b8cbe', label='Ca qHP', lw=1.6)
    ax1.plot(x, ba_pbe, 's-', color='#e6a020', label='Ba qHP', lw=1.6)
    ax1.plot([50], [0.095516], marker='o', ms=8, mfc='white', mec='#e6a020', mew=1.5, ls='none')
    ax1.annotate('Ba 50% path: 0.0955', (50, 0.095516), xytext=(8, 18), textcoords='offset points', fontsize=8)
    ax1.annotate('0%: 0.898', (0, 0.898), xytext=(6, 5), textcoords='offset points', fontsize=8)
    ax1.annotate('Ca 50%: 0.195', (50, 0.19517), xytext=(4, 8), textcoords='offset points', fontsize=8)
    ax1.annotate('0.096', (50, 0.095601), xytext=(4, -14), textcoords='offset points', fontsize=8)
    ax1.text(22, 0.72, '25%: failed', fontsize=9, color='#c0392b')
    ax1.text(72, 0.55, '75%: failed', fontsize=9, color='#c0392b')
    ax1.set_xticks(x); ax1.set_xticklabels(['0%\n(pristine)', '50%', '100%'])
    ax1.set_ylabel('PBE band-edge energy difference (eV)')
    ax1.set_title('PBE (dense k; Ba50 path as open circle)', fontsize=10)
    ax1.set_ylim(-0.02, 0.98); ax1.grid(True, axis='y', alpha=0.3); ax1.legend(fontsize=8)

    ax2.plot(x, [1.467512, 0.509567, 0.327454], 'o-', color='#2b8cbe', label='Ca qHP', lw=1.6)
    ax2.plot(x, [1.467512, 0.378063, 0.202617], 's-', color='#e6a020', label='Ba qHP', lw=1.6)
    ax2.plot([100], [0.247122], marker='D', ms=7, mfc='white', mec='#2b8cbe', mew=1.5, ls='none', label='Sr 100%')
    ax2.annotate('0%: 1.468', (0, 1.4675), xytext=(6, 4), textcoords='offset points', fontsize=8)
    ax2.annotate('Ca 50%: 0.510', (50, 0.509567), xytext=(4, 8), textcoords='offset points', fontsize=8)
    ax2.annotate('Ba 50%: 0.378', (50, 0.378063), xytext=(4, -14), textcoords='offset points', fontsize=8)
    ax2.annotate('Ca 100%: 0.327', (100, 0.327454), xytext=(-42, 8), textcoords='offset points', fontsize=8)
    ax2.annotate('Ba 100%: 0.203', (100, 0.202617), xytext=(-42, -14), textcoords='offset points', fontsize=8)
    ax2.text(22, 1.05, '25%: failed', fontsize=9, color='#c0392b')
    ax2.text(72, 0.92, '75%: failed', fontsize=9, color='#c0392b')
    ax2.set_xticks(x); ax2.set_xticklabels(['0%\n(pristine)', '50%', '100%'])
    ax2.set_ylabel('HSE06 band gap (eV)')
    ax2.set_title('HSE06 (4x3x1, 7 k-points)', fontsize=10)
    ax2.set_ylim(-0.02, 1.55); ax2.grid(True, axis='y', alpha=0.3); ax2.legend(fontsize=8, loc='center right')
    fig.tight_layout()
    fig.savefig(OUT / 'fig1_gap_vs_filling_pbe_hse.png', dpi=180)
    plt.close(fig)


def fig_adp():
    combos = [('Ba_qHP', 'x'), ('Ba_qHP', 'y'), ('Ca_qHP', 'x'), ('Ca_qHP', 'y')]
    fig, axes = plt.subplots(2, 4, figsize=(15.0, 6.4))
    for j, (sysname, axis) in enumerate(combos):
        pp = sorted([p for p in P if p['system'] == sysname and
                     (p['strain_tag'] == 'eps_0' or p['strain_tag'].startswith(axis + '_'))],
                    key=lambda p: float(p['strain']))
        x = np.array([float(p['strain']) * 100 for p in pp])
        en = np.array([float(p['energy_sigma0_eV']) for p in pp])
        en = en - en[x == 0][0]
        vbm = np.array([float(p['VBM_vac_eV']) for p in pp])
        cbm = np.array([float(p['CBM_vac_eV']) for p in pp])
        fit = next((r for r in F if r['system'] == sysname and r['axis'] == axis), None)
        ax = axes[0, j]
        ax.plot(x, en, 'o', color='#2b8cbe', ms=5)
        if fit and fit['npoints'] == '5':
            c = np.polyfit(x, en, 2)
            xx = np.linspace(min(x), max(x), 50)
            ax.plot(xx, np.polyval(c, xx), '-', color='#2b8cbe', lw=1.0, alpha=0.7)
            ax.set_title('%s %s\nC2D=%.1f N/m, R2=%.3f' % (sysname, axis, float(fit['C2D_N_per_m']), float(fit['energy_R2'])), fontsize=9)
        else:
            ax.set_title('%s %s\n4/5 points (no fit)' % (sysname, axis), fontsize=9)
        ax.set_ylabel('E - E(eps=0) (eV)' if j == 0 else '')
        ax.grid(True, alpha=0.3)
        ax.tick_params(labelsize=7)
        ax2 = axes[1, j]
        ax2.plot(x, vbm - vbm[x == 0][0], 's-', color='#2b8cbe', ms=4, lw=1.0, label='VBM')
        ax2.plot(x, cbm - cbm[x == 0][0], 'o-', color='#e6a020', ms=4, lw=1.0, label='CBM')
        if fit and fit['npoints'] == '5':
            ax2.set_title('E1(h)=%.2f eV (R2=%.2f)\nE1(e)=%.2f eV (R2=%.2f)' % (
                float(fit['hole_E1_eV']), float(fit['hole_R2']),
                float(fit['electron_E1_eV']), float(fit['electron_R2'])), fontsize=8.5)
        else:
            ax2.set_title('missing +1% static; no fit', fontsize=8.5)
        if j == 0:
            ax2.set_ylabel('band edge - vac, shifted (eV)')
        ax2.set_xlabel('strain (%)')
        ax2.grid(True, alpha=0.3); ax2.tick_params(labelsize=7)
        if j == 3:
            ax2.legend(fontsize=7)
    fig.suptitle('Full-fill Ca/Ba@qHP ADP strain fits (energy curvature and band-edge slopes)', fontsize=11)
    fig.tight_layout()
    fig.savefig(OUT / 'fig2_adp_strain_fits.png', dpi=180)
    plt.close(fig)


def fig_band():
    rows = defaultdict(list)
    for r in BP:
        rows[int(r['band'])].append((int(r['k_index']), float(r['energy_rel_ef'])))
    fig, ax = plt.subplots(figsize=(8.8, 4.4))
    cols = ['#2b8cbe' if b <= 245 else '#e6a020' for b in sorted(rows)]
    for b, col in zip(sorted(rows), cols):
        pts = sorted(rows[b])
        ax.plot([p[0] for p in pts], [p[1] for p in pts], color=col, lw=1.1)
    ticks = [0, 39, 79, 119, 159]
    for t in ticks:
        ax.axvline(t, color='k', lw=0.6, alpha=0.35)
    ax.axhline(0, color='k', lw=0.8, ls='--')
    ax.set_xticks(ticks); ax.set_xticklabels(['Gamma', 'X', 'U', 'Y', 'Gamma'])
    ax.set_xlim(0, 159)
    ax.set_ylim(-0.5, 0.5)
    ax.set_ylabel('E - E_F (eV)')
    ax.set_title('Ba@qHP 50%: PBE band structure along Gamma-X-U-Y-Gamma (gap 0.0955 eV)')
    ax.annotate('VBM at X', (39, -0.048), xytext=(42, -0.30), fontsize=8,
                arrowprops=dict(arrowstyle='->', lw=0.7))
    ax.annotate('CBM at Y (sampled)', (119, 0.048), xytext=(95, 0.30), fontsize=8,
                arrowprops=dict(arrowstyle='->', lw=0.7))
    ax.grid(True, alpha=0.25)
    fig.tight_layout()
    fig.savefig(OUT / 'fig3_bandpath_Ba50.png', dpi=180)
    plt.close(fig)


if __name__ == '__main__':
    fig_gaps()
    fig_adp()
    fig_band()
    print('wrote figures to', OUT)
