#!/usr/bin/env python3
"""Figures of the paper (J. Phys. Chem. Lett.).  Every number is read from a table in calculations/ or figures/data/.

    python3 figures/make_paper_figures.py [1 2 3 4 5 toc]          default: all; Figs S1-S8 are in make_si_figures.py

figures/paper/fig<N>_<name>.pdf/.png   final size, 7.0 in = 504 pt wide
figures/paper/panels, figures/paper/data   every panel on its own and its numbers
The structure pictures are drawn by VESTA (vesta_structures.py).  A value that is not calculated yet is a hatched area; it
fills itself when the table has the number.
"""
import csv, gzip, re, sys
import numpy as np
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib import patheffects as pe
from matplotlib.lines import Line2D
from paper_style import *
sys.path.insert(0, f'{C}/empty_band_prediction_2026-12-26/scripts'); import empty_bands as E

EB = f'{C}/empty_band_prediction_2026-12-26/data'; FS = rows_of(f'{C}/filling_series_2026-12-25/data/filling_series.csv')
ONLY = set(sys.argv[1:]) or {'1', '2', '3', '4', '5', 'toc'}
num = lambda s: float(s) if s not in ('', 'pending', None) else None
S2 = {'qHP': 'qHP', 'qTP2': 'qTP2'}
ALK, AE = ['Li', 'Na', 'K', 'Rb', 'Cs'], ['Be', 'Mg', 'Ca', 'Sr', 'Ba']; TM = ['Sc', 'Ti', 'V', 'Cr', 'Mn', 'Fe', 'Co', 'Ni', 'Cu', 'Zn']; TM4 = ['Y', 'Zr', 'Nb', 'Mo', 'Tc', 'Ru', 'Rh', 'Pd', 'Ag', 'Cd']
ECOH = {'Li': 1.63, 'Na': 1.113, 'K': 0.934, 'Rb': 0.852, 'Cs': 0.804, 'Be': 3.32, 'Mg': 1.51, 'Ca': 1.84, 'Sr': 1.72, 'Ba': 1.90, 'Sc': 3.90, 'Ti': 4.85, 'V': 5.31, 'Cr': 4.10, 'Mn': 2.92, 'Fe': 4.28, 'Co': 4.39, 'Ni': 4.44, 'Cu': 3.49, 'Zn': 1.35,
        'Y': 4.37, 'Zr': 6.25, 'Nb': 7.57, 'Mo': 6.82, 'Tc': 6.85, 'Ru': 6.74, 'Rh': 5.75, 'Pd': 3.89, 'Ag': 2.95, 'Cd': 1.16}          # cohesive energy of the bulk metal, experiment (Kittel), eV
BIND = {}
for r in rows_of(f'{HERE}/data/fig2_binding_energy_series.csv'): BIND.setdefault(r['metal'], {})[r['host']] = float(r['binding_eV'])


