#!/usr/bin/env python3
"""Electronic-structure and preliminary transport figures (Figs. 6-8).

usage (from the repository root): python3 figures_paper/make_transport_figures.py

Fig. 6  band gap vs cage filling (PBE and HSE06)            round6_2026-12-21/data/gap_comparison.csv
Fig. 7  Seebeck and power factor vs carrier density, 300 K   transport_prelim_2026-12-21/btp2/*.csv
        (BoltzTraP2 on the PBE dense meshes, conduction bands shifted to the HSE gap, constant tau)
Fig. 8  ADP strain fits (C core-potential reference)         round6_2026-12-21/calculations/adp_strain
Writes PDF + 600 dpi PNG and figures_paper/transport_figure_data.csv.
"""
import csv, glob, gzip, os, re
import numpy as np
import matplotlib as mpl
import matplotlib.pyplot as plt

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
OUT = os.path.join(ROOT, 'figures_paper')
mpl.rcParams.update({
    'font.family': 'sans-serif', 'font.sans-serif': ['Liberation Sans', 'Arial', 'Helvetica', 'DejaVu Sans'],
    'font.size': 7, 'axes.labelsize': 7.5, 'axes.titlesize': 7.5, 'xtick.labelsize': 6.5, 'ytick.labelsize': 6.5,
    'legend.fontsize': 6.5, 'axes.linewidth': 0.6, 'xtick.major.width': 0.6, 'ytick.major.width': 0.6,
    'xtick.major.size': 2.5, 'ytick.major.size': 2.5, 'axes.spines.top': False, 'axes.spines.right': False,
    'pdf.fonttype': 42, 'ps.fonttype': 42, 'savefig.dpi': 600, 'axes.edgecolor': '#333333',
    'xtick.color': '#333333', 'ytick.color': '#333333', 'axes.labelcolor': '#191919', 'text.color': '#191919'})
W2 = 7.09
INK, INK2, GRID = '#191919', '#666666', '#d9d9d9'
METAL = {'Ca': ('#257de0', 'o'), 'Ba': ('#f47230', 's'), 'Sr': ('#00b894', '^')}
PRIST = '#4d4d4d'
rows_out = []


def save(fig, name):
    fig.savefig(f'{OUT}/{name}.pdf', bbox_inches='tight'); fig.savefig(f'{OUT}/{name}.png', bbox_inches='tight')
    plt.close(fig)


def panel(ax, lab, x=-0.2):
    ax.text(x, 1.04, lab, transform=ax.transAxes, fontsize=9, fontweight='bold', va='bottom')


# ---------------------------------------------------------------- Fig. 6 gap vs filling
G = {}
for r in csv.DictReader(open(f'{ROOT}/round6_2026-12-21/data/gap_comparison.csv')):
    if not r['status'].startswith('valid') or r['method'] == 'PBE path':
        continue
    sysn = r['system']; f = int(r['filling_pct']); meth = 'HSE' if 'HSE' in r['method'] else 'PBE'
    metal = 'pristine' if sysn.startswith('qHP_pristine') else sysn.split('_')[0]
    G[(metal, f, meth)] = float(r['gap'])
fig, ax = plt.subplots(figsize=(W2 * 0.48, 2.5))
XOFF = {'Ca': -2.5, 'Ba': 0.0, 'Sr': 2.5}     # small x offsets so overlapping markers stay visible
for meth, ls, fill in (('HSE', '-', True), ('PBE', '--', False)):
    g0 = G[('pristine', 0, meth)]
    ax.plot([0], [g0], ls='none', marker='D', ms=4.5, mew=0.9, color=PRIST, mfc=PRIST if fill else 'white',
            mec=PRIST, zorder=4)
    rows_out.append(dict(figure=6, series=f'pristine {meth}', x=0, y=g0))
    for m in ('Ca', 'Ba', 'Sr'):
        col, mk = METAL[m]
        pts = [(f, G[(m, f, meth)]) for f in (50, 100) if (m, f, meth) in G]
        if m != 'Sr':   # connecting line from the shared pristine point
            ax.plot([0] + [f + XOFF[m] for f, _ in pts], [g0] + [g for _, g in pts], ls=ls, color=col, lw=1.0, zorder=2)
        ax.plot([f + XOFF[m] for f, _ in pts], [g for _, g in pts], ls='none', marker=mk, ms=4.5, mew=0.9,
                color=col, mfc=col if fill else 'white', mec=col, zorder=3)
        rows_out += [dict(figure=6, series=f'{m} {meth}', x=f, y=g) for f, g in pts]
