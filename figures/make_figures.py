#!/usr/bin/env python3
"""All figures for the endohedral-metal C60 network project.

usage (from anywhere):  python3 figures/make_figures.py

Every panel is drawn by its own function and written three times:
  figures/panels/<panel>.pdf/.png     the single panel (no panel letter)
  figures/data/<panel>.csv            every number plotted in that panel
  figures/combined/<figure>.pdf/.png  the assembled multi-panel figure (with letters)
All inputs are read from calculations/ (see calculations/README.md).
PDF is vector (fonts embedded as TrueType); PNG is 600 dpi.
"""
import csv, glob, gzip, os, re
import numpy as np
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
C = os.path.join(ROOT, 'calculations')
R0, PIL, R3A, R3B, R4, R5, R6, R7, TS = (f'{C}/{d}' for d in (
    'round0_centre_start_32metals_2026-10', 'pilot_2026-11-18', 'round3a_2026-11-23', 'round3b_2026-12-04',
    'round4_2026-12-14', 'round5_2026-12-18', 'round6_2026-12-21', 'round7_2026-12-25',
    'transport_screening_2026-12-25'))
for sub in ('panels', 'data', 'combined'):
    os.makedirs(f'{HERE}/{sub}', exist_ok=True)

mpl.rcParams.update({
    'font.family': 'sans-serif', 'font.sans-serif': ['Liberation Sans', 'Arial', 'Helvetica', 'DejaVu Sans'],
    'font.size': 7, 'axes.labelsize': 7.5, 'axes.titlesize': 7.5, 'xtick.labelsize': 6.5, 'ytick.labelsize': 6.5,
    'legend.fontsize': 6.5, 'axes.linewidth': 0.6, 'xtick.major.width': 0.6, 'ytick.major.width': 0.6,
    'xtick.major.size': 2.5, 'ytick.major.size': 2.5, 'axes.spines.top': False, 'axes.spines.right': False,
    'pdf.fonttype': 42, 'ps.fonttype': 42, 'savefig.dpi': 600, 'axes.edgecolor': '#333333',
    'xtick.color': '#333333', 'ytick.color': '#333333', 'axes.labelcolor': '#191919', 'text.color': '#191919'})
W2, W1 = 7.09, 3.46            # double / single column width (in)
INK, INK2, GRID, BAND = '#191919', '#666666', '#d9d9d9', '#f2f2f2'
HOST = {'iso': ('#257de0', 'o', 'Isolated C$_{60}$'), 'qHP': ('#f47230', 's', 'qHP network'),
        'qTP2': ('#00b894', '^', 'qTP network')}
METAL = {'Ca': ('#257de0', 'o'), 'Ba': ('#f47230', 's'), 'Sr': ('#00b894', '^')}
PRIST = '#4d4d4d'
CLS = {'pass': '#257de0', 'pending': '#f4b400', 'fail': '#d93025'}

ALK = ['Li', 'Na', 'K', 'Rb', 'Cs']; AE = ['Be', 'Mg', 'Ca', 'Sr', 'Ba']
TM = ['Sc', 'Ti', 'V', 'Cr', 'Mn', 'Fe', 'Co', 'Ni', 'Cu', 'Zn']
TM4 = ['Y', 'Zr', 'Nb', 'Mo', 'Tc', 'Ru', 'Rh', 'Pd', 'Ag', 'Cd']
ORDER = ALK + AE + TM + TM4
# experimental ionisation energies + cohesive energies (eV; CRC Handbook / Kittel)
COST = {'Li': 5.392 + 1.63, 'Na': 5.139 + 1.113, 'K': 4.341 + 0.934, 'Rb': 4.177 + 0.852, 'Cs': 3.894 + 0.804,
        'Be': 9.323 + 18.211 + 3.32, 'Mg': 7.646 + 15.035 + 1.51, 'Ca': 6.113 + 11.872 + 1.84,
        'Sr': 5.695 + 11.030 + 1.72, 'Ba': 5.212 + 10.004 + 1.90}
ECOH = {'Sc': 3.90, 'Ti': 4.85, 'V': 5.31, 'Cr': 4.10, 'Mn': 2.92, 'Fe': 4.28, 'Co': 4.39, 'Ni': 4.44,
        'Cu': 3.49, 'Zn': 1.35, 'Y': 4.37, 'Zr': 6.25, 'Nb': 7.57, 'Mo': 6.82, 'Tc': 6.85, 'Ru': 6.74,
        'Rh': 5.75, 'Pd': 3.89, 'Ag': 2.95, 'Cd': 1.16}
GROUP = {m: g for row in (TM, TM4) for g, m in zip(range(3, 13), row)}


