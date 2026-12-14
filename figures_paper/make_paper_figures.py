#!/usr/bin/env python3
"""Publication figures for the endohedral-metal C60 network screen (s block + 3d).

usage (from the repository root): python3 figures_paper/make_paper_figures.py
Writes figures_paper/fig{1..5}_*.pdf/.png (vector PDF + 600 dpi PNG) and
figures_paper/figure_data.csv (every plotted number).

Sources
- s block: round3a_2026-11-23/data/round3a_per_metal.csv; Cs qHP from round 3b.
- Li, Mg: pilot_2026-11-18 and round2_2026-11-19 (Mg qHP = non-magnetic restart 13);
  the values below were recomputed from those OUTCARs.
- 3d: round3b_2026-12-04/data/round3b_per_metal.csv and round3b_cases.csv (usable runs only).
- 4d (isolated cage only) and transport stage 1: round4_2026-12-14/data/.
- PBE-only binding: E(sigma->0) - Edisp from the OUTCARs (s block, isolated cage).
- Experimental ionisation energies and cohesive energies (eV): CRC / Kittel.
"""
import csv, glob, gzip, os, re
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
OUT = os.path.join(ROOT, 'figures_paper')

# ---------------------------------------------------------------- style (double column 180 mm)
mpl.rcParams.update({
    'font.family': 'sans-serif', 'font.sans-serif': ['Liberation Sans', 'Arial', 'Helvetica', 'DejaVu Sans'],
    'font.size': 7, 'axes.labelsize': 7.5, 'axes.titlesize': 7.5, 'xtick.labelsize': 6.5, 'ytick.labelsize': 6.5,
    'legend.fontsize': 6.5, 'axes.linewidth': 0.6, 'xtick.major.width': 0.6, 'ytick.major.width': 0.6,
    'xtick.major.size': 2.5, 'ytick.major.size': 2.5, 'axes.spines.top': False, 'axes.spines.right': False,
    'pdf.fonttype': 42, 'ps.fonttype': 42, 'savefig.dpi': 600, 'axes.edgecolor': '#333333',
    'xtick.color': '#333333', 'ytick.color': '#333333', 'axes.labelcolor': '#191919', 'text.color': '#191919'})
W2 = 7.09  # inches, double column
INK, INK2, GRID, BAND = '#191919', '#666666', '#d9d9d9', '#f2f2f2'
HOST = {'iso': ('#257de0', 'o', 'Isolated C$_{60}$'),
        'qHP': ('#f47230', 's', 'qHP network'),
        'qTP2': ('#00b894', '^', 'qTP network')}

ALK = ['Li', 'Na', 'K', 'Rb', 'Cs']; AE = ['Be', 'Mg', 'Ca', 'Sr', 'Ba']
TM = ['Sc', 'Ti', 'V', 'Cr', 'Mn', 'Fe', 'Co', 'Ni', 'Cu', 'Zn']
TM4 = ['Y', 'Zr', 'Nb', 'Mo', 'Tc', 'Ru', 'Rh', 'Pd', 'Ag', 'Cd']
ORDER = ALK + AE + TM + TM4
COST = {'Li': 5.392 + 1.63, 'Na': 5.139 + 1.113, 'K': 4.341 + 0.934, 'Rb': 4.177 + 0.852, 'Cs': 3.894 + 0.804,
        'Be': 9.323 + 18.211 + 3.32, 'Mg': 7.646 + 15.035 + 1.51, 'Ca': 6.113 + 11.872 + 1.84,
        'Sr': 5.695 + 11.030 + 1.72, 'Ba': 5.212 + 10.004 + 1.90}
ECOH = {'Sc': 3.90, 'Ti': 4.85, 'V': 5.31, 'Cr': 4.10, 'Mn': 2.92, 'Fe': 4.28, 'Co': 4.39, 'Ni': 4.44,
        'Cu': 3.49, 'Zn': 1.35, 'Y': 4.37, 'Zr': 6.25, 'Nb': 7.57, 'Mo': 6.82, 'Tc': 6.85, 'Ru': 6.74,
        'Rh': 5.75, 'Pd': 3.89, 'Ag': 2.95, 'Cd': 1.16}