# ---------------------------------------------------------------- Fig. 1  which metals stay in the cage
def fig1():
    SIDE = dict(e=(4, 0), w=(-4, 0), n=(0, 3.5), s=(0, -3.5), ne=(3, 2.4), nw=(-3, 2.4), se=(3, -2.4), sw=(-3, -2.4)); LABEL = dict(e='Ca Ba Zn Y Sc Ti V Zr Rh Mo Tc Ag Ni', w='Rb Mn Fe Ru Sr Cd', s='Cs Nb Cu Pd Cr', se='K', ne='Na', n='Li Be', nw='Co Mg'); assert len(' '.join(LABEL.values()).split()) == 30
    S = Sheet('fig1_which_metals_stay', 4.86); dy = 0.14; best = {m: min((e, h) for h, e in v.items()) for m, v in BIND.items()}
    stay = {h: '%d of %d metals stay' % (sum(1 for v in BIND.values() if v.get(h, 1) < 0), sum(1 for v in BIND.values() if h in v)) for h in ('qHP', 'qTP2')}
    for k, x, h, facts, img, w, links in (('a', 0.02, 'qHP', '2 cages per cell, 6 neighbors', 'qHP_Ba100', 3.05, 'two [2+2] links and four single bonds per cage'), ('b', 3.58, 'qTP2', '1 cage per cell, 4 neighbors', 'qTP2_Sr100', 2.70, 'four [2+2] links per cage')):
        with S.panel(f'{k}_{h}'):
            S.bar(x, 0.02, 3.40, h, facts, stay[h]); a = S.ax(x + 0.33, 0.29, w, 1.95); picture(a, f'{OUT}/vesta/{img}.png'); S.tag(x, 0.40, k); m = img.split('_')[1][:2]
            t = S.text(x + 1.95, 2.34, f'{m}@{h}; between cages: {links}', ha='center', fontsize=6.3)
            b = S.ax(x + 0.02, 1.62, 0.55, 0.62); b.axis('off'); b.set_xlim(0, 0.55); b.set_ylim(0, 0.62)
            for dx, dy, t, ha, va in ((0.25, 0, 'x', 'left', 'center'), (0, 0.19, 'y', 'center', 'bottom')): b.annotate('', (0.06 + dx, 0.06 + dy), (0.06, 0.06), arrowprops=dict(arrowstyle='-|>,head_width=0.13,head_length=0.28', color=INK, lw=0.8, shrinkA=0, shrinkB=0)); b.text(0.06 + dx * 1.18, 0.06 + dy * 1.2, t, style='italic', ha=ha, va=va, fontsize=7)
    with S.panel('c_binding_map') as out:
        S.tag(0.02, 2.55 + dy, 'c'); S.text(1.76, 2.55 + dy, 'Binding energy in the best host (eV per metal)', ha='center', fontsize=7.5); a = S.ax(0.06, 2.70 + dy, 3.40, 1.92); a.set_xlim(0, 12); a.set_ylim(5, 0); a.axis('off')
        pos = {m: (0, i) for i, m in enumerate(ALK)} | {m: (1, i) for i, m in enumerate(AE)} | {m: (2 + i, 2) for i, m in enumerate(TM)} | {m: (2 + i, 3) for i, m in enumerate(TM4)}
        for m, (x, y) in pos.items():
            e, h = best[m]; ok = e < 0; c = COL.get(m) if ok else '#e6e9ec'; a.add_patch(plt.Rectangle((x + 0.04, y + 0.04), 0.92, 0.92, fc=c if m != 'Li' else tint(c, 0.45), lw=0)); tc = 'white' if ok and m != 'Li' else INK
            a.text(x + 0.5, y + 0.38, m, ha='center', va='center', fontsize=7.5, fontweight='bold', color=tc); a.text(x + 0.5, y + 0.74, f'{e:.2f}'.replace('-', '−'), ha='center', va='center', fontsize=5.4, color=tc); out.append(dict(metal=m, best_host=h, binding_eV=round(e, 3), stays=ok))
        for y, t, c in ((0.55, 'stays in the cage (colors as in all figures)', None), (1.25, 'leaves the cage: the bulk metal is more stable', '#e6e9ec')):
            [a.add_patch(plt.Rectangle((2.5 + j * 0.26, y - 0.17), 0.26, 0.34, fc=q, lw=0)) for j, q in enumerate([COL[m] for m in ('Na', 'Ca', 'Sr', 'Ba')] if c is None else [c] * 4)]; a.text(3.75, y, t, va='center', fontsize=6.3)
    with S.panel('d_price_and_gain') as out:
        S.tag(3.58, 2.55 + dy, 'd'); a = S.ax(4.05, 2.70 + dy, 2.90, 1.66); a.set_xlim(0, 8.1); a.set_ylim(-2.3, 7.3); S.text(5.5, 2.55 + dy, 'Price and gain of moving an atom into the cage', ha='center', fontsize=7.5)
        a.axhspan(-2.3, 0, color=BLUE0, lw=0, zorder=0); a.plot([0, 7.3], [0, 7.3], color=TXT, lw=0.9, ls=(0, (4, 2)), zorder=1); a.axhline(0, color=INK, lw=0.7, zorder=1); pts, lab = [], []
        for m in ALK + AE + TM + TM4:
            e = best[m][0]; pts.append((ECOH[m], e)); lab.append(m); a.scatter(ECOH[m], e, s=17, color=COL[m] if e < 0 else LIGHT, edgecolor='white' if e < 0 else MID, linewidth=0.5, zorder=4); out.append(dict(metal=m, cohesive_energy_exp_eV=ECOH[m], binding_eV=round(e, 3), gain_eV=round(ECOH[m] - e, 3)))
        for m, dx in (('Ba', 0), ('Y', 0)): a.annotate('', (ECOH[m], best[m][0] + 0.16), (ECOH[m], ECOH[m]), arrowprops=dict(arrowstyle='-|>,head_width=0.12,head_length=0.26', color=DEEP, lw=0.9, shrinkA=0, shrinkB=0), zorder=3)
        T = lambda x, y, s, **k: a.text(x, y, s, **({'fontsize': 6.3, 'zorder': 6} | k)); T(5.0, 5.55, 'gains nothing', rotation=np.degrees(np.arctan2(1.66 / 9.6, 2.90 / 8.1)), ha='center', va='bottom', color=TXT, rotation_mode='anchor'); T(7.95, -1.95, 'stays in the cage', ha='right', color=DEEP)
        T(4.50, 2.55, f'gain {ECOH["Y"] - best["Y"][0]:.1f}', color=DEEP, fontweight='bold'); T(2.02, -0.62, f'gain {ECOH["Ba"] - best["Ba"][0]:.1f}', color=DEEP, fontweight='bold'); [a.annotate(m, (ECOH[m], best[m][0]), SIDE[d], textcoords='offset points', ha=('right', 'center', 'left')[int(np.sign(SIDE[d][0])) + 1], va=('top', 'center', 'bottom')[int(np.sign(SIDE[d][1])) + 1], fontsize=5.8, zorder=7, path_effects=[pe.withStroke(linewidth=1.4, foreground='white' if best[m][0] > 0.3 else BLUE0)]) for d, ms in LABEL.items() for m in ms.split()]; a.set_xlabel('Cohesive energy of the metal (eV)'); a.set_ylabel('Binding energy (eV)')
    S.save()


# ---------------------------------------------------------------- Fig. 2  the electrons enter bands that are already there
KN = {(0.5, 0.0): 'X', (0.5, 0.5): 'U', (0.0, 0.5): 'Y', (0.0, 0.0): 'Γ'}


def path(net):
    """distance along the k path (1/A) and its corners"""
    k, _, _ = E.path_bands(E.EMPTY[net]); lat = E.cell(f'{C}/{E.T1}/{net}_pristine/1_scf/POSCAR')[0]; x = np.r_[0, np.cumsum(np.linalg.norm(np.diff(k, axis=0) @ (2 * np.pi * np.linalg.inv(lat).T), axis=1))]
    i = [0] + [j for j in range(1, len(k)) if np.allclose(k[j], k[j - 1]) or j == len(k) - 1]; return x, [x[j] for j in i], [KN[tuple(np.round(k[j][:2], 3))] for j in i]


def overlay(ax, net, metal, pct, out, ylim=(-1.15, 1.0), title=None):
    """bands of the filled network (thin, color) on those of the empty network (broad, grey), aligned by the bands that take the electrons; zero = top of these bands"""
    x, tk, nm = path(net); _, e0, n0 = E.path_bands(E.EMPTY[net]); _, e, n = E.path_bands(E.PATHS[net, metal, pct]); up = E.VAL[metal] * E.CAGES[net] * pct // 100 // 2; core = n - n0 - up; s = (e[:, n0 + core:n] - e0[:, n0:n0 + up]).mean(); z = e[:, n0 + core:n].max(); c = COL[metal]
    for b in range(n0 - 14, n0 + 14):
        y = e0[:, b] + s - z; a = e[:, b + core] - z; new = 0 <= b - n0 < up
        if y.max() > ylim[0] and y.min() < ylim[1]: ax.plot(x, y, color='#aab1b9' if new else '#dde0e4', lw=3.0, zorder=2 + new, solid_capstyle='butt')
        if a.max() > ylim[0] and a.min() < ylim[1]: ax.plot(x, a, color=c, lw=1.5 if new else 0.75, zorder=5 + new)
        out += [dict(k_invA=round(u, 4), band=b - n0 + 1, takes_electrons=new, E_empty_eV=round(v, 4), E_filled_eV=round(w, 4)) for u, v, w in zip(x, y, a)]
    for t in tk[1:-1]: ax.axvline(t, color=INK, lw=0.6, zorder=1)
    ax.axhline(0, color=TXT, lw=0.6, ls=(0, (2, 2)), zorder=1); ax.set_xticks(tk); ax.set_xticklabels(nm); ax.tick_params(axis='x', length=0); ax.set_xlim(0, x[-1]); ax.set_ylim(*ylim); ax.set_title(title or f'{metal}@{net}'); return n0, n, core