def num(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def text(p):
    return gzip.open(p, 'rt', errors='replace').read() if p.endswith('.gz') else open(p).read()


def grid(ax):
    ax.yaxis.grid(True, color=GRID, lw=0.5, zorder=0); ax.set_axisbelow(True)


# ================================================================ data: energies and positions
D = {m: {} for m in ORDER}
for r in csv.DictReader(open(f'{R3A}/data/round3a_per_metal.csv')):
    D[r['metal']] = dict(iso=num(r['binding_iso']), qHP=num(r['binding_qHP']), qTP2=num(r['binding_qTP2']),
                         poly_qHP=num(r['poly_qHP']), poly_qTP2=num(r['poly_qTP2']),
                         disp_iso=num(r['disp_iso']), disp_qHP=num(r['disp_qHP']), disp_qTP2=num(r['disp_qTP2']))
# Li, Mg: pilot + round 2 (Mg qHP = non-magnetic restart 13), recomputed from the OUTCARs
D['Li'] = dict(iso=0.244, qHP=-0.020, qTP2=0.261, poly_qHP=-0.528, poly_qTP2=0.017,
               disp_iso=1.497, disp_qHP=1.331, disp_qTP2=1.433)
D['Mg'] = dict(iso=1.506, qHP=1.428, qTP2=1.392, poly_qHP=-0.157, poly_qTP2=-0.114,
               disp_iso=0.021, disp_qHP=0.014, disp_qTP2=0.010)
cases = {r['path']: r for r in csv.DictReader(open(f'{R3B}/data/round3b_cases.csv'))}
for r in csv.DictReader(open(f'{R3B}/data/round3b_per_metal.csv')):
    m = r['metal']
    if m == 'Cs':
        D['Cs']['qHP'], D['Cs']['poly_qHP'] = num(r['binding_qHP']), num(r['poly_qHP'])
        D['Cs']['disp_qHP'] = num(cases['Cs/2_qHP_Cs_inside_cage']['metal1_disp'])
        continue
    d = dict(iso=num(r['binding_iso']), qHP=num(r['binding_qHP']), qTP2=num(r['binding_qTP2']),
             poly_qHP=num(r['poly_qHP']), poly_qTP2=num(r['poly_qTP2']))
    for h in ('iso', 'qHP', 'qTP2'):
        c = cases.get(r['iso_best_case' if h == 'iso' else f'{h}_case'])
        d[f'disp_{h}'] = num(c['metal1_disp']) if c and c['usable'] == 'True' else None
    D[m] = d
for r in csv.DictReader(open(f'{R4}/data/4d_isolated_per_metal.csv')):
    D[r['metal']] = dict(iso=num(r['binding_iso']), disp_iso=num(r['disp_iso']))


def outcar_E(path):
    t = text(path)
    return (float(re.findall(r'energy\(sigma->0\) =\s*(-?\d+\.\d+)', t)[-1]),
            float(re.findall(r'Edisp \(eV\)\s*(-?\d+\.\d+)', t)[-1]))


def natoms(d):
    return sum(int(x) for x in open(f'{d}/POSCAR').read().split('\n')[6].split())


P = f'{PIL}/calculations'
C60 = outcar_E(f'{P}/08_REF_isolated_C60_no_metal/OUTCAR.gz')
for m in ALK + AE:   # PBE-only binding (D3 removed from every term), isolated cage
    if m in ('Li', 'Mg'):
        b = f'{P}/{"11" if m == "Li" else "12"}_REF_{m}_bulk_metal'
        isos = [f'{P}/01_isolated_C60_Li_inside'] if m == 'Li' else \
               [f'{P}/02_isolated_C60_Mg_inside_0unpaired', f'{P}/03_isolated_C60_Mg_inside_2unpaired']
    else:
        b = glob.glob(f'{R3A}/calculations/{m}/0_REF_*')[0]
        isos = glob.glob(f'{R3A}/calculations/{m}/1_isolated_*')
    E, Ed = outcar_E(f'{b}/OUTCAR.gz'); nb = natoms(b)
    best = min(outcar_E(f'{d}/OUTCAR.gz') for d in isos)
    D[m]['iso_pbe'] = (best[0] - best[1]) - (C60[0] - C60[1]) - (E - Ed) / nb


# ================================================================ panel registry
PANELS = {}


def panel(name, size):
    def deco(fn):
        PANELS[name] = (fn, size)
        return fn
    return deco


def families(ax, ylab):
    spans = [(0, 4, 'Alkali'), (5, 9, 'Alkaline earth'), (10, 19, '3d transition'), (20, 29, '4d transition')]
    for i, (a, b, nm) in enumerate(spans):
        if i % 2 == 1:
            ax.axvspan(a - 0.5, b + 0.5, color=BAND, zorder=0, lw=0)
        ax.text((a + b) / 2, ylab, nm, ha='center', va='bottom', fontsize=6.5, color=INK2)
    ax.set_xlim(-0.6, len(ORDER) - 0.4); ax.set_xticks(range(len(ORDER))); ax.set_xticklabels(ORDER)


OFFS = {'iso': -0.22, 'qHP': 0.0, 'qTP2': 0.22}

# ---------------------------------------------------------------- Fig. 1 method: the centre-start symmetry trap
S0 = list(csv.DictReader(open(f'{R0}/data/screening_summary.csv')))


@panel('fig1a_centre_start_ionic_steps', (W2 * 0.55, 2.3))
def p1a(fig, spec):
    ax = fig.add_subplot(spec); rows = []
    for i, r in enumerate(S0):
        n = int(r['n_ionic_steps']); c = r['source_classification']
        ax.bar(i, n, color=CLS[c], width=0.75, lw=0, zorder=3)
        rows.append(dict(metal=r['metal'], classification=c, ionic_steps=n,
                         final_fmax_eVA=float(r['final_force_max_eVA'])))
    ax.set_yscale('log'); ax.set_ylim(0.8, 120)
    ax.set_xticks(range(len(S0))); ax.set_xticklabels([r['metal'] for r in S0], rotation=90, fontsize=5.8)
    ax.set_xlim(-0.6, len(S0) - 0.4)
    ax.set_ylabel('Ionic steps to stop (centre start)')
    ax.legend(handles=[Line2D([], [], color=v, marker='s', ls='none', ms=5, label=k) for k, v in CLS.items()],
              frameon=False, ncol=3, loc='upper left', handletextpad=0.1, columnspacing=0.8)
    grid(ax)
    return rows


@panel('fig1b_centre_vs_offcentre_displacement', (W2 * 0.40, 2.3))
def p1b(fig, spec):
    ax = fig.add_subplot(spec); rows = []
    s0 = {r['metal']: float(r['metal_disp_from_centre']) for r in S0}
    ms = [m for m in ORDER if m in s0 and D[m].get('disp_iso') is not None]
    floor = 1e-6
    for i, m in enumerate(ms):
        a, b = max(s0[m], floor), max(D[m]['disp_iso'], floor)
        ax.plot([i, i], [a, b], color=GRID, lw=0.8, zorder=1)
        ax.scatter(i, a, s=14, marker='o', color='white', edgecolor=INK2, lw=0.7, zorder=3)
        ax.scatter(i, b, s=16, marker='o', color=HOST['iso'][0], edgecolor='white', lw=0.5, zorder=3)
        rows.append(dict(metal=m, disp_centre_start_A=s0[m], disp_offcentre_start_A=D[m]['disp_iso']))
    ax.set_yscale('log'); ax.set_ylim(5e-7, 8)
    ax.set_xticks(range(len(ms))); ax.set_xticklabels(ms, rotation=90, fontsize=5.8); ax.set_xlim(-0.6, len(ms) - 0.4)
    ax.set_ylabel('Final metal offset from centre (Å)')
    ax.legend(handles=[Line2D([], [], marker='o', ls='none', mfc='white', mec=INK2, ms=4, label='centre start'),
                       Line2D([], [], marker='o', ls='none', color=HOST['iso'][0], ms=4, label='off-centre start')],
              frameon=False, loc='lower left', bbox_to_anchor=(0, 1.0), ncol=2, handletextpad=0.1,
              columnspacing=0.8, borderaxespad=0.1)
    grid(ax)
    return rows


# ---------------------------------------------------------------- Fig. 2 binding energy across 30 metals
@panel('fig2_binding_energy_series', (W2, 2.8))
def p2(fig, spec):
    ax = fig.add_subplot(spec); rows = []
    for h, (col, mk, lab) in HOST.items():
        xs = [i + OFFS[h] for i, m in enumerate(ORDER) if D[m].get(h) is not None]
        ys = [D[m][h] for m in ORDER if D[m].get(h) is not None]
        ax.scatter(xs, ys, s=22, marker=mk, color=col, edgecolor='white', linewidth=0.6, zorder=3, label=lab)
        rows += [dict(metal=m, host=h, binding_eV=D[m][h]) for m in ORDER if D[m].get(h) is not None]
    ax.axhline(0, color=INK, lw=0.7, zorder=2); ax.set_ylim(-2.0, 6.9); families(ax, 6.35)
    ax.set_ylabel('Binding energy vs bulk metal (eV per metal)')
    ax.text(29.45, -0.12, 'stable', fontsize=6.5, color=INK2, va='top', ha='right')
    ax.text(29.45, 0.12, 'metastable', fontsize=6.5, color=INK2, va='bottom', ha='right')
    ax.legend(loc='upper left', bbox_to_anchor=(0.0, 0.93), frameon=False, handletextpad=0.3)
    grid(ax)
    return rows


# ---------------------------------------------------------------- Fig. 3 stability descriptors
def descriptor(fig, spec, group, title, legend):
    ax = fig.add_subplot(spec); x = [COST[m] for m in group]
    ax.plot(x, [D[m]['iso'] for m in group], color=HOST['iso'][0], lw=1.0, marker='o', ms=4.5, mec='white',
            mew=0.6, label='PBE+D3', zorder=3)
    ax.plot(x, [D[m]['iso_pbe'] for m in group], color=HOST['iso'][0], lw=1.0, ls='--', marker='o', ms=4.5,
            mfc='white', mec=HOST['iso'][0], mew=0.9, label='PBE only', zorder=3)
    for m in group:
        ax.annotate(m, (COST[m], max(D[m]['iso'], D[m]['iso_pbe'])), xytext=(9, -3) if m == 'Ca' else (0, 4),
                    textcoords='offset points', ha='center', fontsize=6.5)
    ax.axhline(0, color=INK, lw=0.6)
    ax.set_xlabel('Ionisation cost $\\Sigma I_k + E_{\\rm coh}$ (eV)')
    ax.set_ylabel('Binding energy, isolated C$_{60}$ (eV)')
    ax.set_title(title, loc='left', fontsize=7, color=INK2)
    if legend:
        ax.legend(frameon=False, loc='lower right', handlelength=2.2)
    return [dict(metal=m, ionisation_cost_eV=COST[m], binding_pbe_d3_eV=D[m]['iso'], binding_pbe_only_eV=D[m]['iso_pbe'])
            for m in group]


@panel('fig3a_alkali_ionisation_cost', (W1 * 0.72, 2.3))
def p3a(fig, spec):
    return descriptor(fig, spec, ALK, 'Alkali (1 e$^-$)', True)


@panel('fig3b_alkaline_earth_ionisation_cost', (W1 * 0.72, 2.3))
def p3b(fig, spec):
    return descriptor(fig, spec, AE, 'Alkaline earth (2 e$^-$)', False)


@panel('fig3c_transition_metal_cohesive_energy', (W1 * 0.72, 2.3))
def p3c(fig, spec):
    ax = fig.add_subplot(spec); rows = []
    for row, fill, ls, lab in ((TM, True, '-', '3d'), (TM4, False, '--', '4d')):
        ms_ = [m for m in row if D[m].get('iso') is not None]
        x = [GROUP[m] for m in ms_]; y = [D[m]['iso'] - ECOH[m] for m in ms_]
        ax.plot(x, y, color=HOST['iso'][0], lw=1.0, ls=ls, marker='o', ms=4.5, mew=0.9,
                mfc=HOST['iso'][0] if fill else 'white', mec='white' if fill else HOST['iso'][0], label=lab, zorder=3)
        rows += [dict(metal=m, group=GROUP[m], binding_eV=D[m]['iso'], Ecoh_exp_eV=ECOH[m],
                      binding_minus_Ecoh_eV=D[m]['iso'] - ECOH[m]) for m in ms_]
    ax.axhline(0, color=INK, lw=0.6)
    ax.set_xticks(range(3, 13)); ax.set_xlim(2.5, 12.5); ax.set_ylim(-4.7, 1.6)
    ax.set_xticklabels([f'{a}\n{b}' for a, b in zip(TM, TM4)], fontsize=6)
    ax.set_xlabel('Group 3 → 12 (3d top, 4d bottom)'); ax.set_ylabel('$E_{\\rm bind} - E_{\\rm coh}$ (eV)')
    ax.set_title('Transition metals', loc='left', fontsize=7, color=INK2)
    ax.legend(frameon=False, loc='lower right', handlelength=2.2)
    return rows


# ---------------------------------------------------------------- Fig. 4 polymerisation effect
@panel('fig4_polymerisation_effect', (W2 * 0.62, 2.4))
def p4(fig, spec):
    ax = fig.add_subplot(spec); rows = []
    ms = [m for m in ORDER if D[m].get('poly_qHP') is not None or D[m].get('poly_qTP2') is not None]
    w = 0.36
    for j, (h, key, scale) in enumerate((('qHP', 'poly_qHP', 0.5), ('qTP2', 'poly_qTP2', 1.0))):
        col, mk, lab = HOST[h]
        sel = [(i, m) for i, m in enumerate(ms) if D[m].get(key) is not None]
        ax.bar([i + (j - 0.5) * (w + 0.04) for i, _ in sel], [D[m][key] * scale for _, m in sel], width=w,
               color=col, edgecolor='white', linewidth=0.5, zorder=3, label=lab)
        rows += [dict(metal=m, host=h, dE_poly_eV_per_cage=D[m][key] * scale) for _, m in sel]
    ax.axhline(0, color=INK, lw=0.7, zorder=4)
    ax.set_xticks(range(len(ms))); ax.set_xticklabels(ms); ax.set_xlim(-0.6, len(ms) - 0.4)
    ax.set_ylabel('$\\Delta E_{\\rm poly}$ (eV per cage)')
    ax.legend(frameon=False, loc='lower right')
    ax.text(0.01, 0.99, 'negative: the metal stabilises the intercage bonds', transform=ax.transAxes,
            fontsize=6, color=INK2, va='top')
    grid(ax)
    return rows


# ---------------------------------------------------------------- Fig. 5 metal position
@panel('fig5_metal_position', (W2, 2.3))
def p5(fig, spec):
    ax = fig.add_subplot(spec); rows = []
    for h in ('iso', 'qHP', 'qTP2'):
        col, mk, lab = HOST[h]; key = f'disp_{h}'
        sel = [(i, m) for i, m in enumerate(ORDER) if D[m].get(key) is not None]
        ax.scatter([i + OFFS[h] for i, _ in sel], [D[m][key] for _, m in sel], s=22, marker=mk, color=col,
                   edgecolor='white', linewidth=0.6, zorder=3, label=lab)
        rows += [dict(metal=m, host=h, displacement_A=D[m][key]) for _, m in sel]
    ax.set_ylim(-0.1, 2.25); families(ax, 2.08)
    ax.set_ylabel('Metal displacement from cage centre (Å)')
    ax.legend(loc='upper left', bbox_to_anchor=(0.0, 0.93), frameon=False, handletextpad=0.3)
    grid(ax)
    return rows


# ---------------------------------------------------------------- Fig. 6 band structures (PBE)
def read_bands(d):
    L = text(f'{d}/EIGENVAL.gz').split('\n'); nel, nk, nb = (int(float(x)) for x in L[5].split()[:3])
    k, e, i = [], [], 6
    for _ in range(nk):
        while not L[i].strip():
            i += 1
        k.append([float(x) for x in L[i].split()[:3]]); i += 1
        e.append([float(L[i + j].split()[1]) for j in range(nb)]); i += nb
    k, e = np.array(k), np.array(e)
    A = np.array([[float(x) for x in l.split()] for l in open(f'{d}/POSCAR').read().split('\n')[2:5]])
    A *= float(open(f'{d}/POSCAR').read().split('\n')[1])
    B = 2 * np.pi * np.linalg.inv(A).T
    kc = k @ B; dist = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(kc, axis=0), axis=1))])
    return dist, e, nel // 2, k


