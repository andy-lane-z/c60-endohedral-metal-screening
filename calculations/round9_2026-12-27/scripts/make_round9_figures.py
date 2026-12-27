#!/usr/bin/env python3
"""Figures for the round-9 report: failed SCF traces and cage weights."""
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


def fig_cage():
    rows = list(csv.DictReader(open(D / 'cage_weights_bands.csv')))
    fig, axes = plt.subplots(1, 2, figsize=(10.6, 4.0), gridspec_kw={'width_ratios': [1.55, 1]})
    # (a) Ca, Ba: filled cage / empty cage / metal
    ax = axes[0]
    sub = [r for r in rows if r['metal'] in ('Ca', 'Ba')]
    labels = [f"{r['metal']} {r['role']}" for r in sub]
    x = np.arange(len(sub))
    filled = [float(r['metal_cage_pct']) for r in sub]
    empty = [float(r['empty_cage_pct']) for r in sub]
    metal = [float(r['metal_atom_pct']) for r in sub]
    ax.bar(x, filled, 0.62, label='metal-containing cage', color='#2b8cbe')
    ax.bar(x, empty, 0.62, bottom=filled, label='empty cage', color='#cfd8e3')
    ax.bar(x, metal, 0.62, bottom=[a + b for a, b in zip(filled, empty)], label='metal atom', color='#e6a020')
    for xi, a, b, c in zip(x, filled, empty, metal):
        ax.text(xi, a / 2, '%.1f%%' % a, ha='center', va='center', color='white', fontsize=8)
        ax.text(xi, a + b / 2, '%.1f%%' % b, ha='center', va='center', color='#333', fontsize=7.5)
        ax.text(xi, a + b + c / 2, '%.1f%%' % c, ha='center', va='center', color='#333', fontsize=7.5)
    ax.set_xticks(x); ax.set_xticklabels(labels); ax.set_ylim(0, 108); ax.set_ylabel('share of the atomic projection (%)')
    ax.set_title('(a) Ca@qHP 50% and Ba@qHP 50%: one filled, one empty cage', fontsize=9.5)
    ax.legend(fontsize=7, loc='upper center', ncol=3, bbox_to_anchor=(0.5, -0.14), frameon=False); ax.grid(True, axis='y', alpha=0.25)
    # (b) Na: cage1 / cage2 / metal
    ax = axes[1]
    sub = [r for r in rows if r['metal'] == 'Na']
    labels = [f"Na {r['role']}" for r in sub]
    x = np.arange(len(sub))
    c1 = [float(r['cage1_pct']) for r in sub]; c2 = [float(r['cage2_pct']) for r in sub]; metal = [float(r['metal_atom_pct']) for r in sub]
    ax.bar(x, c1, 0.55, label='cage 1', color='#00b894')
    ax.bar(x, c2, 0.55, bottom=c1, label='cage 2', color='#9fe3cf')
    ax.bar(x, metal, 0.55, bottom=[a + b for a, b in zip(c1, c2)], label='metal atom', color='#e6a020')
    for xi, a, b, c in zip(x, c1, c2, metal):
        ax.text(xi, a / 2, '%.0f%%' % a, ha='center', va='center', color='white', fontsize=8)
        ax.text(xi, a + b / 2, '%.0f%%' % b, ha='center', va='center', color='#333', fontsize=8)
        ax.text(xi, 102, 'metal %.0f%%' % c, ha='center', va='bottom', fontsize=7.5, color='#8a6d1f')
    ax.set_xticks(x); ax.set_xticklabels(labels); ax.set_ylim(0, 112); ax.set_ylabel('share (%)')
    ax.set_title('(b) Na@qHP 100%: both cages filled', fontsize=9.5)
    ax.legend(fontsize=7, loc='upper center', ncol=3, bbox_to_anchor=(0.5, -0.14), frameon=False); ax.grid(True, axis='y', alpha=0.25)
    fig.suptitle('Weight of the band-edge states on the cages and the metal atoms (PROCAR, LORBIT=11)', fontsize=10.5)
    fig.tight_layout()
    fig.savefig(OUT / 'fig1_cage_weights.png', dpi=180)
    plt.close(fig)