def fig2():
    S = Sheet('fig2_empty_bands_predict', 4.98); R = {(r['network'], r['metal'], r['filling_pct']): r for r in rows_of(f'{EB}/band_overlap.csv')}; mev = lambda n, m: 1000 * float(R[n, m, '100']['rms_taken_eV'])
    for x, net, facts in ((0.02, 'qHP', '2 electrons per cage fill 2 bands'), (3.58, 'qTP2', '2 electrons per cage fill 1 band')): S.bar(x, 0.02, 3.40, net, facts, f'rms {mev(net, "Ba"):.0f}–{mev(net, "Ca"):.0f} meV')
    for k, x, net, m in (('a', 0.44, 'qHP', 'Ca'), ('b', 2.02, 'qHP', 'Ba'), ('c', 4.00, 'qTP2', 'Ca'), ('d', 5.58, 'qTP2', 'Ba')):
        with S.panel(f'{k}_bands_{m}_{net}') as out:
            a = S.ax(x, 0.52, 1.38, 1.80); overlay(a, net, m, 100, out); S.tag(x - 0.42 if k in 'ac' else x - 0.12, 0.42, k); a.text(0.96, -0.5, f'{mev(net, m):.0f} meV', transform=a.get_yaxis_transform(), ha='right', va='center', fontweight='bold', color=COL[m], fontsize=7.5, zorder=9, bbox=dict(fc='white', ec='none', pad=0.6))
            a.set_yticks([-1, -0.5, 0, 0.5, 1]); a.set_ylabel('Energy (eV)' if k in 'ac' else ''); k in 'bd' and a.set_yticklabels([])
    a = S.ax(1.2, 2.50, 4.6, 0.16); a.axis('off'); a.legend(handles=[Line2D([], [], color='#dde0e4', lw=3.4, label='empty network'), Line2D([], [], color='#aab1b9', lw=3.4, label='empty network, bands that take the electrons'), Line2D([], [], color=COL['Ca'], lw=1.6, label='with metal'), Line2D([], [], color=COL['Ba'], lw=1.6, label='with metal')][:2] + [(Line2D([], [], color=COL['Ca'], lw=1.6))], labels=['empty network', 'empty network, bands that take the electrons', 'with metal in every cage'], ncol=3, loc='center', handlelength=2.2, columnspacing=1.6)
    with S.panel('e_which_network') as out:
        S.tag(0.02, 2.93, 'e'); a = S.ax(0.44, 3.05, 2.95, 1.57); a.set_title('Which network the electrons favor'); Q = rows_of(f'{EB}/added_electrons.csv'); x, y = [[float(r[k]) for r in Q] for k in ('electrons_per_cage', 'qHP_minus_qTP2_eV')]
        a.fill_between(x, y, 0, color=BLUE0, lw=0, zorder=1); a.plot(x, y, color='#aab1b9', lw=3.0, zorder=2, solid_capstyle='round'); a.axhline(0, color=INK, lw=0.7, zorder=2); a.set_xlim(-0.16, 2.35); a.set_ylim(-0.92, 0.16)
        for r in rows_of(f'{C}/polymerisation_rigid_band_2026-12-25/data/rigid_band.csv'):
            m, v = r['metal'], float(r['DFT_qHP_minus_qTP_eV']); n = 0 if m in ('Be', 'Mg') else int(r['valence_electrons']); q = {'Li': -0.06, 'Na': 0.0, 'K': 0.06, 'Rb': -0.06, 'Cs': 0.0}.get(m, 0); a.scatter(n + q * 0, v, s=22, marker=MK.get(m, 'v' if m in ALK else 'X'), color=COL.get(m, MID), edgecolor='white', linewidth=0.5, zorder=5); out.append(dict(metal=m, electrons_given_per_cage=n, DFT_qHP_minus_qTP2_eV=v, empty_bands_eV=round(float(np.interp(n, x, y)), 3)))
        for n, t, yy, ha in ((0.06, 'Be, Mg', 0.075, 'left'), (0.94, 'Li', -0.285, 'right'), (0.94, 'Na', -0.221, 'right'), (1.07, 'K, Rb, Cs', -0.14, 'left'), (2.07, 'Ba', -0.607, 'left'), (2.07, 'Sr', -0.709, 'left'), (2.07, 'Ca', -0.785, 'left')): a.text(n, yy, t, fontsize=6.3, va='center', ha=ha)
        a.text(0.42, -0.27, 'electrons in the\nempty bands only', fontsize=6.3, color=TXT, ha='center', va='center'); a.text(1.42, -0.05, 'qHP gains', fontsize=6.5, color=DEEP, fontweight='bold', ha='center', va='center'); a.set_xticks([0, 0.5, 1, 1.5, 2]); a.set_xlabel('Electrons given to the network per cage'); a.set_ylabel('$E$(qHP) − $E$(qTP2) (eV/cage)')
    G = {(r['network'], r['metal'], r['source'], r['carrier'], r['electrons_per_cage']): r for r in rows_of(f'{EB}/band_edges.csv')}; rms = lambda q: np.sqrt(np.mean(np.square(q)))
    for k, x, net in (('f', 4.00, 'qHP'), ('g', 5.64, 'qTP2')):
        with S.panel(f'{k}_coupling_{net}') as out:
            S.tag(x - 0.42 if k == 'f' else x - 0.25, 2.93, k); a = S.ax(x, 3.05, 1.32, 1.32); d, w = [], []; a.plot([0, 4.3], [0, 4.3], color=INK, lw=0.8, zorder=1)
            for (n, m, _, c, _), r in G.items():
                if m == 'none' or n != net: continue
                for q in 'xy':
                    v, e, o = [float(g[f'E1_eff_{q}_eV']) for g in (r, G[net, 'none', 'expected', c, '2'], G[net, 'none', 'calculated', c, '0'])]; full = c == 'n'
                    a.scatter(o, v, s=9 if full else 24 - 6 * (m == 'Ba'), marker=MK[m], facecolor=LIGHT if full else 'none', edgecolor=LIGHT, linewidth=0.8, zorder=2); a.scatter(e, v, s=12 if full else 34 - 9 * (m == 'Ba'), marker=MK[m], facecolor=COL[m] if full else 'none', edgecolor=COL[m], linewidth=0.8, zorder=5 if full else 4)
                    d.append(e - v); w.append(o - v); out.append(dict(network=net, metal=m, carrier=c, direction=q, calculated_eV=v, expected_from_empty_bands_eV=e, edges_of_empty_network_eV=o))
            a.set_xlim(0, 4.3); a.set_ylim(0, 4.3); a.set_xticks(range(5)); a.set_yticks(range(5)); a.set_xlabel('From the empty network'); k == 'f' and a.set_ylabel('With metal'); k == 'g' and a.set_yticklabels([]); a.set_title(f'Coupling $E_1$ in {net} (eV)')
            a.text(0.96, 0.15, f'rms {rms(d):.2f} eV', transform=a.transAxes, ha='right', va='center', fontsize=6.5, fontweight='bold'); a.text(0.96, 0.06, f'({rms(w):.2f} eV)', transform=a.transAxes, ha='right', va='center', fontsize=6.5, color=MID)
    L = lambda m, c, f=1: Line2D([], [], ls='none', marker=m, ms=3.9 if f else 5.4, mfc=c if f else 'none', mec=c, mew=0.8); b = S.ax(3.62, 4.62, 3.36, 0.30); b.axis('off')
    k = dict(handletextpad=0.05, columnspacing=1.0, borderaxespad=0, fontsize=6.5); b.add_artist(b.legend([L(MK[m], COL[m]) for m in ('Ca', 'Sr', 'Ba')] + [L('o', TXT), L('o', TXT, 0)], ['Ca', 'Sr', 'Ba', 'electrons', 'holes'], ncol=5, loc='upper center', **k)); b.legend([L('o', LIGHT)], ['pale, in brackets: empty network without the added electrons'], loc='lower center', **k)
    S.save()