ax.set_xticks([0, 50, 100]); ax.set_xticklabels(['0 %\n(0 e$^-$/cage)', '50 %\n(1 e$^-$/cage)', '100 %\n(2 e$^-$/cage)'])
ax.set_xlim(-8, 108); ax.set_ylim(0, 1.6)
ax.set_xlabel('Cage filling (alkaline-earth metal)')
ax.set_ylabel('Band gap (eV)')
ax.yaxis.grid(True, color=GRID, lw=0.5); ax.set_axisbelow(True)
from matplotlib.lines import Line2D
h = [Line2D([], [], color=PRIST, marker='D', ls='none', ms=4.5, label='qHP (no metal)')]
h += [Line2D([], [], color=METAL[m][0], marker=METAL[m][1], ls='none', ms=4.5, label=f'{m}@qHP') for m in ('Ca', 'Ba', 'Sr')]
h += [Line2D([], [], color=INK2, ls='-', marker='o', mfc=INK2, ms=4, label='HSE06'),
      Line2D([], [], color=INK2, ls='--', marker='o', mfc='white', ms=4, label='PBE')]
ax.legend(handles=h, frameon=False, loc='upper right', ncol=1)
save(fig, 'fig6_gap_vs_filling')

# ---------------------------------------------------------------- Fig. 7 Seebeck and power factor vs carrier density
TAU, T0 = 1e-14, 300.0
SER = [('qHP_pristine', 'qHP (no metal)', PRIST, '-'), ('Ca_qHP', 'Ca@qHP 100 %', METAL['Ca'][0], '-'),
       ('Ba_qHP', 'Ba@qHP 100 %', METAL['Ba'][0], '-'), ('Ca_qHP_50pct', 'Ca@qHP 50 %', METAL['Ca'][0], '--'),
       ('Ba_qHP_50pct', 'Ba@qHP 50 %', METAL['Ba'][0], '--')]
fig, axs = plt.subplots(1, 3, figsize=(W2, 2.4), gridspec_kw=dict(wspace=0.38))
for key, lab, col, ls in SER:
    R = [r for r in csv.DictReader(open(f'{ROOT}/transport_prelim_2026-12-21/btp2/btp2_{key}.csv')) if float(r['T']) == T0]
    n = np.array([float(r['n2D_cm2']) for r in R])
    for side, ax_s, sel_ax, comp in (('n', axs[0], axs[1], 'xx'), ('p', None, axs[2], 'yy')):
        m = (n > 0) if side == 'n' else (n < 0)
        nn = np.abs(n[m]); o = np.argsort(nn); nn = nn[o]
        Sx = np.array([float(r[f'S_{comp}_uVK']) for r, k in zip(R, m) if k])[o]
        PF = np.array([float(r[f'PF_teff_{comp}_per_tau']) for r, k in zip(R, m) if k])[o] * TAU * 1e4   # uW cm^-1 K^-2
        w = (nn >= 1e11) & (nn <= 1e14)
        if ax_s is not None:
            ax_s.plot(nn[w], np.abs(Sx[w]), color=col, ls=ls, lw=1.1, label=lab)
        sel_ax.plot(nn[w], PF[w], color=col, ls=ls, lw=1.1, label=lab)
        rows_out += [dict(figure=7, series=f'{lab} {side}-type {comp}', x=a_, y=b_) for a_, b_ in zip(nn[w], PF[w])]
for ax in axs:
    ax.set_xscale('log'); ax.set_xlim(1e11, 1e14)
    ax.yaxis.grid(True, color=GRID, lw=0.5); ax.set_axisbelow(True)
axs[0].set_ylabel('|S$_{xx}$| (μV K$^{-1}$), n type'); axs[0].set_ylim(0, 700)
axs[0].set_xlabel('Electron density (cm$^{-2}$)')
axs[1].set_ylabel('PF$_{xx}$ (μW cm$^{-1}$ K$^{-2}$), n type'); axs[1].set_xlabel('Electron density (cm$^{-2}$)')
axs[2].set_ylabel('PF$_{yy}$ (μW cm$^{-1}$ K$^{-2}$), p type'); axs[2].set_xlabel('Hole density (cm$^{-2}$)')
ymax = max(ax.get_ylim()[1] for ax in axs[1:]); [ax.set_ylim(0, ymax) for ax in axs[1:]]
axs[0].legend(frameon=False, loc='upper right', fontsize=6)
axs[1].text(0.03, 0.97, f'{int(T0)} K, τ = 10$^{{-14}}$ s,\nt$_{{eff}}$ = 7 Å', transform=axs[1].transAxes,
            fontsize=6, color=INK2, va='top')