GROUP = {m: g for row in (TM, TM4) for g, m in zip(range(3, 13), row)}


def f(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


# ---------------------------------------------------------------- data
D = {m: {} for m in ORDER}
for r in csv.DictReader(open(f'{ROOT}/round3a_2026-11-23/data/round3a_per_metal.csv')):
    m = r['metal']
    D[m] = dict(iso=f(r['binding_iso']), qHP=f(r['binding_qHP']), qTP2=f(r['binding_qTP2']),
                poly_qHP=f(r['poly_qHP']), poly_qTP2=f(r['poly_qTP2']),
                disp_iso=f(r['disp_iso']), disp_qHP=f(r['disp_qHP']), disp_qTP2=f(r['disp_qTP2']))
D['Li'] = dict(iso=0.244, qHP=-0.020, qTP2=0.261, poly_qHP=-0.528, poly_qTP2=0.017,
               disp_iso=1.497, disp_qHP=1.331, disp_qTP2=1.433)
D['Mg'] = dict(iso=1.506, qHP=1.428, qTP2=1.392, poly_qHP=-0.157, poly_qTP2=-0.114,
               disp_iso=0.021, disp_qHP=0.014, disp_qTP2=0.010)
cases = {r['path']: r for r in csv.DictReader(open(f'{ROOT}/round3b_2026-12-04/data/round3b_cases.csv'))}
for r in csv.DictReader(open(f'{ROOT}/round3b_2026-12-04/data/round3b_per_metal.csv')):
    m = r['metal']
    if m == 'Cs':
        D['Cs']['qHP'], D['Cs']['poly_qHP'] = f(r['binding_qHP']), f(r['poly_qHP'])
        D['Cs']['disp_qHP'] = f(cases['Cs/2_qHP_Cs_inside_cage']['metal1_disp'])
        continue
    d = dict(iso=f(r['binding_iso']), qHP=f(r['binding_qHP']), qTP2=f(r['binding_qTP2']),
             poly_qHP=f(r['poly_qHP']), poly_qTP2=f(r['poly_qTP2']))
    for h in ('iso', 'qHP', 'qTP2'):
        c = cases.get(r['iso_best_case' if h == 'iso' else f'{h}_case'])
        d[f'disp_{h}'] = f(c['metal1_disp']) if c and c['usable'] == 'True' else None
    D[m] = d


R4 = f'{ROOT}/round4_2026-12-14/data'
for r in csv.DictReader(open(f'{R4}/4d_isolated_per_metal.csv')):
    D[r['metal']] = dict(iso=f(r['binding_iso']), disp_iso=f(r['disp_iso']))


def outcar(path):
    t = gzip.open(path, 'rt', errors='replace').read()
    return (float(re.findall(r'energy\(sigma->0\) =\s*(-?\d+\.\d+)', t)[-1]),
            float(re.findall(r'Edisp \(eV\)\s*(-?\d+\.\d+)', t)[-1]))


def natoms(d):
    return sum(int(x) for x in open(f'{d}/POSCAR').read().split('\n')[6].split())


P = f'{ROOT}/pilot_2026-11-18/calculations'
C60 = outcar(f'{P}/08_REF_isolated_C60_no_metal/OUTCAR.gz')
for m in ALK + AE:   # PBE-only binding, isolated cage
    if m in ('Li', 'Mg'):
        b = f'{P}/{"11" if m == "Li" else "12"}_REF_{m}_bulk_metal'
        isos = [f'{P}/01_isolated_C60_Li_inside'] if m == 'Li' else \
               [f'{P}/02_isolated_C60_Mg_inside_0unpaired', f'{P}/03_isolated_C60_Mg_inside_2unpaired']
    else:
        b = glob.glob(f'{ROOT}/round3a_2026-11-23/calculations/{m}/0_REF_*')[0]
        isos = glob.glob(f'{ROOT}/round3a_2026-11-23/calculations/{m}/1_isolated_*')
    E, Ed = outcar(f'{b}/OUTCAR.gz'); nb = natoms(b)
    best = min(outcar(f'{d}/OUTCAR.gz') for d in isos)
    D[m]['iso_pbe'] = (best[0] - best[1]) - (C60[0] - C60[1]) - (E - Ed) / nb

with open(f'{OUT}/figure_data.csv', 'w', newline='') as fh:
    keys = ['iso', 'qHP', 'qTP2', 'iso_pbe', 'poly_qHP', 'poly_qTP2', 'disp_iso', 'disp_qHP', 'disp_qTP2']
    w = csv.writer(fh); w.writerow(['metal', 'family', 'ionisation_cost_eV', 'Ecoh_exp_eV'] + keys)
    for m in ORDER:
        fam = 'alkali' if m in ALK else 'alkaline-earth' if m in AE else '3d' if m in TM else '4d'
        w.writerow([m, fam, COST.get(m, ''), ECOH.get(m, '')] +
                   ['' if D[m].get(k) is None else round(D[m][k], 4) for k in keys])


def families(ax, ymin, ymax, ylab):
    """Shade alternating element families and label them above the plot."""
    spans = [(0, 4, 'Alkali'), (5, 9, 'Alkaline earth'), (10, 19, '3d transition'), (20, 29, '4d transition')]
    for i, (a, b, name) in enumerate(spans):
        if i % 2 == 1:
            ax.axvspan(a - 0.5, b + 0.5, color=BAND, zorder=0, lw=0)
        ax.text((a + b) / 2, ylab, name, ha='center', va='bottom', fontsize=6.5, color=INK2)
    ax.set_xlim(-0.6, len(ORDER) - 0.4)
    ax.set_xticks(range(len(ORDER))); ax.set_xticklabels(ORDER)


def save(fig, name):
    fig.savefig(f'{OUT}/{name}.pdf', bbox_inches='tight'); fig.savefig(f'{OUT}/{name}.png', bbox_inches='tight')
    plt.close(fig)


# ---------------------------------------------------------------- Fig. 1 binding energy across the series
fig, ax = plt.subplots(figsize=(W2, 2.8))
offs = {'iso': -0.22, 'qHP': 0.0, 'qTP2': 0.22}
for h, (col, mk, lab) in HOST.items():
    xs = [i + offs[h] for i, m in enumerate(ORDER) if D[m].get(h) is not None]
    ys = [D[m][h] for m in ORDER if D[m].get(h) is not None]
    ax.scatter(xs, ys, s=22, marker=mk, color=col, edgecolor='white', linewidth=0.6, zorder=3, label=lab)
ax.axhline(0, color=INK, lw=0.7, zorder=2)
ax.set_ylim(-2.0, 6.9)
families(ax, -2.0, 6.9, 6.35)
ax.set_ylabel('Binding energy vs bulk metal (eV per metal)')
ax.text(29.45, -0.12, 'stable', fontsize=6.5, color=INK2, va='top', ha='right')
ax.text(29.45, 0.12, 'metastable', fontsize=6.5, color=INK2, va='bottom', ha='right')
ax.legend(loc='upper left', bbox_to_anchor=(0.0, 0.93), frameon=False, handletextpad=0.3)
ax.yaxis.grid(True, color=GRID, lw=0.5, zorder=0); ax.set_axisbelow(True)
save(fig, 'fig1_binding_energy_series')

# ---------------------------------------------------------------- Fig. 2 descriptors
fig, axs = plt.subplots(1, 3, figsize=(W2, 2.3), gridspec_kw=dict(wspace=0.42))
for ax, group, title in ((axs[0], ALK, 'Alkali (1 e$^-$)'), (axs[1], AE, 'Alkaline earth (2 e$^-$)')):
    x = [COST[m] for m in group]
    ax.plot(x, [D[m]['iso'] for m in group], color=HOST['iso'][0], lw=1.0, marker='o', ms=4.5,
            mec='white', mew=0.6, label='PBE+D3', zorder=3)
    ax.plot(x, [D[m]['iso_pbe'] for m in group], color=HOST['iso'][0], lw=1.0, ls='--', marker='o', ms=4.5,
            mfc='white', mec=HOST['iso'][0], mew=0.9, label='PBE only', zorder=3)
    for m in group:
        off = (9, -3) if m == 'Ca' else (0, 4)
        ax.annotate(m, (COST[m], max(D[m]['iso'], D[m]['iso_pbe'])), xytext=off, textcoords='offset points',
                    ha='center', fontsize=6.5, color=INK)
    ax.axhline(0, color=INK, lw=0.6)
    ax.set_xlabel('Ionisation cost $\\Sigma I_k + E_{\\rm coh}$ (eV)')
    ax.set_title(title, loc='left', fontsize=7, color=INK2)
axs[0].set_ylabel('Binding energy, isolated C$_{60}$ (eV)')
axs[0].legend(frameon=False, loc='lower right', handlelength=2.2)
ax = axs[2]
for row, fill, ls, lab in ((TM, True, '-', '3d'), (TM4, False, '--', '4d')):
    ms_ = [m for m in row if D[m].get('iso') is not None]
    x = [GROUP[m] for m in ms_]; y = [D[m]['iso'] - ECOH[m] for m in ms_]
    ax.plot(x, y, color=HOST['iso'][0], lw=1.0, ls=ls, marker='o', ms=4.5, mew=0.9,
            mfc=HOST['iso'][0] if fill else 'white', mec=HOST['iso'][0] if not fill else 'white', label=lab, zorder=3)
ax.axhline(0, color=INK, lw=0.6)
ax.set_xticks(range(3, 13)); ax.set_xlim(2.5, 12.5); ax.set_ylim(-4.7, 1.6)
ax.set_xticklabels([f'{a}\n{b}' for a, b in zip(TM, TM4)], fontsize=6)
ax.set_xlabel('Group 3 → 12 (3d top, 4d bottom)')
ax.set_ylabel('$E_{\\rm bind} - E_{\\rm coh}$ (eV)')
ax.set_title('Transition metals', loc='left', fontsize=7, color=INK2)
ax.legend(frameon=False, loc='lower right', handlelength=2.2)
for a, lab in zip(axs, 'abc'):
    a.text(-0.30, 1.06, lab, transform=a.transAxes, fontsize=9, fontweight='bold', va='bottom')
save(fig, 'fig2_stability_descriptors')

# ---------------------------------------------------------------- Fig. 3 polymerisation effect (topology selectivity)
ms = [m for m in ORDER if D[m].get('poly_qHP') is not None or D[m].get('poly_qTP2') is not None]
fig, ax = plt.subplots(figsize=(W2 * 0.62, 2.4))
w = 0.36
for j, (h, key, scale) in enumerate((('qHP', 'poly_qHP', 0.5), ('qTP2', 'poly_qTP2', 1.0))):
    col, mk, lab = HOST[h]
    xs = [i + (j - 0.5) * (w + 0.04) for i, m in enumerate(ms) if D[m].get(key) is not None]
    ys = [D[m][key] * scale for m in ms if D[m].get(key) is not None]
    ax.bar(xs, ys, width=w, color=col, edgecolor='white', linewidth=0.5, zorder=3,
           label=f'{lab}')
ax.axhline(0, color=INK, lw=0.7, zorder=4)
ax.set_xticks(range(len(ms))); ax.set_xticklabels(ms)
ax.set_xlim(-0.6, len(ms) - 0.4)
ax.set_ylabel('$\\Delta E_{\\rm poly}$ (eV per cage)')
ax.yaxis.grid(True, color=GRID, lw=0.5, zorder=0); ax.set_axisbelow(True)
ax.legend(frameon=False, loc='lower right')
ax.text(0.01, 0.99, 'negative: the metal stabilises the intercage bonds', transform=ax.transAxes,
        fontsize=6, color=INK2, va='top')
save(fig, 'fig3_polymerisation_effect')

# ---------------------------------------------------------------- Fig. 4 metal position
fig, ax = plt.subplots(figsize=(W2, 2.3))
for h, key in (('iso', 'disp_iso'), ('qHP', 'disp_qHP'), ('qTP2', 'disp_qTP2')):
    col, mk, lab = HOST[h]
    xs = [i + offs[h] for i, m in enumerate(ORDER) if D[m].get(key) is not None]
    ys = [D[m][key] for m in ORDER if D[m].get(key) is not None]
    ax.scatter(xs, ys, s=22, marker=mk, color=col, edgecolor='white', linewidth=0.6, zorder=3, label=lab)
ax.set_ylim(-0.1, 2.25)
families(ax, -0.1, 2.25, 2.08)
ax.set_ylabel('Metal displacement from cage centre (Å)')
ax.yaxis.grid(True, color=GRID, lw=0.5, zorder=0); ax.set_axisbelow(True)
ax.legend(loc='upper left', bbox_to_anchor=(0.0, 0.93), frameon=False, handletextpad=0.3)
save(fig, 'fig4_metal_position')
# ---------------------------------------------------------------- Fig. 5 metal modes and DOS near E_F (transport stage 1)
T = {r['system']: r for r in csv.DictReader(open(f'{R4}/transport_stage1.csv'))}
H = {}
for r in csv.DictReader(open(f'{R4}/transport_hessian.csv')):
    H.setdefault(r['system'], []).append(float(r['freq_thz']))
DOS = {}
for r in csv.DictReader(open(f'{R4}/transport_dos_near_ef.csv')):
    DOS.setdefault(r['system'], []).append((float(r['energy_rel_ef']), float(r['dos'])))
fig = plt.figure(figsize=(W2, 2.5))
gs = fig.add_gridspec(1, 2, width_ratios=[1.0, 1.25], wspace=0.36)
ax = fig.add_subplot(gs[0])
sysorder = ['Ca', 'Sr', 'Ba', 'Na', 'Cs']
for i, m in enumerate(sysorder):
    fr = H[f'{m}_qHP']
    ax.scatter([i] * len(fr), fr, s=160, color=HOST['qHP'][0], marker='_', linewidth=1.4, zorder=3)
    ax.text(i, 9.0, f'{D[m]["disp_qHP"]:.2f} Å', ha='center', fontsize=6, color=INK2)
ax.text(-0.45, 9.7, 'metal offset from cage centre:', fontsize=6, color=INK2)
ax.set_xticks(range(len(sysorder))); ax.set_xticklabels([f'{m}@qHP' for m in sysorder], rotation=0)
ax.set_xlim(-0.5, len(sysorder) - 0.5); ax.set_ylim(0, 10.3)
ax.set_ylabel('Metal vibrational frequency (THz)')
ax.yaxis.grid(True, color=GRID, lw=0.5, zorder=0); ax.set_axisbelow(True)
ax.text(-0.22, 1.04, 'a', transform=ax.transAxes, fontsize=9, fontweight='bold', va='bottom')
sub = gs[1].subgridspec(4, 1, hspace=0.12)
panels = [('qHP_pristine', 'qHP (no metal)'), ('Ca_qHP', 'Ca@qHP'), ('Ba_qHP', 'Ba@qHP'), ('Na_qHP', 'Na@qHP')]
for k, (key, lab) in enumerate(panels):
    a = fig.add_subplot(sub[k])
    e, d = zip(*sorted(DOS[key]))
    a.fill_between(e, d, color=HOST['qHP'][0], alpha=0.25, lw=0)
    a.plot(e, d, color=HOST['qHP'][0], lw=0.8)
    a.axvline(0, color=INK, lw=0.6, ls=':')
    a.set_xlim(-1.0, 1.0); a.set_ylim(0, 60); a.set_yticks([0, 50])
    gap = float(T[key]['pbe_gap'])
    note = f'gap {gap:.2f} eV' if gap > 0.02 else ('metal' if gap < 0 else 'semimetal')
    a.text(1.02, 0.62, lab, transform=a.transAxes, fontsize=6.3, va='center', ha='left', color=INK)
    a.text(1.02, 0.28, note, transform=a.transAxes, fontsize=6.0, va='center', ha='left', color=INK2)
    if k < 3:
        a.set_xticklabels([])
    if k == 0:
        a.text(-0.2, 1.12, 'b', transform=a.transAxes, fontsize=9, fontweight='bold', va='bottom')
a.set_xlabel('$E - E_{\\rm F}$ (eV)')
fig.text(0.468, 0.5, 'DOS (states eV$^{-1}$ cell$^{-1}$)', rotation=90, va='center', fontsize=7)
save(fig, 'fig5_metal_modes_and_dos')
print('written to', OUT)
for m in ORDER:
    print(m, {k: (round(v, 2) if isinstance(v, float) else v) for k, v in D[m].items()})