def fig_profiles():
    rows = list(csv.DictReader(open(D / 'cage_weights_all_bands.csv')))
    fig, axes = plt.subplots(1, 2, figsize=(10.6, 4.1), sharex=True)
    col = {'Ca@qHP 50%': '#2b8cbe', 'Ba@qHP 50%': '#e6a020', 'Na@qHP 100%': '#00b894'}
    for lab, c in col.items():
        sub = sorted([r for r in rows if r['label'] == lab], key=lambda r: int(r['band_offset']))
        xs = [int(r['band_offset']) for r in sub]
        axes[0].plot(xs, [float(r['cage1_pct']) for r in sub], 'o-', color=c, ms=3.5, lw=1.2, label=lab)
        axes[1].plot(xs, [float(r['metal_atom_pct']) for r in sub], 'o-', color=c, ms=3.5, lw=1.2, label=lab)
    for ax in axes:
        ax.axvline(0, color='#555', lw=0.6, ls='--'); ax.axvline(1, color='#555', lw=0.6, ls='--')
        ax.set_xlabel('band offset from the VBM (0 = VBM, 1 = CBM)'); ax.grid(True, alpha=0.25)
    axes[0].set_ylabel('share on cage 1 (%)'); axes[0].set_title('(a) cage 1: the metal-containing cage in Ca/Ba; one of two in Na', fontsize=9)
    axes[1].set_ylabel('share on the metal atom (%)'); axes[1].set_title('(b) the metal atom itself', fontsize=9)
    axes[0].legend(fontsize=7, loc='lower right')
    axes[0].set_ylim(0, 100); axes[1].set_ylim(0, 15)
    axes[1].annotate('max Na 13.2% (band +10)', xy=(10, 13.2), xytext=(-20, -22), textcoords='offset points', fontsize=6.8, color='#007a63', arrowprops=dict(arrowstyle='->', lw=0.6))
    fig.suptitle('Band-resolved cage/metal weights: the band edges live on the filled cage, not on the metal atom', fontsize=10.5)
    fig.tight_layout()
    fig.savefig(OUT / 'fig2_band_profiles.png', dpi=180)
    plt.close(fig)


def fig_failed():
    rows = list(csv.DictReader(open(D / 'failed_scf_steps.csv')))
    fig, ax = plt.subplots(figsize=(8.0, 4.2))
    col = {'06_Ba50_zigzag': '#2b8cbe', '07_Ba50_double': '#e6a020', '17_Ba25': '#c0392b'}
    lab = {'06_Ba50_zigzag': '06 Ba50 zigzag (1b)', '07_Ba50_double': '07 Ba50 double rows (1b)', '17_Ba25': '17 Ba25 relax, run 3'}
    for s, c in col.items():
        sub = sorted([r for r in rows if r['system'] == s], key=lambda r: int(r['step']))
        xs = [int(r['step']) for r in sub]; ys = [float(r['energy_eV']) for r in sub]
        ax.plot(xs, ys, 'o-', color=c, lw=1.3, ms=5, label=lab[s])
    ax.axhspan(-2155, -2150, color='#bbbbbb', alpha=0.45, zorder=0)
    ax.text(1.02, -2152.5, 'physical range ≈ −2152 eV', fontsize=7, va='center', color='#444')
    ax.set_ylim(-2450, 1300)
    ax.set_xlim(0.7, 5.8); ax.set_xticks([1, 2, 3, 4, 5]); ax.set_xlabel('electronic (DAV) step before the abort')
    ax.set_ylabel('total energy (eV)')
    ax.annotate('step 1 = +8808 eV\n(random wavefunctions)', xy=(1, 1200), xytext=(1.15, 1050), fontsize=7.2, color='#444', arrowprops=dict(arrowstyle='->', lw=0.6))
    ax.set_title('Failed SCF traces: random start (+8808 eV) → 5 steps → EDWAV at step 6 (rot.F:805)')
    ax.grid(True, alpha=0.3); ax.legend(fontsize=7.5, loc='upper left', bbox_to_anchor=(0.02, 0.80), framealpha=0.95)
    ax.text(2.75, 880, 'all three stop after DAV 5; EDWAV at step 6', fontsize=7.3, color='#444')
    ax.text(3.1, -2390, 'E(step 5): 06 −2273, 07 −2268, 17 −2263 eV', fontsize=7.0, color='#444')
    fig.tight_layout()
    fig.savefig(OUT / 'fig3_failed_scf.png', dpi=180)
    plt.close(fig)


if __name__ == '__main__':
    fig_cage(); fig_profiles(); fig_failed()
    print('wrote figures to', OUT)