for ax, l in zip(axs, 'abc'):
    panel(ax, l, -0.28)
save(fig, 'fig7_transport_vs_density')


# ---------------------------------------------------------------- Fig. 8 ADP strain fits (core-potential reference)
def text(p):
    return gzip.open(p, 'rt', errors='replace').read() if p.endswith('.gz') else open(p).read()


def adp_points(M):
    pts = []
    for d in sorted(glob.glob(f'{ROOT}/round6_2026-12-21/calculations/adp_strain/{M}_qHP/*/2_static')):
        if not os.path.exists(f'{d}/OUTCAR.gz'):
            continue
        tag = d.split('/')[-2]
        eps = 0.0 if tag == 'eps_0' else float(tag[2:].replace('pct', '').replace('p', '+').replace('m', '-'))
        L = text(f'{d}/EIGENVAL.gz').split('\n'); nel, nk, nb = (int(float(x)) for x in L[5].split()[:3])
        e, i = [], 6
        for _ in range(nk):
            while not L[i].strip():
                i += 1
            i += 1; e.append([float(L[i + j].split()[1]) for j in range(nb)]); i += nb
        e = np.array(e); nocc = nel // 2
        t = text(f'{d}/OUTCAR.gz')
        blk = t[t.rfind('average (electrostatic) potential at core'):][:40000].split('\n \n')[0]
        core = np.mean([float(x) for _, x in re.findall(r'\s+(\d+)\s+(-?\d+\.\d+)', blk)][:120])
        Etot = float(re.findall(r'energy\(sigma->0\) =\s*(-?\d+\.\d+)', t)[-1])
        pts.append((tag, eps, Etot, e[:, nocc - 1].max() - core, e[:, nocc].min() - core))
    return pts


fig, axs = plt.subplots(2, 4, figsize=(W2, 4.2), gridspec_kw=dict(wspace=0.55, hspace=0.95))
for row, M in enumerate(('Ca', 'Ba')):
    P = adp_points(M); e0 = [p for p in P if p[0] == 'eps_0'][0]
    for col, (dr, what) in enumerate((('x', 'E'), ('x', 'edge'), ('y', 'E'), ('y', 'edge'))):
        ax = axs[row, col]
        pts = sorted([p for p in P if p[0] == 'eps_0' or p[0].startswith(dr + '_')], key=lambda p: p[1])
        x = np.array([p[1] for p in pts])
        if what == 'E':
            y = (np.array([p[2] for p in pts]) - e0[2]) * 1000
            c = np.polyfit(x, y, 2); xx = np.linspace(-1.1, 1.1, 50)
            ax.plot(xx, np.polyval(c, xx), color=INK2, lw=0.8)
            ax.plot(x, y, 'o', color=METAL[M][0], ms=4, mec='white', mew=0.5)
            ax.set_ylabel('ΔE (meV/cell)')
        else:
            for k, lab, mk in ((3, 'VB', 'v'), (4, 'CB', '^')):
                y = (np.array([p[k] for p in pts]) - e0[k]) * 1000
                c = np.polyfit(x / 100, y / 1000, 1); r = y / 1000 - np.polyval(c, x / 100)
                R2 = 1 - (r ** 2).sum() / ((y / 1000 - (y / 1000).mean()) ** 2).sum()
                ax.plot(x, np.polyval(c, x / 100) * 1000, color=METAL[M][0], lw=0.8, ls='-' if k == 4 else ':')
                ax.plot(x, y, mk, color=METAL[M][0], ms=4, mfc='white' if k == 3 else METAL[M][0], mew=0.8,
                        label=f'{lab}: E1 = {c[0]:+.2f} eV, R² = {R2:.2f}')
            ax.set_ylabel('Δ(E$_{edge}$ − V$_{core}$) (meV)')
            ax.legend(frameon=False, fontsize=5.3, loc='upper center', bbox_to_anchor=(0.5, 1.32), handletextpad=0.2)
        ax.set_xlabel(f'Strain ε$_{dr}$ (%)'); ax.set_xticks([-1, 0, 1])
        ax.axhline(0, color=GRID, lw=0.5, zorder=0)
        if col == 0:
            ax.text(-0.62, 0.5, f'{M}@qHP', transform=ax.transAxes, rotation=90, va='center', fontsize=7.5,
                    fontweight='bold')
save(fig, 'fig8_adp_strain_fits')

with open(f'{OUT}/transport_figure_data.csv', 'w', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=['figure', 'series', 'x', 'y']); w.writeheader(); w.writerows(rows_out)
print('written fig6, fig7, fig8 and transport_figure_data.csv')