# ---------------------------------------------------------------- Fig. 3  filling is not doping
def two_levels(ax, metal, out):
    """energy levels of the two cages of the cell and the electrons that the metal gives"""
    D = {r['metal']: float(r['D_eV']) for r in rows_of(f'{EB}/half_filling.csv') if r['network'] == 'qHP'}.get(metal, 0) if metal != 'Na' else 0; c = COL[metal]; ax.set_xlim(0, 2); ax.set_ylim(-0.34, 0.30); ax.axis('off')
    for i, (y, n) in enumerate(((0, 1), (0, 1)) if not D else ((-D / 2, 2), (D / 2, 0))):
        x = 0.12 + i * 1.0; ax.plot([x, x + 0.72], [y, y], color=INK, lw=1.6, solid_capstyle='butt', zorder=3)
        for q, d in ((0.36, 1),) if n == 1 else ((0.24, 1), (0.48, -1)) if n == 2 else (): ax.annotate('', (x + q, y + 0.075 * d), (x + q, y - 0.075 * d), arrowprops=dict(arrowstyle='-|>,head_width=0.13,head_length=0.26', color=c, lw=1.3, shrinkA=0, shrinkB=0), zorder=5)
        ax.scatter([x + 0.36], [-0.285], s=62, facecolor=c if n else 'white', edgecolor=c if n else MID, linewidth=0.9, clip_on=False, zorder=4)
        if n: ax.text(x + 0.36, -0.289, metal, ha='center', va='center', color='white', fontsize=5.6, fontweight='bold', zorder=6)
        out.append(dict(cage=i + 1, contains=metal if n else 'nothing', level_eV=round(y, 3), electrons=n))
    if D: ax.plot([0.84, 1.84], [-D / 2] * 2, color=MID, lw=0.6, ls=(0, (2, 2))); ax.annotate('', (1.66, D / 2 - 0.005), (1.66, -D / 2), arrowprops=dict(arrowstyle='<|-|>,head_width=0.1,head_length=0.2', color=INK, lw=0.7, shrinkA=0, shrinkB=0)); ax.text(1.60, 0, f'{D:.2f} eV', ha='right', va='center', fontsize=6.5)


def pair_bands(ax, metal, pct, out, ylim=(-0.62, 0.62)):
    """the two bands of qHP that receive the electrons, on those of the empty network; zero = Fermi level (metal) or top of the filled band"""
    x, tk, nm = path('qHP'); _, e0, n0 = E.path_bands(E.EMPTY['qHP']); _, e, n = E.path_bands(E.PATHS['qHP', metal, pct]); core = n - n0 - 1; new = [n0, n0 + 1]; s = (e[:, [b + core for b in new]] - e0[:, new]).mean(); gap = e[:, n].min() - e[:, n - 1].max(); c = COL[metal]
    z = e[:, n - 1].max() if gap > 0 else float(re.findall(r'E-fermi :\s*(-?\d+\.\d+)', gzip.open(f'{C}/{E.T1}/{metal}_qHP/3_dense_dos_boltztrap/OUTCAR.gz', 'rt', errors='replace').read())[-1])
    for b in range(n0 - 12, n0 + 12):
        y, a, hit = e0[:, b] + s - z, e[:, b + core] - z, b in new
        if y.max() > ylim[0] and y.min() < ylim[1]: ax.plot(x, y, color='#aab1b9' if hit else '#e3e6e9', lw=3.0, zorder=2 + hit, solid_capstyle='butt')
        if a.max() > ylim[0] and a.min() < ylim[1]: ax.plot(x, a, color=c if hit else tint(c, 0.45), lw=1.5 if hit else 0.7, zorder=5 + hit)
        out += [dict(k_invA=round(u, 4), band=b - n0 + 1, takes_electrons=hit, E_empty_eV=round(v, 4), E_filled_eV=round(w, 4)) for u, v, w in zip(x, y, a)]
    if gap > 0: ax.axhspan(0, gap, color=BLUE0, lw=0, zorder=0)
    else: ax.axhline(0, color=RED, lw=0.9, ls=(0, (3, 2)), zorder=8)
    for t in tk[1:-1]: ax.axvline(t, color=INK, lw=0.6, zorder=1)
    ax.set_xticks(tk); ax.set_xticklabels(nm); ax.tick_params(axis='x', length=0); ax.set_xlim(0, x[-1]); ax.set_ylim(*ylim); ax.set_yticks([-0.5, 0, 0.5]); ax.set_ylabel('Energy (eV)'); return gap


