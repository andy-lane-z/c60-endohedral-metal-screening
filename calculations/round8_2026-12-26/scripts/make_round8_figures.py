#!/usr/bin/env python3
"""Figures for the round-8 report: stage-5 DPT strain fits and qTP2 metal Hessians."""
import csv
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
D = ROOT / 'data'
OUT = ROOT / 'figures'
OUT.mkdir(exist_ok=True)


def fig_strain():
    rows = list(csv.DictReader(open(D / 'dpt_strains.csv')))
    fig, axes = plt.subplots(2, 2, figsize=(11.0, 7.4))
    colors = {('Sr', 'x'): '#2b8cbe', ('Sr', 'y'): '#7fb8d8', ('Ca', 'x'): '#e6a020', ('Ca', 'y'): '#f0c878'}
    for M in ['Sr', 'Ca']:
        for ax_i, axis in [(0, 'x'), (1, 'y')]:
            pass
    # (a) energy
    ax = axes[0, 0]
    for M, axis in [('Sr', 'x'), ('Sr', 'y'), ('Ca', 'x'), ('Ca', 'y')]:
        sub = sorted([r for r in rows if r['metal'] == M and (r['strain_tag'] == 'eps_0' or r['axis'] == axis)], key=lambda r: float(r['strain']))
        ax.plot([float(r['strain']) * 100 for r in sub], [float(r['E_rel_meV']) for r in sub], 'o-', color=colors[M, axis], ms=4, lw=1.2, label=f'{M} {axis}')
    ax.axhline(0, color='k', lw=0.6); ax.set_xlabel('strain (%)'); ax.set_ylabel('E - E(0) (meV/cell)')
    ax.set_title('(a) total energy'); ax.grid(True, alpha=0.3); ax.legend(fontsize=7, ncol=2)
    # (b) VBM
    ax = axes[0, 1]
    for M, axis in [('Sr', 'x'), ('Sr', 'y'), ('Ca', 'x'), ('Ca', 'y')]:
        sub = sorted([r for r in rows if r['metal'] == M and (r['strain_tag'] == 'eps_0' or r['axis'] == axis)], key=lambda r: float(r['strain']))
        ax.plot([float(r['strain']) * 100 for r in sub], [float(r['dVB_meV']) for r in sub], 'o-', color=colors[M, axis], ms=4, lw=1.2, label=f'{M} {axis}')
    ax.axhline(0, color='k', lw=0.6); ax.set_xlabel('strain (%)'); ax.set_ylabel('VBM - vacuum$_{mean}$ shift (meV)')
    ax.set_title('(b) valence-band edge'); ax.grid(True, alpha=0.3)
    # (c) CBM
    ax = axes[1, 0]
    for M, axis in [('Sr', 'x'), ('Sr', 'y'), ('Ca', 'x'), ('Ca', 'y')]:
        sub = sorted([r for r in rows if r['metal'] == M and (r['strain_tag'] == 'eps_0' or r['axis'] == axis)], key=lambda r: float(r['strain']))
        ax.plot([float(r['strain']) * 100 for r in sub], [float(r['dCB_meV']) for r in sub], 'o-', color=colors[M, axis], ms=4, lw=1.2, label=f'{M} {axis}')
    ax.axhline(0, color='k', lw=0.6); ax.set_xlabel('strain (%)'); ax.set_ylabel('CBM - vacuum$_{mean}$ shift (meV)')
    ax.set_title('(c) conduction-band edge'); ax.grid(True, alpha=0.3)
    # (d) gap
    ax = axes[1, 1]
    for M, axis in [('Sr', 'x'), ('Sr', 'y'), ('Ca', 'x'), ('Ca', 'y')]:
        sub = sorted([r for r in rows if r['metal'] == M and (r['strain_tag'] == 'eps_0' or r['axis'] == axis)], key=lambda r: float(r['strain']))
        ax.plot([float(r['strain']) * 100 for r in sub], [float(r['gap']) for r in sub], 'o-', color=colors[M, axis], ms=4, lw=1.2, label=f'{M} {axis}')
    ax.axhline(0, color='#c0392b', ls='--', lw=1.0)
    ax.text(-1.02, 0.004, 'band overlap (gap < 0)', color='#c0392b', fontsize=7)
    ax.set_xlabel('strain (%)'); ax.set_ylabel('CBM - VBM (eV)')
    ax.set_title('(d) PBE band-edge difference'); ax.grid(True, alpha=0.3); ax.legend(fontsize=7, ncol=2)
    fig.suptitle('Stage-5 DPT strain series: Sr@qTP2 and Ca@qTP2 (PBE, 61-atom cells)', fontsize=11)
    fig.tight_layout()
    fig.savefig(OUT / 'fig1_dpt_strain_series.png', dpi=180)
    plt.close(fig)