BANDS = [('fig6a_bands_qHP_pristine', f'{R4}/calculations/transport_stage1/qHP_pristine/2_bands', 'qHP (no metal)'),
         ('fig6b_bands_qTP2_pristine', f'{R4}/calculations/transport_stage1/qTP2_pristine/2_bands', 'qTP (no metal)'),
         ('fig6d_bands_Ca_qHP', f'{R4}/calculations/transport_stage1/Ca_qHP/2_bands', 'Ca@qHP (100 %)'),
         ('fig6e_bands_Ba_qHP', f'{R4}/calculations/transport_stage1/Ba_qHP/2_bands', 'Ba@qHP (100 %)'),
         ('fig6f_bands_Ba_qHP_50pct', f'{R6}/calculations/bands/Ba_qHP_50pct', 'Ba@qHP (50 %)'),
         ('fig6c_bands_Na_qHP', f'{R4}/calculations/transport_stage1/Na_qHP/2_bands', 'Na@qHP (100 %)'),
         ('fig6g_bands_Ca_qHP_50pct', f'{R7}/calculations/stage4/Ca_qHP_50pct_bands', 'Ca@qHP (50 %)'),
         ('fig6h_bands_Ca_qTP2', f'{R7}/calculations/electronic/A_qTP2_Ca_full_filling/2_bands', 'Ca@qTP (100 %)'),
         ('fig6i_bands_Sr_qTP2', f'{R7}/calculations/electronic/A_qTP2_Sr_full_filling/2_bands', 'Sr@qTP (100 %)'),
         ('figS2_bands_Ba_qTP2', f'{R7}/calculations/electronic/A_qTP2_Ba_full_filling/2_bands', 'Ba@qTP (100 %)')]