def gap_series(ax, net, out):
    """HSE06 gap against the share of filled cages; a share without any number is hatched"""
    R = [r for r in FS if r['network'] == net]; pos = {0: 0, 25: 1, 50: 2, 75: 3, 100: 4}; have = lambda q: any(num(r['gap_HSE_eV']) is not None for r in R if int(r['filling_pct']) == q); off = {'Ca': -0.2, 'Sr': 0, 'Ba': 0.2, 'none': 0}
    for q, x in pos.items():
        if not have(q): pending(ax, rect=(x - 0.42, 0, 0.84, 1), tr=ax.get_xaxis_transform()); ax.text(x, 0.5, 'pending', transform=ax.get_xaxis_transform(), rotation=90, ha='center', va='center', color=TXT, fontsize=6, zorder=8, bbox=dict(fc='white', ec='none', pad=1.5))
    for r in R:
        g, m, q = num(r['gap_HSE_eV']), r['metal'], int(r['filling_pct']); out.append(dict(network=net, metal=m, filling_pct=q, gap_HSE_eV='pending' if g is None else g))
        if g is not None: ax.scatter(pos[q] + off[m], g, s=24, marker=MK[m], color=COL[m], edgecolor='white', linewidth=0.5, zorder=5)
    ax.axhline(0.2, color=RED, lw=0.8, ls=(0, (3, 2)), zorder=2); ax.set_xlim(-0.5, 4.5); ax.set_ylim(-0.09, 1.72); ax.set_xticks(range(5)); ax.set_xticklabels(pos); ax.set_yticks([0, 0.5, 1, 1.5]); ax.set_ylabel('HSE06 gap (eV)'); ax.set_xlabel('Filled cages (%)')
    return pos


def fig3():
    S = Sheet('fig3_filling_is_not_doping', 4.42); g50 = next(float(r['gap_HSE_eV']) for r in FS if (r['network'], r['metal'], r['filling_pct']) == ('qHP', 'Ca', '50'))
    for i, (metal, pct, img, name, facts, result) in enumerate((('Na', 100, 'qHP_Na100', 'Na in every cage', '2 electrons per cell', 'metal'), ('Ca', 50, 'qHP_Ca50', 'Ca in every second row', '2 electrons per cell', f'{g50:.2f} eV gap (HSE06)'))):
        y = 0.02 + i * 2.20; S.bar(0.02, y, 4.66, name, facts, result, h=0.2)
        with S.panel(f'{"ad"[i]}_picture_{metal}'): S.tag(0.02, y + 0.37, 'ad'[i]); picture(S.ax(0.22, y + 0.42, 1.55, 1.34), f'{OUT}/vesta/{img}.png')
        with S.panel(f'{"be"[i]}_levels_{metal}') as out:
            S.tag(1.86, y + 0.37, 'be'[i]); two_levels(S.ax(1.98, y + 0.54, 0.98, 1.06), metal, out); S.text(2.46, y + 1.76, ('equal cages:\nthe bands touch', 'unequal cages:\nthe bands part')[i], ha='center', fontsize=6.5, linespacing=1.25)
        with S.panel(f'{"cf"[i]}_bands_{metal}') as out:
            S.tag(3.06, y + 0.37, 'cf'[i]); a = S.ax(3.40, y + 0.42, 1.26, 1.40); gap = pair_bands(a, metal, pct, out); a.text(0.5, 0.035, 'half-filled pair' if gap < 0 else f'gap {gap:.2f} eV (PBE)', transform=a.transAxes, ha='center', va='bottom', fontsize=6.5, fontweight='bold', color=COL[metal], zorder=9, bbox=dict(fc='white', ec='none', pad=1))
    S.bar(4.92, 0.02, 2.06, 'HSE06', 'gap by filling')
    with S.panel('g_gap_qHP') as out:
        S.tag(4.92, 0.39, 'g'); a = S.ax(5.34, 0.44, 1.62, 1.40); gap_series(a, 'qHP', out); a.text(0.97, 0.94, 'qHP', transform=a.transAxes, ha='right', va='top', fontweight='bold', fontsize=7.5); a.scatter([4], [0], s=24, marker=MK['Na'], color=COL['Na'], edgecolor='white', linewidth=0.5, zorder=5, clip_on=False); a.text(3.80, 0.0, 'Na', fontsize=6.3, ha='right', va='center'); out.append(dict(network='qHP', metal='Na', filling_pct=100, gap_HSE_eV='metal (PBE and symmetry)')); a.text(-0.42, 0.225, '0.2 eV', fontsize=6, color=RED, va='bottom'); a.set_xlabel('')
    with S.panel('h_gap_qTP2') as out:
        S.tag(4.92, 2.59, 'h'); a = S.ax(5.34, 2.64, 1.62, 1.40); gap_series(a, 'qTP2', out); a.text(0.97, 0.94, 'qTP2', transform=a.transAxes, ha='right', va='top', fontweight='bold', fontsize=7.5)
    b = S.ax(5.20, 2.13, 1.80, 0.18); b.axis('off'); b.legend(handles=[Line2D([], [], ls='none', marker=MK[m], ms=4.3, color=COL[m], mec='white', mew=0.5, label='no metal' if m == 'none' else m) for m in ('none', 'Ca', 'Sr', 'Ba')], ncol=4, loc='center', handletextpad=0.05, columnspacing=0.7, borderaxespad=0)
    S.save()