def fig_hessian():
    rows = list(csv.DictReader(open(D / 'hessian_qTP2.csv')))
    comp = list(csv.DictReader(open(D / 'hessian_comparison.csv')))
    qhp = {}
    for r in comp:
        qhp[r['metal']] = [float(x) for x in r['qHP_modes_THz'].split('; ')]
    metals = ['Ca', 'Sr', 'Ba']
    fig, ax = plt.subplots(figsize=(8.2, 4.3))
    for i, M in enumerate(metals):
        qf = qhp[M]
        tf = sorted([float(r['freq_THz']) for r in rows if r['metal'] == M])
        ax.plot([i - 0.16, i - 0.16], [min(qf), max(qf)], color='#9a9a9a', lw=1.2, zorder=1)
        ax.scatter([i - 0.16] * len(qf), qf, s=34, facecolor='white', edgecolor='#6b6b6b', linewidth=1.0, zorder=3, label='qHP (6 modes)' if i == 0 else None)
        ax.plot([i + 0.16, i + 0.16], [min(tf), max(tf)], color='#2b8cbe', lw=1.2, zorder=1)
        ax.scatter([i + 0.16] * len(tf), tf, s=40, color='#2b8cbe', edgecolor='white', linewidth=0.6, zorder=4, label='qTP2 (3 modes)' if i == 0 else None)
        ax.annotate('%.2f' % min(tf), (i + 0.16, min(tf)), xytext=(6, -10), textcoords='offset points', fontsize=7.5, color='#2b8cbe')
        ax.annotate('%.2f' % min(qf), (i - 0.16, min(qf)), xytext=(-30, -10), textcoords='offset points', fontsize=7.5, color='#555555')
    ax.set_xticks(range(3)); ax.set_xticklabels([f'{m}@qHP / {m}@qTP2' for m in metals])
    ax.set_ylabel('metal vibrational frequency (THz)')
    ax.set_title('Metal modes with the carbon cage fixed: qHP (round 4) vs qTP2 (this round)')
    ax.set_ylim(0, 9.2); ax.grid(True, axis='y', alpha=0.3)
    ax.legend(fontsize=8, loc='upper right')
    fig.tight_layout()
    fig.savefig(OUT / 'fig2_hessian_qhp_qtp2.png', dpi=180)
    plt.close(fig)


def fig_dpt_pf():
    fits = list(csv.DictReader(open(D / 'dpt_stage5_fits.csv')))
    pf = list(csv.DictReader(open(D / 'dpt_stage5_pf.csv')))
    labels = [f"{r['system'].replace('_qTP2', '')} {r['direction']} {r['carrier']}" for r in fits]
    x = np.arange(len(fits))
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.4, 4.3))
    cols = ['#2b8cbe' if r['carrier'] == 'n' else '#e6a020' for r in fits]
    ax1.bar(x, [abs(float(r['E1_vacmean_eV'])) for r in fits], color=cols, edgecolor='k', linewidth=0.4)
    for xi, r in zip(x, fits):
        e = abs(float(r['E1_vacmean_eV'])); ax1.text(xi, e + 0.07, '%.2f' % e, ha='center', fontsize=7)
    ax1.set_xticks(x); ax1.set_xticklabels(labels, fontsize=7.5)
    ax1.set_ylabel('|E1| (eV)'); ax1.set_ylim(0, 4.4)
    ax1.set_title('Deformation potential (vacuum-mean reference)', fontsize=10); ax1.grid(True, axis='y', alpha=0.3)

    # DPT PF at 300 K, both treatments (range)
    y = np.arange(len(fits))
    for yi, r in zip(y, fits):
        v = [float(q['PF_uW_cmK2']) for q in pf if q['system'] == r['system'] and q['direction'] == r['direction']
             and q['carrier'] == r['carrier'] and q['T_K'] == '300']
        lo, hi = min(v), max(v)
        ax2.plot([lo, hi], [yi, yi], color=cols[yi], lw=2.5, solid_capstyle='round', zorder=2)
        ax2.scatter([lo, hi], [yi, yi], color=cols[yi], s=16, zorder=3)
        ax2.text(hi * 1.25, yi, '%.0f–%.0f' % (lo, hi), va='center', fontsize=6.8)
    ax2.set_xscale('log'); ax2.set_xlim(10, 4e5)
    ax2.set_yticks(y); ax2.set_yticklabels(labels, fontsize=7.5); ax2.invert_yaxis()
    ax2.set_xlabel('PF at 300 K (μW cm$^{-1}$ K$^{-2}$), DPT tau')
    ax2.set_title('DPT power factor: acoustic-phonon upper bounds', fontsize=10)
    ax2.axvline(100, color='#c0392b', ls='--', lw=0.8)
    ax2.text(110, 7.35, 'Ca y p: E1 0.28 eV → τ ≈ 25 ps; formal upper bound, not predictive', color='#c0392b', fontsize=6.8, ha='left', va='bottom')
    ax2.grid(True, axis='x', which='both', alpha=0.25)
    fig.tight_layout()
    fig.savefig(OUT / 'fig3_dpt_stage5_e1_pf.png', dpi=180)
    plt.close(fig)


if __name__ == '__main__':
    fig_strain()
    fig_hessian()
    fig_dpt_pf()
    print('wrote figures to', OUT)