SEMIMETAL = {'figS2_bands_Ba_qTP2'}       # bands overlap in PBE only; 0.14 eV gap with HSE06


def band_panel(name, d, title):
    @panel(name, (W1 * 0.62, 2.3))
    def p(fig, spec):
        ax = fig.add_subplot(spec)
        x, e, nocc, k = read_bands(d)
        vbm, cbm = e[:, nocc - 1].max(), e[:, nocc].min()
        if cbm > vbm:
            ref, reflab = vbm, '$E - E_{\\rm VBM}$ (eV)'
        else:
            ref = float(re.findall(r'E-fermi :\s*(-?\d+\.\d+)', text(f'{d}/OUTCAR.gz'))[-1])
            reflab = '$E - E_{\\rm F}$ (eV)'
        y = e - ref
        for b in range(e.shape[1]):
            if y[:, b].max() < -1.6 or y[:, b].min() > 1.6:
                continue
            col = HOST['qHP'][0] if b >= nocc else INK
            ax.plot(x, y[:, b], color=col, lw=0.7)
        ax.axhline(0, color=INK2, lw=0.5, ls=':')
        ticks = [0]; labs = ['Γ']; names = {(0.5, 0.0): 'X', (0.5, 0.5): 'U', (0.0, 0.5): 'Y', (0.0, 0.0): 'Γ'}
        for i in range(1, len(k)):
            if np.allclose(k[i], k[i - 1]) or i == len(k) - 1:
                ticks.append(x[i]); labs.append(names.get((round(k[i][0], 3), round(k[i][1], 3)), '?'))
        for t in ticks[1:-1]:
            ax.axvline(t, color=GRID, lw=0.5)
        ax.set_xticks(ticks); ax.set_xticklabels(labs); ax.set_xlim(0, x[-1]); ax.set_ylim(-1.5, 1.5)
        ax.set_ylabel(reflab)
        gap = cbm - vbm
        ax.set_title(f'{title}\nPBE gap {gap:.3f} eV' if gap > 0 else f'{title}\n{"semimetal (PBE)" if name in SEMIMETAL else "metal"}', loc='left', fontsize=6.5,
                     color=INK2)
        tick = {}
        for t, l in zip(ticks, labs):
            tick[int(np.argmin(np.abs(x - t)))] = l
        refname = 'VBM' if cbm > vbm else 'E_F'
        return [dict(k_index=i, k_dist_invA=float(x[i]), k_label=tick.get(i, ''), band=b + 1,
                     occupied=b < nocc, E_minus_ref_eV=round(float(y[i, b]), 5), energy_reference=refname,
                     pbe_gap_eV=round(float(max(gap, 0.0)), 4))
                for b in range(max(0, nocc - 8), min(e.shape[1], nocc + 8)) for i in range(len(x))]
    return p


for _n, _d, _t in BANDS:
    band_panel(_n, _d, _t)