# ---------------------------------------------------------------- Fig. 4  the new band edges scatter differently
DP = {(r['system'], r['hse_treatment'], r['T_K'], r['carrier'], r['direction']): r for r in rows_of(f'{C}/transport_dpt_2026-12-25/data/dpt_summary.csv')}
PS = {(r['system'], r['hse_treatment'], r['T_K'], r['carrier'], r['direction'][0]): r for r in rows_of(f'{C}/transport_screening_2026-12-25/data/power_factor_summary.csv')}
C2D = {(r['system'], r['direction']): float(r['C2D_N_per_m']) for r in rows_of(f'{C}/transport_dpt_2026-12-25/data/deformation_potentials.csv')}
both = lambda f: [f('rigid'), f('hsek')]; gm = lambda v: float(np.sqrt(v[0] * v[1])); PFL = 'Power factor (μW cm$^{-1}$ K$^{-2}$)'; name = lambda s: 'none' if 'pristine' in s else s.split('_')[0]
pf_dpt = lambda s, c, d, T='300': both(lambda h: float(DP[s, h, T, c, d]['PF_uW_cmK2'])); pf_fix = lambda s, c, d, T='300': both(lambda h: float(PS[s, h, T, c, d]['PF_uW_cmK2_tau1e_14']))
WAY = {('qHP', 0): dict(n='x', p='y'), ('qHP', 1): dict(n='x', p='y'), ('qTP2', 0): dict(n='y', p='x'), ('qTP2', 1): dict(n='x', p='y')}          # better direction of each structure


def causes(net, s, c):
    """change of the best power factor (300 K, DPT) against the empty network = band shape x coupling x rest"""
    o = f'{net}_pristine'; d0, d1 = WAY[net, 0][c], WAY[net, 1][c]; e = lambda s, d: float(DP[s, 'rigid', '300', c, d]['E1_eff_eV']) ** 2 / C2D[s, d]; t = gm(pf_dpt(s, c, d1)) / gm(pf_dpt(o, c, d0)); a = gm(pf_fix(s, c, d1)) / gm(pf_fix(o, c, d0)); b = e(o, d0) / e(s, d1); return dict(total=t, band_shape=a, coupling=b, states=t / a / b)


def fig4():
    S = Sheet('fig4_new_edges_scatter_differently', 4.60); CAUSE = (('band_shape', 'band shape', LIGHT), ('coupling', 'coupling $E_1$', DEEP), ('states', 'states to scatter into', '#8fb4dc'))
    for i, (net, c, ms) in enumerate((('qHP', 'n', ('Ca', 'Ba')), ('qTP2', 'p', ('Ca', 'Sr')))):
        y = 0.02 + i * 2.32; o = f'{net}_pristine'; d1, d0 = WAY[net, 1][c], WAY[net, 0][c]; ratio = {m: [u / v for u, v in zip(pf_dpt(f'{m}_{net}', c, d1), pf_dpt(o, c, d0))] for m in ms}; rg = lambda v: f'{min(v):.0f}–{max(v):.0f}' if max(v) > 5 else f'{min(v):.1f}–{max(v):.1f}'
        S.bar(0.02, y, 6.96, net, f'{"electrons" if c == "n" else "holes"} along ${d1}$ gain, {"holes" if c == "n" else "electrons"} lose', ',  '.join(f'{m} ×{rg(ratio[m])}' for m in ms))
        with S.panel(f'{"ad"[i]}_PF_{net}') as out:
            S.tag(0.02, y + 0.36, 'ad'[i]); a = S.ax(0.50, y + 0.40, 1.80, 1.44); top = {}
            for s, m in [(o, 'none')] + [(f'{m}_{net}', m) for m in ms]:
                for d in ('xy' if s == o and net == 'qTP2' else d1):
                    R = [r for r in csv.DictReader(gzip.open(f'{C}/transport_dpt_2026-12-25/data/dpt_{s}_rigid.csv.gz', 'rt')) if float(r['T_K']) == 300 and r['direction'] == d and (float(r['n2D_cm2']) > 0) == (c == 'n') and 5e11 <= abs(float(r['n2D_cm2'])) <= 1e14]
                    q = np.array(sorted((abs(float(r['n2D_cm2'])), float(r['PF_uW_cmK2'])) for r in R)); a.plot(*q.T, color=COL[m] if m != 'none' else '#aab1b9', lw=1.6 if m != 'none' else 3.0, zorder=4 if m != 'none' else 2, ls='-' if d == (d0 if m == 'none' else d1) else (0, (1.2, 1)), solid_capstyle='butt'); top[m, d] = q; out += [dict(system=f'{m}@{net}' if m != 'none' else net, direction=d, n2D_cm2=u, PF_uW_cmK2=v) for u, v in q]
            g = np.geomspace(1e12, 1e14, 200); f = lambda k: np.interp(np.log(g), np.log(top[k][:, 0]), top[k][:, 1]); big = max(ms, key=lambda m: top[m, d1][:, 1].max()); a.fill_between(g, f(('none', d0)), f((big, d1)), color=tint(COL[big], 0.10), lw=0, zorder=1)
            for m in ms: j = top[m, d1][:, 1].argmax(); u, v = top[m, d1][j]; a.text(u, v * 1.015, f'{m}  ×{v / top["none", d0][:, 1].max():.{0 if net == "qHP" else 1}f}', ha='center', va='bottom', fontweight='bold', fontsize=6.8, color=COL[m], zorder=6)
            a.set_xscale('log'); a.set_xlim(1e12, 1e14); a.set_ylim(0, (1400, 560)[i]); a.set_xlabel(f'{"Electrons" if c == "n" else "Holes"} (cm$^{{-2}}$)'); a.set_ylabel(PFL)
            a.text(1.35e12, (62, 40)[i], 'no metal' if net == 'qHP' else 'no metal, $x$ and $y$ (dots)', ha='left', va='bottom', fontsize=6.3, color=TXT, zorder=6)
        with S.panel(f'{"be"[i]}_causes_{net}') as out:
            S.tag(2.42, y + 0.36, 'be'[i]); a = S.ax(2.86, y + 0.40, 2.12, 1.44); a.axhline(1, color=INK, lw=0.8, zorder=4); x = 0; tick = []
            for q in 'np':
                for m in ms:
                    v = causes(net, f'{m}_{net}', q); out.append(dict(network=net, metal=m, carrier=q, **{k: round(w, 3) for k, w in v.items()}))
                    for j, (k, _, col) in enumerate(CAUSE): a.bar(x + (j - 1) * 0.24, v[k] - 1, 0.22, bottom=1, color=col, lw=0, zorder=3)
                    a.plot([x - 0.38, x + 0.38], [v['total']] * 2, color=COL[m], lw=1.8, zorder=6, solid_capstyle='butt'); low = min([v['total']] + [v[k] for k, _, _ in CAUSE]); a.text(x, v['total'] * 1.13 if v['total'] > 1 else low * 0.88, f'×{v["total"]:.{0 if v["total"] > 9.5 else 1 if v["total"] > 1 else 2}f}', ha='center', va='bottom' if v['total'] > 1 else 'top', color=COL[m], fontweight='bold', fontsize=6.8, zorder=7); tick.append((x, m)); x += 1
                x += 0.25
            a.axvline(1.625, color=GRID, lw=0.8, zorder=0); a.set_yscale('log'); a.set_ylim(0.04, 190); a.set_xlim(-0.55, 3.8); a.set_xticks([t for t, _ in tick]); a.set_xticklabels([m for _, m in tick]); a.tick_params(axis='x', length=0); a.set_yticks([0.1, 1, 10, 100]); a.set_yticklabels(['0.1', '1', '10', '100']); a.set_ylabel('Power factor, filled / empty')
            for u, t in ((0.5, 'electrons'), (2.75, 'holes')): a.text(u, 0.975, t, transform=a.get_xaxis_transform(), ha='center', va='top', fontsize=6.8)
        with S.panel(f'{"cf"[i]}_carriers_{net}') as out:
            S.tag(5.10, y + 0.36, 'cf'[i]); a = S.ax(5.62, y + 0.40, 1.34, 1.44)
            for m in ('none',) + ms:
                s = o if m == 'none' else f'{m}_{net}'; D = WAY[net, int(m != 'none')]
                for fn, lw, ls, z, tau in ((pf_dpt, 1.6, '-', 4, 'DPT'), (pf_fix, 1.0, (0, (2.5, 1.5)), 3, '1e-14 s')):
                    v = [gm(fn(s, q, D[q])) for q in 'np']; a.plot([0, 1], v, color=COL[m] if m != 'none' else MID, lw=lw, ls=ls, zorder=z, marker=MK[m], ms=4.6 if ls == '-' else 3.4, mec='white', mew=0.5, clip_on=False); out += [dict(network=net, metal=m, carrier=q, direction=D[q], relaxation_time=tau, PF_uW_cmK2=round(w, 1), PF_min=min(fn(s, q, D[q])), PF_max=max(fn(s, q, D[q]))) for q, w in zip('np', v)]
            a.set_yscale('log'); a.set_xlim(-0.22, 1.22); a.set_ylim(3, 5000); a.set_xticks([0, 1]); a.set_xticklabels(['electrons', 'holes']); a.tick_params(axis='x', length=0); a.set_ylabel(PFL); a.set_yticks([10, 100, 1000]); a.set_yticklabels(['10', '100', '1000'])
            for u, v, t in ((0.70, 70, 'τ from DPT') if net == 'qHP' else (0.5, 68, 'τ from DPT'), (0.5, 4.4, 'τ = 10 fs')): a.text(u, v, t, ha='center', va='center', fontsize=6.3, color=TXT)
    b = S.ax(2.62, 4.42, 2.6, 0.16); b.axis('off'); b.legend(handles=[Line2D([], [], color=INK, lw=1.8, label='total')] + [plt.Rectangle((0, 0), 1, 1, fc=k, lw=0, label=t) for _, t, k in CAUSE], ncol=4, loc='center', handlelength=0.9, handleheight=0.8, columnspacing=1.0, handletextpad=0.35, borderaxespad=0)
    S.save()


# ---------------------------------------------------------------- Fig. 5  what remains is heat
def fig5():
    S = Sheet('fig5_heat_remains', 2.62); KL = [1, 3, 5, 10, 30, 100]; LK = '$\\kappa_{\\rm L}$ (W m$^{-1}$ K$^{-1}$)'
    with S.panel('a_metal_modes') as out:
        S.tag(0.02, 0.10, 'a'); a = S.ax(0.84, 0.22, 1.63, 1.95); a.set_title('Vibrations of the metal atom'); M = [dict(system=f"{r['metal']}@{r['network']}" + (f" {r['filling_pct']}%" if r['filling_pct'] != '100' else ''), freq_THz=r['frequency_THz']) for r in rows_of(f'{ROOT}/data/09_metal_vibrations.csv')]; so = ['Ca@qHP', 'Ca@qTP2', 'Y@qHP', 'Sc@qHP', 'Sr@qHP', 'Sr@qTP2', 'Ba@qHP', 'Ba@qHP 50%', 'Ba@qTP2', 'Na@qHP', 'Cs@qHP', 'Na@qTP2']; assert set(so) == {r['system'] for r in M}
        a.axvspan(0, 2, color=BLUE0, lw=0, zorder=0)
        for i, k in enumerate(so):
            m = k.split('@')[0]; f = [float(r['freq_THz']) for r in M if r['system'] == k]; a.scatter(f, [i] * len(f), s=20, marker=MK.get(m, 'P'), color=COL[m], edgecolor='white', linewidth=0.5, zorder=4); out += [dict(system=k, freq_THz=round(v, 3), below_2_THz=v < 2) for v in f]
        [a.axhline(y, color=GRID, lw=0.6, zorder=1) for y in (1.5, 3.5, 5.5, 8.5)]; a.set_yticks(range(len(so))); a.set_yticklabels(so); a.tick_params(axis='y', length=0); a.set_ylim(len(so) - 0.4, -1.35); a.set_xlim(0, 13); a.set_xticks([0, 2, 4, 6, 8, 10, 12]); a.set_xlabel('Frequency (THz)'); a.annotate('carries most of the heat', (1.9, -0.8), (2.7, -0.8), fontsize=6.3, color=DEEP, va='center', fontweight='bold', arrowprops=dict(arrowstyle='-|>,head_width=0.13,head_length=0.26', color=DEEP, lw=0.9, shrinkA=1, shrinkB=0))
    with S.panel('b_ZT') as out:
        S.tag(2.66, 0.10, 'b'); a = S.ax(3.10, 0.22, 1.75, 1.95); a.set_title('$ZT$ at 300 K'); Z = rows_of(f'{C}/transport_screening_2026-12-25/data/zt_vs_kappaL.csv')
        for s, c, d, lab in (('Ba_qHP', 'n', 'x', 'Ba@qHP, electrons'), ('Ca_qTP2', 'p', 'y', 'Ca@qTP2, holes')):
            m = s.split('_')[0]; D = [np.array([float(DP[s, h, '300', c, d][f'ZT_kappaL_{k}']) for k in KL]) for h in ('rigid', 'hsek')]; F = [np.array([float(r[f'ZT_kappaL_{k}']) for k in KL]) for r in Z if (r['system'], r['T_K'], r['carrier'], r['direction']) == (s, '300', c, 2 * d)]; assert len(F) == 2
            for q, ls, t in ((D, '-', 'DPT'), (F, (0, (2.5, 1.5)), '1e-14 s')): v = np.sqrt(q[0] * q[1]); a.plot(KL, v, color=COL[m], lw=1.6 if ls == '-' else 1.0, ls=ls, marker=MK[m], ms=4.2 if ls == '-' else 3.2, mec='white', mew=0.5, zorder=4, clip_on=False); out += [dict(structure=lab, relaxation_time=t, T_K=300, kappa_L_W_mK=k, ZT_min=round(min(x, y), 4), ZT_max=round(max(x, y), 4)) for k, x, y in zip(KL, *q)]
        a.axhline(1, color=RED, lw=0.8, ls=(0, (3, 2)), zorder=2); a.set_xscale('log'); a.set_yscale('log'); a.set_xlim(0.9, 160); a.set_ylim(0.002, 14); a.set_xticks([1, 10, 100]); a.set_xticklabels(['1', '10', '100']); a.set_yticks([0.01, 0.1, 1, 10]); a.set_yticklabels(['0.01', '0.1', '1', '10']); a.set_xlabel(LK); a.set_ylabel('$ZT$')
        a.text(0.05, 0.40, 'τ = 10 fs', transform=a.transAxes, fontsize=6.3, color=TXT); a.text(0.40, 0.90, 'τ from DPT', transform=a.transAxes, fontsize=6.3, color=TXT); a.legend(handles=[Line2D([], [], color=COL[m], lw=1.6, marker=MK[m], ms=4.2, mec='white', mew=0.5, label=t) for m, t in (('Ba', 'Ba@qHP, electrons'), ('Ca', 'Ca@qTP2, holes'))], loc='lower left', borderaxespad=0.2, handlelength=1.5, labelspacing=0.25, fontsize=6.2)
    with S.panel('c_kappa') as out:
        S.tag(5.00, 0.10, 'c'); a = S.ax(5.46, 0.22, 1.50, 1.95); a.set_title('Heat carried by the lattice, 300 K'); K = rows_of(f'{HERE}/data/kappa_L_300K.csv'); so = list(dict.fromkeys(r['x_label'] for r in K)); at = {k: 0 if i == 0 else i + 0.95 for i, k in enumerate(so)}; a.set_yscale('log'); a.set_ylim(1, 300); a.set_xlim(-0.55, len(so) + 0.45)
        for k, x in at.items():
            R = [r for r in K if r['x_label'] == k]
            if not any(num(r['kappa_W_mK']) for r in R): pending(a, rect=(x - 0.42, 0, 0.84, 1), tr=a.get_xaxis_transform()); a.text(x, 0.5, 'pending', transform=a.get_xaxis_transform(), rotation=90, ha='center', va='center', color=TXT, fontsize=6, zorder=8, bbox=dict(fc='white', ec='none', pad=1.5))
            for r in R:
                v = num(r['kappa_W_mK']); out.append({q: r[q] or 'pending' for q in ('system', 'direction', 'kappa_W_mK', 'error_W_mK', 'kind', 'source')})
                if v: e = r['kind'] == 'experiment'; m = k.split('@')[0] if '@' in k else 'none'; a.errorbar(x + dict(x=-0.2, y=0.2).get(r['direction'], 0), v, float(r['error_W_mK'] or 0), fmt='*' if e else MK[m], ms=6 if e else 4.2, mfc='white' if e else COL[m], mec=INK if e else COL[m], mew=0.8, ecolor=INK if e else COL[m], elinewidth=0.8, capsize=0, zorder=5)
        [a.text(0.42, y, t, fontsize=6.3, color=TXT, va='center') for y, t in ((118, 'theory'), (5.2, 'theory'), (2.5, 'expt.'))]; a.set_xticks(list(at.values())); a.set_xticklabels(so, rotation=40, ha='right', rotation_mode='anchor'); a.tick_params(axis='x', length=0); a.set_yticks([1, 10, 100]); a.set_yticklabels(['1', '10', '100']); a.set_ylabel(LK)
    S.save()