# ---------------------------------------------------------------- Fig. 7 gap vs filling and DOS near E_F
@panel('fig7a_gap_vs_filling', (W1, 2.5))
def p7a(fig, spec):
    ax = fig.add_subplot(spec); rows = []; G = {}
    for r in csv.DictReader(open(f'{R6}/data/gap_comparison.csv')):
        if not r['status'].startswith('valid') or r['method'] == 'PBE path':
            continue
        meth = 'HSE' if 'HSE' in r['method'] else 'PBE'
        metal = 'pristine' if r['system'].startswith('qHP_pristine') else r['system'].split('_')[0]
        G[(metal, int(r['filling_pct']), meth)] = float(r['gap'])
    xoff = {'Ca': -2.5, 'Ba': 0.0, 'Sr': 2.5}
    for meth, ls, fill in (('HSE', '-', True), ('PBE', '--', False)):
        g0 = G[('pristine', 0, meth)]
        ax.plot([0], [g0], ls='none', marker='D', ms=4.5, mew=0.9, color=PRIST, mfc=PRIST if fill else 'white',
                mec=PRIST, zorder=4)
        rows.append(dict(system='qHP', method=meth, filling_pct=0, gap_eV=g0))
        for m in ('Ca', 'Ba', 'Sr'):
            col, mk = METAL[m]
            pts = [(f, G[(m, f, meth)]) for f in (50, 100) if (m, f, meth) in G]
            if m != 'Sr':
                ax.plot([0] + [f + xoff[m] for f, _ in pts], [g0] + [g for _, g in pts], ls=ls, color=col, lw=1.0,
                        zorder=2)
            ax.plot([f + xoff[m] for f, _ in pts], [g for _, g in pts], ls='none', marker=mk, ms=4.5, mew=0.9,
                    color=col, mfc=col if fill else 'white', mec=col, zorder=3)
            rows += [dict(system=f'{m}@qHP', method=meth, filling_pct=f, gap_eV=g) for f, g in pts]
    ax.set_xticks([0, 50, 100])
    ax.set_xticklabels(['0 %\n(0 e$^-$/cage)', '50 %\n(1 e$^-$/cage)', '100 %\n(2 e$^-$/cage)'])
    ax.set_xlim(-8, 108); ax.set_ylim(-0.04, 1.6)
    ax.set_xlabel('Cage filling (alkaline-earth metal)'); ax.set_ylabel('Band gap (eV)')
    h = [Line2D([], [], color=PRIST, marker='D', ls='none', ms=4.5, label='qHP (no metal)')]
    h += [Line2D([], [], color=METAL[m][0], marker=METAL[m][1], ls='none', ms=4.5, label=f'{m}@qHP')
          for m in ('Ca', 'Ba', 'Sr')]
    h += [Line2D([], [], color=INK2, ls='-', marker='o', mfc=INK2, ms=4, label='HSE06'),
          Line2D([], [], color=INK2, ls='--', marker='o', mfc='white', ms=4, label='PBE')]
    ax.legend(handles=h, frameon=False, loc='upper right'); grid(ax)
    return rows


@panel('fig7b_dos_near_ef', (W1 * 0.8, 2.5))
def p7b(fig, spec):
    T = {r['system']: r for r in csv.DictReader(open(f'{R4}/data/transport_stage1.csv'))}
    DOS = {}
    for r in csv.DictReader(open(f'{R4}/data/transport_dos_near_ef.csv')):
        DOS.setdefault(r['system'], []).append((float(r['energy_rel_ef']), float(r['dos'])))
    sub = spec.subgridspec(4, 1, hspace=0.12); rows = []
    items = [('qHP_pristine', 'qHP (no metal)'), ('Ca_qHP', 'Ca@qHP'), ('Ba_qHP', 'Ba@qHP'), ('Na_qHP', 'Na@qHP')]
    for k, (key, lab) in enumerate(items):
        a = fig.add_subplot(sub[k]); e, d = zip(*sorted(DOS[key]))
        a.fill_between(e, d, color=HOST['qHP'][0], alpha=0.25, lw=0); a.plot(e, d, color=HOST['qHP'][0], lw=0.8)
        a.axvline(0, color=INK, lw=0.6, ls=':'); a.set_xlim(-1.0, 1.0); a.set_ylim(0, 60); a.set_yticks([0, 50])
        gap = float(T[key]['pbe_gap'])
        note = f'PBE gap {gap:.2f} eV' if gap > 0.02 else ('metal' if gap < 0 else 'semimetal (PBE)')
        a.text(1.03, 0.66, lab, transform=a.transAxes, fontsize=6.3, ha='left', va='center')
        a.text(1.03, 0.30, note, transform=a.transAxes, fontsize=6.0, ha='left', va='center', color=INK2)
        if k < 3:
            a.set_xticklabels([])
        if k == 1:
            a.set_ylabel('DOS (states eV$^{-1}$ cell$^{-1}$)', y=-0.1)
        rows += [dict(system=key, E_minus_EF_eV=x, dos=y) for x, y in zip(e, d)]
    a.set_xlabel('$E - E_{\\rm F}$ (eV)')
    return rows


@panel('fig7c_gap_by_network', (W1 * 0.8, 2.5))
def p7c(fig, spec):
    ax = fig.add_subplot(spec); G = {}
    for r in csv.DictReader(open(f'{R6}/data/gap_comparison.csv')):       # qHP: same values as fig7a
        if r['status'].startswith('valid') and r['method'] in ('PBE dense', 'HSE06') and r['filling_pct'] in ('0', '100'):
            m = 'none' if r['filling_pct'] == '0' else r['system'].split('_')[0]
            G[('qHP', m, r['method'][:3])] = float(r['gap'])
    for r in csv.DictReader(open(f'{TS}/data/scissors.csv')):
        if r['system'].endswith('qTP2') or r['system'] == 'qTP2_pristine':
            m = 'none' if r['system'] == 'qTP2_pristine' else r['system'].split('_')[0]
            G[('qTP2', m, 'HSE')], G[('qTP2', m, 'PBE')] = float(r['gap_HSE_mesh_eV']), float(r['gap_PBE_dense_eV'])
    ms = ['none', 'Ca', 'Sr', 'Ba']; rows = []
    ax.axhline(0, color=INK2, lw=0.5)
    ax.axhline(0.2, color=INK2, lw=0.7, ls=':')
    ax.text(-0.42, 0.215, '0.2 eV', fontsize=6, color=INK2, va='bottom')
    for h, dx in (('qHP', -0.13), ('qTP2', 0.13)):
        col, mk, lab = HOST[h]
        for i, m in enumerate(ms):
            a, b = G[(h, m, 'PBE')], G[(h, m, 'HSE')]
            ax.plot([i + dx] * 2, [a, b], color=col, lw=0.8, alpha=0.5, zorder=2)
            ax.plot(i + dx, b, marker=mk, ms=4.8, color=col, mec=col, zorder=3)
            ax.plot(i + dx, a, marker=mk, ms=4.8, mfc='white', mec=col, mew=0.9, zorder=3)
            rows += [dict(host=h, metal=m, filling_pct=0 if m == 'none' else 100, method=q, gap_eV=round(G[(h, m, q[:3])], 4))
                     for q in ('HSE06', 'PBE')]
    ax.set_xticks(range(4)); ax.set_xticklabels(['no\nmetal', 'Ca\n100 %', 'Sr\n100 %', 'Ba\n100 %'])
    ax.set_xlim(-0.5, 3.5); ax.set_ylim(-0.2, 1.65); ax.set_ylabel('Band gap (eV)')
    ax.legend(handles=[Line2D([], [], color=HOST[h][0], marker=HOST[h][1], ls='none', ms=4.5, label=HOST[h][2]) for h in ('qHP', 'qTP2')]
              + [Line2D([], [], color=INK2, marker='o', ls='none', ms=4, label='HSE06'),
                 Line2D([], [], color=INK2, marker='o', mfc='white', ls='none', ms=4, label='PBE')],
              frameon=False, loc='upper right', handletextpad=0.2)
    grid(ax)
    return rows


# ---------------------------------------------------------------- Fig. 8 Seebeck and power factor
TAU, T0 = 1e-14, 300.0
SER = [('qHP_pristine', 'qHP (no metal)', PRIST, '-'), ('Ca_qHP', 'Ca@qHP 100 %', METAL['Ca'][0], '-'),
       ('Ba_qHP', 'Ba@qHP 100 %', METAL['Ba'][0], '-'), ('Ca_qHP_50pct', 'Ca@qHP 50 %', METAL['Ca'][0], '--'),
       ('Ba_qHP_50pct', 'Ba@qHP 50 %', METAL['Ba'][0], '--')]
SERT = [('qTP2_pristine', 'qTP (no metal)', PRIST, '-'), ('Ca_qTP2', 'Ca@qTP 100 %', METAL['Ca'][0], '-'),
        ('Sr_qTP2', 'Sr@qTP 100 %', METAL['Sr'][0], '-')]


def btp_rows(key, T=T0):
    """BoltzTraP2 rows at one temperature (HSE scissor from equal k points; run_screening.py, 'rigid')"""
    return [r for r in csv.DictReader(text(f'{TS}/btp2/btp2_{key}_rigid.csv.gz').splitlines()) if float(r['T']) == T]


def btp_series(key, side, comp, qty):
    R = btp_rows(key)
    n = np.array([float(r['n2D_cm2']) for r in R]); m = (n > 0) if side == 'n' else (n < 0)
    col = f'S_{comp}_uVK' if qty == 'S' else f'PF_teff_{comp}_per_tau'
    v = np.array([float(r[col]) for r in R])[m]; nn = np.abs(n[m]); o = np.argsort(nn); nn, v = nn[o], v[o]
    if qty == 'PF':
        v = v * TAU * 1e4      # W m^-1 K^-2 s^-1 * s -> uW cm^-1 K^-2
    w = (nn >= 1e11) & (nn <= 1e14)
    return nn[w], v[w]


def transport_panel(name, side, comp, qty, ylab, xlab, legend=False, note=False, series=SER):
    @panel(name, (W1 * 0.75, 2.4))
    def p(fig, spec):
        ax = fig.add_subplot(spec); rows = []
        for key, lab, col, ls in series:
            x, y = btp_series(key, side, comp, qty)
            y = np.abs(y) if qty == 'S' else y
            ax.plot(x, y, color=col, ls=ls, lw=1.1, label=lab)
            unit = 'uV/K (absolute value)' if qty == 'S' else 'uW cm^-1 K^-2 (tau = 1e-14 s, t_eff = 7 A)'
            rows += [dict(system=key, carrier=side, component=comp, T_K=T0, n2D_cm2=a, quantity=qty, value=b, unit=unit)
                     for a, b in zip(x, y)]
        ax.set_xscale('log'); ax.set_xlim(1e11, 1e14); ax.set_ylabel(ylab); ax.set_xlabel(xlab)
        if qty == 'S':
            ax.set_ylim(0, 700)
        else:
            ax.set_ylim(0, 30)      # same scale in all power-factor panels
        if legend:
            ax.legend(frameon=False, loc='upper right', fontsize=6)
        if note:
            ax.text(0.03, 0.97, f'{int(T0)} K, τ = 10$^{{-14}}$ s,\nt$_{{eff}}$ = 7 Å', transform=ax.transAxes,
                    fontsize=6, color=INK2, va='top')
        grid(ax)
        return rows
    return p


transport_panel('fig8a_seebeck_n_xx', 'n', 'xx', 'S', '|S$_{xx}$| (μV K$^{-1}$), n type', 'Electron density (cm$^{-2}$)',
                legend=True)
transport_panel('fig8b_power_factor_n_xx', 'n', 'xx', 'PF', 'PF$_{xx}$ (μW cm$^{-1}$ K$^{-2}$), n type',
                'Electron density (cm$^{-2}$)', note=True)
transport_panel('fig8c_power_factor_p_yy', 'p', 'yy', 'PF', 'PF$_{yy}$ (μW cm$^{-1}$ K$^{-2}$), p type',
                'Hole density (cm$^{-2}$)')
transport_panel('fig8d_seebeck_p_yy_qTP2', 'p', 'yy', 'S', '|S$_{yy}$| (μV K$^{-1}$), p type', 'Hole density (cm$^{-2}$)',
                legend=True, series=SERT)
transport_panel('fig8e_power_factor_p_yy_qTP2', 'p', 'yy', 'PF', 'PF$_{yy}$ (μW cm$^{-1}$ K$^{-2}$), p type',
                'Hole density (cm$^{-2}$)', series=SERT)
transport_panel('fig8f_power_factor_n_yy_qTP2', 'n', 'yy', 'PF', 'PF$_{yy}$ (μW cm$^{-1}$ K$^{-2}$), n type',
                'Electron density (cm$^{-2}$)', series=SERT)


# ---------------------------------------------------------------- Fig. 9 metal vibrational modes (rattling)
@panel('fig9_metal_modes', (W1, 2.4))
def p9(fig, spec):
    ax = fig.add_subplot(spec); rows = []; H = {}
    for r in csv.DictReader(open(f'{R4}/data/transport_hessian.csv')):
        H.setdefault(r['system'], []).append(float(r['freq_thz']))
    so = ['Ca', 'Sr', 'Ba', 'Na', 'Cs']
    for i, m in enumerate(so):
        fr = H[f'{m}_qHP']
        ax.scatter([i] * len(fr), fr, s=160, color=HOST['qHP'][0], marker='_', linewidth=1.4, zorder=3)
        ax.text(i, 9.0, f'{D[m]["disp_qHP"]:.2f} Å', ha='center', fontsize=6, color=INK2)
        rows += [dict(system=f'{m}@qHP', freq_THz=x, metal_offset_A=D[m]['disp_qHP']) for x in fr]
    ax.text(-0.45, 9.7, 'metal offset from cage centre:', fontsize=6, color=INK2)
    ax.set_xticks(range(len(so))); ax.set_xticklabels([f'{m}@qHP' for m in so])
    ax.set_xlim(-0.5, len(so) - 0.5); ax.set_ylim(0, 10.3)
    ax.set_ylabel('Metal vibrational frequency (THz)'); grid(ax)
    return rows


# ---------------------------------------------------------------- Fig. 10 filling as doping
# (system, metal, filling of the calculated cell in %, electrons per cell at 100 % filling)
PARENT = {'qHP': [('qHP_pristine', None, 0, 4), ('Ca_qHP_50pct', 'Ca', 50, 4), ('Ba_qHP_50pct', 'Ba', 50, 4),
                  ('Ca_qHP', 'Ca', 100, 4), ('Ba_qHP', 'Ba', 100, 4)],
          'qTP2': [('qTP2_pristine', None, 0, 2), ('Ca_qTP2', 'Ca', 100, 2), ('Sr_qTP2', 'Sr', 100, 2)]}
REACH = 15          # rigid band is followed this far (% filling) from each calculated cell