# ---------------------------------------------------------------- table of contents graphic: layout only
def figtoc():
    S = Sheet('toc_layout_sketch', 1.75, 3.25); a = S.ax(0.04, 0.30, 1.50, 1.18); picture(a, f'{OUT}/vesta/qTP2_Sr100.png'); a = S.ax(1.98, 0.30, 1.20, 1.10); x, tk, _ = path('qTP2'); _, e0, n0 = E.path_bands(E.EMPTY['qTP2']); _, e, n = E.path_bands(E.PATHS['qTP2', 'Sr', 100]); core = n - n0 - 1; s = (e[:, n0 + core] - e0[:, n0]).mean()
    for b in (0, 1): a.plot(x, e0[:, n0 + b] + s - e[:, n - 1].max(), color='#aab1b9' if not b else '#dde0e4', lw=5, solid_capstyle='round')
    for b in (0, 1): a.plot(x, e[:, n0 + core + b] - e[:, n - 1].max(), color=COL['Sr'], lw=2 if not b else 1)
    a.set_ylim(-0.62, 0.62); a.axis('off'); S.text(0.80, 0.15, 'metal in the cage', ha='center', fontsize=8); S.text(2.58, 0.15, 'empty bands predict', ha='center', fontsize=8); S.text(2.45, 1.55, 'stability, gap, scattering', ha='center', fontsize=8, fontweight='bold', color=DEEP); S.text(0.80, 1.58, 'layout sketch, to be redrawn', ha='center', fontsize=6, color=MID)
    b = S.ax(1.50, 0.66, 0.50, 0.34); b.axis('off'); b.set_xlim(0, 1); b.set_ylim(0, 1); b.annotate('', (0.98, 0.35), (0.05, 0.35), arrowprops=dict(arrowstyle='-|>,head_width=0.22,head_length=0.4', color=INK, lw=1.4)); b.text(0.48, 0.62, '2 e$^−$', ha='center', va='bottom', fontsize=8); S.save()


if __name__ == '__main__':
    for n in sorted(ONLY):
        globals()[f'fig{n}']()