def filling_panel(name, host, labels):
    """300 K power factor against filling; the direction (xx or yy) is the better one of each branch"""
    @panel(name, (W1 * 0.78, 2.4))
    def p(fig, spec):
        ax = fig.add_subplot(spec); rows = []
        for key, m, x0, ne in PARENT[host]:
            col = METAL[m][0] if m else PRIST
            for car, sg in (('n', 1), ('p', -1)):       # more metal = electrons, less metal = holes
                cand = {}
                for r in btp_rows(key):
                    x = x0 + 100 * float(r['dn_e_per_cell']) / ne
                    if 0 < sg * (x - x0) <= REACH and 0 <= x <= 100:
                        for c in ('xx', 'yy'):
                            if sg * float(r[f'S_{c}_uVK']) < 0:         # S has the sign of the majority carrier
                                cand.setdefault(c, []).append((x, float(r[f'PF_teff_{c}_per_tau']) * TAU * 1e4))
                if not cand:
                    continue
                c = max(cand, key=lambda k: max(b for _, b in cand[k])); pts = sorted(cand[c])     # one direction per branch
                ax.plot(*zip(*pts), color=col, lw=1.2, zorder=3)
                rows += [dict(host=host, metal=m or 'none', calculated_filling_pct=x0, carrier=car, direction=c, filling_pct=round(a, 3),
                              PF_uW_cmK2=round(b, 4)) for a, b in pts]
        for x0 in sorted({q[2] for q in PARENT[host]}):
            ax.plot(x0, 0, marker='^', ms=4, color=INK2, clip_on=False, zorder=4)
        for x, y, s, ha in labels:
            ax.text(x, y, s, fontsize=6, ha=ha, va='bottom', color=INK)
        ax.set_xlim(-2, 102); ax.set_ylim(0, 30); ax.set_xticks([0, 25, 50, 75, 100])
        ax.set_xlabel(f'Cage filling, {HOST[host][2]} (%)'); ax.set_ylabel('PF, best direction (μW cm$^{-1}$ K$^{-2}$)')
        grid(ax)
        return rows
    return p


filling_panel('fig10a_power_factor_vs_filling_qHP', 'qHP', [(2, 13.2, 'no metal\n(n)', 'left'), (55, 15.8, 'Ca, Ba\n(n)', 'center'),
              (94, 12.6, 'Ca (p)', 'center'), (83, 3.6, 'Ba (p)', 'right')])
filling_panel('fig10b_power_factor_vs_filling_qTP2', 'qTP2', [(6, 21.4, 'no metal\n(n)', 'left'), (93, 27.4, 'Sr (p)', 'center'),
              (83, 20.2, 'Ca (p)', 'right'), (50, 1.0, 'not calculated', 'center')])


@panel('fig10c_best_power_factor_vs_T', (W1 * 0.78, 2.4))
def p10c(fig, spec):
    ax = fig.add_subplot(spec); rows = []
    S = {}
    for r in csv.DictReader(open(f'{TS}/data/power_factor_summary.csv')):
        S[(r['system'], r['hse_treatment'], r['carrier'], r['direction'], int(float(r['T_K'])))] = r
    for key, car, dr, lab, col, mk in (('Sr_qTP2', 'p', 'yy', 'Sr@qTP, p', METAL['Sr'][0], '^'), ('Ca_qTP2', 'p', 'yy', 'Ca@qTP, p', METAL['Ca'][0], 'o'),
                                       ('qTP2_pristine', 'n', 'yy', 'qTP + few % metal, n', PRIST, 'D'),
                                       ('Ba_qHP_50pct', 'n', 'xx', 'Ba@qHP $\\approx$ 54 %, n', METAL['Ba'][0], 's')):
        Ts = [300, 500, 700]
        a, b = ([float(S[(key, h, car, dr, T)]['PF_uW_cmK2_tau1e_14']) for T in Ts] for h in ('rigid', 'hsek'))
        ax.fill_between(Ts, a, b, color=col, alpha=0.18, lw=0, zorder=2)
        ax.plot(Ts, a, color=col, marker=mk, ms=4, mec='white', mew=0.5, lw=1.1, label=lab, zorder=3)
        rows += [dict(system=key, carrier=car, direction=dr, T_K=T, PF_rigid_scissor=x, PF_k_dependent_HSE=y,
                      filling_needed_pct=S[(key, 'rigid', car, dr, T)]['filling_needed_pct']) for T, x, y in zip(Ts, a, b)]
    ax.set_xticks([300, 500, 700]); ax.set_xlim(270, 730); ax.set_ylim(0, 62)
    ax.set_xlabel('Temperature (K)'); ax.set_ylabel('Best reachable PF (μW cm$^{-1}$ K$^{-2}$)')
    ax.legend(frameon=False, loc='upper left', fontsize=5.8, bbox_to_anchor=(0, 1.03), labelspacing=0.3); grid(ax)
    return rows


# ---------------------------------------------------------------- Fig. S1 strain fits (vacuum reference: mean of the two sides)
def adp_points(M):
    """band edges at the k points of the unstrained edges, relative to the mean of the two vacuum levels (as in run_dpt.py)"""
    pts, edge = [], None
    late = {'y_p1.0pct': f'{R7}/calculations/stage4/Ca_qHP_adp_strain_y_p1.0pct_static'} if M == 'Ca' else {}   # round 7
    for d in sorted(glob.glob(f'{R6}/calculations/adp_strain/{M}_qHP/*/2_static')):
        tag = d.split('/')[-2]; d = late.get(tag, d)
        if not os.path.exists(f'{d}/OUTCAR.gz'):
            continue
        eps = 0.0 if tag == 'eps_0' else float(tag[2:].replace('pct', '').replace('p', '+').replace('m', '-'))
        L = text(f'{d}/EIGENVAL.gz').split('\n'); nel, nk, nb = (int(float(x)) for x in L[5].split()[:3])
        e, i = [], 6
        for _ in range(nk):
            while not L[i].strip():
                i += 1
            i += 1; e.append([float(L[i + j].split()[1]) for j in range(nb)]); i += nb
        e = np.array(e); nocc = nel // 2; t = text(f'{d}/OUTCAR.gz')
        vac = np.mean([float(x) for x in re.findall(r'vacuum level on the upper side and lower side of the slab\s+(\S+)\s+(\S+)', t)[-1]])
        if edge is None:
            assert tag == 'eps_0'                      # sorted first
            edge = e[:, nocc - 1].argmax(), e[:, nocc].argmin()
        Etot = float(re.findall(r'energy\(sigma->0\) =\s*(-?\d+\.\d+)', t)[-1])
        pts.append((tag, eps, Etot, e[edge[0], nocc - 1] - vac, e[edge[1], nocc] - vac))
    return pts


ADP = {}


def adp_panel(name, M, dr, what):
    @panel(name, (W1 * 0.6, 1.9))
    def p(fig, spec):
        if M not in ADP:
            ADP[M] = adp_points(M)
        P_ = ADP[M]; e0 = [q for q in P_ if q[0] == 'eps_0'][0]
        ax = fig.add_subplot(spec); rows = []
        pts = sorted([q for q in P_ if q[0] == 'eps_0' or q[0].startswith(dr + '_')], key=lambda q: q[1])
        x = np.array([q[1] for q in pts])
        if what == 'E':
            y = (np.array([q[2] for q in pts]) - e0[2]) * 1000
            c = np.polyfit(x, y, 2); xx = np.linspace(-1.1, 1.1, 50)
            ax.plot(xx, np.polyval(c, xx), color=INK2, lw=0.8)
            ax.plot(x, y, 'o', color=METAL[M][0], ms=4, mec='white', mew=0.5)
            ax.set_ylabel('ΔE (meV/cell)')
            rows = [dict(strain_pct=a, dE_meV=b) for a, b in zip(x, y)]
        else:
            ys = []
            for k, lab, mk in ((3, 'VB', 'v'), (4, 'CB', '^')):
                y = (np.array([q[k] for q in pts]) - e0[k]) * 1000
                c = np.polyfit(x / 100, y / 1000, 1); r = y / 1000 - np.polyval(c, x / 100)
                R2 = 1 - (r ** 2).sum() / ((y / 1000 - (y / 1000).mean()) ** 2).sum()
                ax.plot(x, np.polyval(c, x / 100) * 1000, color=METAL[M][0], lw=0.8, ls='-' if k == 4 else ':')
                ax.plot(x, y, mk, color=METAL[M][0], ms=4, mfc='white' if k == 3 else METAL[M][0], mew=0.8,
                        label=f'{lab}: E$_1$ = {c[0]:+.2f} eV, R$^2$ = {R2:.2f}')
                ys.append(y)
            ax.set_ylabel('Δ(E$_{\\rm edge}$ − E$_{\\rm vac}$) (meV)')
            ax.legend(frameon=False, fontsize=5.3, loc='upper center', bbox_to_anchor=(0.5, 1.34), handletextpad=0.2)
            rows = [dict(strain_pct=a, dVB_meV=b, dCB_meV=cc) for a, b, cc in zip(x, ys[0], ys[1])]
        ax.set_xlabel(f'Strain ε$_{dr}$ (%)'); ax.set_xticks([-1, 0, 1]); ax.axhline(0, color=GRID, lw=0.5, zorder=0)
        return [dict(metal=M, direction=dr, **r) for r in rows]
    return p


for _M, _l in (('Ca', 'abcd'), ('Ba', 'efgh')):
    for _j, (_dr, _w) in enumerate((('x', 'E'), ('x', 'edge'), ('y', 'E'), ('y', 'edge'))):
        adp_panel(f'figS1{_l[_j]}_adp_{_M}_{"energy" if _w == "E" else "band_edges"}_{_dr}', _M, _dr, _w)


# ================================================================ render
def save(fig, path):
    fig.savefig(f'{path}.pdf', bbox_inches='tight'); fig.savefig(f'{path}.png', bbox_inches='tight'); plt.close(fig)


def letters(fig, groups):
    """Panel letters at the left edge of each panel's tight bounding box (including its y label)."""
    fig.canvas.draw(); r = fig.canvas.get_renderer(); inv = fig.transFigure.inverted()
    for lab, axs in groups:
        x0 = min(inv.transform(a.get_tightbbox(r).corners())[:, 0].min() for a in axs)
        top = max(a.get_position().y1 for a in axs)
        fig.text(x0, top + 0.02, lab, fontsize=9, fontweight='bold', va='bottom', ha='left')


DATA = {}
for name, (fn, size) in PANELS.items():
    fig = plt.figure(figsize=size); gs = fig.add_gridspec(1, 1)
    rows = fn(fig, gs[0]); DATA[name] = rows
    save(fig, f'{HERE}/panels/{name}')
    keys = list(dict.fromkeys(k for r in rows for k in r))
    with open(f'{HERE}/data/{name}.csv', 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=keys); w.writeheader(); w.writerows(rows)

# combined figures: (file, size, grid shape, [(panel, row, col-slice)], gridspec kwargs)
pn = sorted(PANELS)
FIGS = [('fig1_centre_start_symmetry_trap', (W2, 2.3), (1, 2), ['fig1a', 'fig1b'], dict(width_ratios=[1.35, 1], wspace=0.3)),
        ('fig2_binding_energy_series', (W2, 2.8), (1, 1), ['fig2_'], {}),
        ('fig3_stability_descriptors', (W2, 2.3), (1, 3), ['fig3a', 'fig3b', 'fig3c'], dict(wspace=0.42)),
        ('fig4_polymerisation_effect', (W2 * 0.62, 2.4), (1, 1), ['fig4_'], {}),
        ('fig5_metal_position', (W2, 2.3), (1, 1), ['fig5_'], {}),
        ('fig6_band_structures', (W2, 7.2), (3, 3), ['fig6' + c for c in 'abcdefghi'], dict(wspace=0.45, hspace=0.55)),
        ('fig7_gap_and_dos', (W2, 2.5), (1, 4), ['fig7a', 'fig7b', None, 'fig7c'],
         dict(wspace=0.42, width_ratios=[1.25, 0.62, 0.3, 1.05], left=0.08, right=0.98)),
        ('fig8_transport_vs_density', (W2, 5.0), (2, 3), ['fig8' + c for c in 'abcdef'], dict(wspace=0.42, hspace=0.42)),
        ('fig9_metal_modes', (W1, 2.4), (1, 1), ['fig9_'], {}),
        ('fig10_filling_as_doping', (W2, 2.4), (1, 3), ['fig10a', 'fig10b', 'fig10c'], dict(wspace=0.42)),
        ('figS1_adp_strain_fits', (W2, 4.2), (2, 4), ['figS1' + c for c in 'abcdefgh'], dict(wspace=0.6, hspace=0.95)),
        ('figS2_bands_Ba_qTP2', (W1 * 0.62, 2.3), (1, 1), ['figS2_'], {})]
for fname, size, (nr, nc), parts, kw in FIGS:
    fig = plt.figure(figsize=size); gs = fig.add_gridspec(nr, nc, **kw)
    groups = []
    for i, pre in enumerate(parts):
        if pre is None:             # empty column: room for labels to the right of the previous panel
            continue
        name = [p for p in pn if p.startswith(pre)][0]
        before = list(fig.axes)
        PANELS[name][0](fig, gs[i // nc, i % nc])
        groups.append(('abcdefghi'[len(groups)], [a for a in fig.axes if a not in before]))
    if len(parts) > 1:
        letters(fig, groups)
    save(fig, f'{HERE}/combined/{fname}')
print(f'{len(PANELS)} panels and {len(FIGS)} combined figures written to {HERE}')
