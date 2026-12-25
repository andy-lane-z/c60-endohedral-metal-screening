#!/usr/bin/env python3
"""Main figures of the paper (the numbered report figures are in make_figures.py).

usage (from anywhere):  python3 figures/make_paper_figures.py

figures/paper/panels/<panel>.pdf/.png, figures/paper/data/<panel>.csv, figures/paper/combined/<figure>.pdf/.png
Colours: isolated cage blue, qHP orange, qTP green, metal purple.  Numbers of Fig. 2 come from figures/data/ (make_figures.py).
"""
import csv, functools, os
import numpy as np
import matplotlib as mpl
import matplotlib.pyplot as plt
import matplotlib.ticker
from matplotlib.collections import LineCollection
from matplotlib.lines import Line2D
from matplotlib.patches import Circle, FancyBboxPatch, Rectangle

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); C = f'{ROOT}/calculations'; OUT = f'{HERE}/paper'
for sub in ('panels', 'data', 'combined'):
    os.makedirs(f'{OUT}/{sub}', exist_ok=True)
mpl.rcParams.update({
    'font.family': 'sans-serif', 'font.sans-serif': ['Liberation Sans', 'Arial', 'Helvetica', 'DejaVu Sans'],
    'font.size': 7, 'axes.labelsize': 7.5, 'axes.titlesize': 7.5, 'xtick.labelsize': 6.5, 'ytick.labelsize': 6.5,
    'legend.fontsize': 6.5, 'axes.linewidth': 0.6, 'xtick.major.width': 0.6, 'ytick.major.width': 0.6,
    'xtick.major.size': 2.5, 'ytick.major.size': 2.5, 'axes.spines.top': False, 'axes.spines.right': False,
    'pdf.fonttype': 42, 'ps.fonttype': 42, 'savefig.dpi': 600, 'axes.edgecolor': '#333333',
    'xtick.color': '#333333', 'ytick.color': '#333333', 'axes.labelcolor': '#191919', 'text.color': '#191919'})
W2 = 7.09                      # double column width (in)
INK, INK2, GRID, BAND = '#191919', '#666666', '#d9d9d9', '#f2f2f2'
HOST = {'iso': ('#257de0', 'o', 'Isolated C$_{60}$'), 'qHP': ('#f47230', 's', 'qHP network'), 'qTP2': ('#00b894', '^', 'qTP network')}
METAL, METAL_L = '#6b3fa0', '#cbb8e3'      # metal atoms; light step of the same hue
ALK, AE = ['Li', 'Na', 'K', 'Rb', 'Cs'], ['Be', 'Mg', 'Ca', 'Sr', 'Ba']
TM = ['Sc', 'Ti', 'V', 'Cr', 'Mn', 'Fe', 'Co', 'Ni', 'Cu', 'Zn']; TM4 = ['Y', 'Zr', 'Nb', 'Mo', 'Tc', 'Ru', 'Rh', 'Pd', 'Ag', 'Cd']
ORDER = ALK + AE + TM + TM4
rows_of = lambda p: list(csv.DictReader(open(p)))
PANELS = {}


def panel(name, size):
    def deco(fn):
        PANELS[name] = (fn, size); return fn
    return deco


def grid(ax):
    ax.yaxis.grid(True, color=GRID, lw=0.5, zorder=0); ax.set_axisbelow(True)


# ================================================================ structures
def read(p):
    L = open(p).read().split('\n'); lat = np.array([[float(x) for x in l.split()] for l in L[2:5]]) * float(L[1])
    el, n = L[5].split(), [int(x) for x in L[6].split()]; i = 8 if L[7].strip()[0] in 'Dd' else 9
    F = np.array([[float(x) for x in l.split()[:3]] for l in L[i:i + sum(n)]]); return lat, F[:n[0]], F[n[0]:]


@functools.lru_cache(None)
def load(p):
    lat, F, M = read(p); return lat, F, M, *cages(lat, F)


def cages(lat, F):
    """whole cages in Cartesian coordinates: [(centre, atoms, bonds)], and bonds between cages [(p, q)] of the home cell"""
    T = np.array([[i, j, 0] for i in (-1, 0, 1) for j in (-1, 0, 1)]); nb = [[] for _ in F]
    for t in T:
        r = np.linalg.norm((F[None] + t - F[:, None]) @ lat, axis=2)
        for i, j in zip(*np.where((r > .1) & (r < 1.85))): nb[i].append((j, tuple(t)))
    assert {len(x) for x in nb} == {3, 4}
    sp3 = np.array([len(x) == 4 for x in nb]); cage = {}; out = []
    for s in range(len(F)):                                  # walk over bonds that are not sp3-sp3: stays on one cage
        if s in cage: continue
        cage[s] = (len(out), np.zeros(3, int)); todo = [s]; mem = [s]
        while todo:
            i = todo.pop()
            for j, t in nb[i]:
                if j not in cage and not (sp3[i] and sp3[j]):
                    cage[j] = (len(out), cage[i][1] + t); todo.append(j); mem.append(j)
        out.append(mem)
    X = np.array([(F[i] + cage[i][1]) @ lat for i in range(len(F))]); res = []; inter = []
    for c, mem in enumerate(out):
        assert len(mem) == 60
        b = [(i, j) for i in mem for j, t in nb[i] if i < j and cage[j][0] == c and np.array_equal(cage[i][1] + t, cage[j][1])]
        res.append((X[mem].mean(0), {i: X[i] for i in mem}, b))
    for i in range(len(F)):
        for j, t in nb[i]:
            if (cage[i][0], *cage[i][1]) != (cage[j][0], *(cage[j][1] - t)):
                inter.append((X[i], X[i] + (F[j] + t - F[i]) @ lat, sp3[[k for k, _ in nb[j]]].sum()))
    return res, inter


SR = {'qHP': f'{C}/round4_2026-12-14/calculations/transport_stage1/Sr_qHP/1_scf/POSCAR',
      'qTP2': f'{C}/round7_2026-12-25/calculations/electronic/A_qTP2_Sr_full_filling/1_scf/POSCAR'}


def shade(z, lo, hi):
    f = np.clip((z - lo) / (hi - lo), 0, 1); a, b = np.array(mpl.colors.to_rgb('#dcdcdc')), np.array(mpl.colors.to_rgb('#3a3a3a')); return a + (b - a) * f ** 1.3


def draw(ax, host, view, xlim, ylim):
    """top view (x, y; looking down z) or side view (x, z; looking along y) of the Sr-filled network"""
    lat, F, M, cg, inter = load(SR[host]); col = HOST[host][0]
    h, v, d = (0, 1, 2) if view == 'top' else (0, 2, 1); sgn = 1 if view == 'top' else -1
    z0 = np.mean([c[0][2] for c in cg]); shift = np.zeros(3); shift[2] = -z0
    im = [np.array([i, j, 0]) @ lat + shift for i in range(-3, 6) for j in range(-3, 5)] if view == 'top' else [np.array([i, 0, 0]) @ lat + shift for i in range(-3, 6)]
    keep = cg if view == 'top' else [min(cg, key=lambda c: c[0][1])]                       # side view: one row of cages
    segs = []; centres = []; y0 = keep[0][0][1]
    for t in im:
        for c, at, b in keep:
            p = c + t; centres.append(p); lo, hi = (-3.6, 3.6)
            for i, j in b:
                q, r = at[i] + t, at[j] + t; z = sgn * ((q + r)[d] / 2 - (0 if view == 'top' else y0)); segs.append((z, q, r, shade(z, lo, hi), 0.35 + 0.5 * np.clip((z + 3.6) / 7.2, 0, 1)))
        for m in M @ lat:
            m = m + np.round((cg[0][0] - m) @ np.linalg.inv(lat) * [1, 1, 0]) @ lat if len(cg) == 1 else m
            if view == 'top' or min(np.linalg.norm((m - c[0]) - np.round((m - c[0]) @ np.linalg.inv(lat)) @ lat) for c in keep) < 2.5:
                segs.append((0, m + t, None, None, None))
        for p, q, _ in inter:
            if view == 'top' or abs((p + q)[1] / 2 - y0) < 2: segs.append((2.5 if view == 'top' else 3, p + t, q + t, col, 1.7))
    inside = lambda p: xlim[0] - 2 < p[h] < xlim[1] + 2 and ylim[0] - 2 < p[v] < ylim[1] + 2
    segs = sorted((s for s in segs if inside(s[1])), key=lambda s: s[0])
    for zo, sel in ((3, [s for s in segs if s[2] is not None and s[0] <= 0]), (5, [s for s in segs if s[2] is not None and s[0] > 0])):   # behind / in front of the metal
        ax.add_collection(LineCollection([[(p[h], p[v]), (q[h], q[v])] for _, p, q, _, _ in sel], colors=[s[3] for s in sel], linewidths=[s[4] for s in sel], capstyle='round', zorder=zo))
    for s in segs:
        if s[2] is None: ax.add_patch(Circle((s[1][h], s[1][v]), 1.15, fc=METAL, ec='white', lw=0.5, zorder=4))
    ax.set_xlim(*xlim); ax.set_ylim(*ylim); ax.set_aspect('equal'); ax.axis('off')
    return lat, cg, inter, centres, M


W_NET, H_TOP, H_SIDE = 37.6, 25.2, 10.3        # windows (Angstrom)


def triad(ax, x, y, h, v, L=1.7):
    for dx, dy, s, ha, va in ((L, 0, h, 'left', 'center'), (0, L, v, 'center', 'bottom')):
        ax.annotate('', (x + dx, y + dy), (x, y), arrowprops=dict(arrowstyle='-|>,head_width=0.12,head_length=0.25', color=INK, lw=0.7, shrinkA=0, shrinkB=0), zorder=12)
        ax.text(x + dx * 1.12, y + dy * 1.08, s, fontsize=6.5, style='italic', ha=ha, va=va, zorder=12)


def network(name, host):
    @panel(name, (W2 * 0.48, 3.15))
    def p(fig, spec):
        g = spec.subgridspec(2, 1, height_ratios=[H_TOP, H_SIDE], hspace=0.05); a, s = fig.add_subplot(g[0]), fig.add_subplot(g[1])
        lat, F, M, cg, inter = load(SR[host]); c0 = cg[0][0]; A, B_ = lat[0, 0], lat[1, 1]; x0, y0 = c0[0] - 5.0, c0[1] - 4.6
        draw(a, host, 'top', (x0, x0 + W_NET), (y0, y0 + H_TOP)); draw(s, host, 'side', (x0, x0 + W_NET), (-4.5, H_SIDE - 4.5))
        a.add_patch(Rectangle(c0[:2], A, B_, fill=False, ec=INK, lw=0.8, ls=(0, (4, 2)), zorder=9))
        lab = lambda x, y, t, **k: a.text(c0[0] + x, c0[1] + y, t, fontsize=6.5, ha=k.pop('ha', 'center'), va='center', zorder=12, **k)
        if host == 'qHP':
            lab(1.5 * A, 2.35, '[2+2]'); lab(2.5 * A, 3.15, 'single'); triad(a, c0[0] + 2 * A - 1.2, c0[1] + B_ / 2 + 1.6, 'x', 'y')
        else:
            lab(1.5 * A, 2.0, '[2+2]'); lab(2 * A + 0.45, B_ / 2, '[2+2],\nedge-on', ha='left', linespacing=1.0); triad(a, c0[0] + 1.5 * A - 1.2, c0[1] + 1.5 * B_ - 1.0, 'x', 'y')
        gap = min(cg, key=lambda c: c[0][1])[0][0] - c0[0] + 0.5 * A                      # between two cages of the row shown
        triad(s, c0[0] + gap % A - 1.1, 2.5, 'x', 'z', L=1.5)
        off = min(np.linalg.norm((m - c[0]) - np.round((m - c[0]) @ np.linalg.inv(lat)) @ lat) for c in cg for m in M @ lat)
        return [dict(network=host, a_A=A, b_A=B_, cages_per_cell=len(cg), intercage_bonds_per_cell=len(inter) // 2, metal='Sr', metal_offset_A=off)]
    return p


network('fig1a_qHP_network', 'qHP')
network('fig1b_qTP_network', 'qTP2')

S7 = f'{ROOT}/inputs/transport_stage7_filling_inputs'
FILL = {('qHP', 0): (SR['qHP'], 0), ('qHP', 25): (f'{S7}/Ba_qHP_25pct/1_relax/POSCAR', 1), ('qHP', 50): (f'{C}/round5_2026-12-18/calculations/filling_50pct/Ba_qHP_50pct/2_scf/POSCAR', 1),
        ('qHP', 75): (f'{S7}/Ba_qHP_75pct/1_relax/POSCAR', 1), ('qHP', 100): (SR['qHP'], 1),
        ('qTP2', 0): (SR['qTP2'], 0), ('qTP2', 25): (f'{S7}/Sr_qTP2_25pct/1_relax/POSCAR', 1), ('qTP2', 50): (f'{S7}/Sr_qTP2_50pct/1_relax/POSCAR', 1),
        ('qTP2', 75): (f'{S7}/Sr_qTP2_75pct/1_relax/POSCAR', 1), ('qTP2', 100): (SR['qTP2'], 1)}


@panel('fig1c_filling_series', (W2 * 0.55, 1.9))
def p1c(fig, spec):
    g = spec.subgridspec(2, 5, height_ratios=[32.4, 35.7], hspace=0.06, wspace=0.03); rows = []
    for r, host in enumerate(('qHP', 'qTP2')):
        for k, pct in enumerate((0, 25, 50, 75, 100)):
            ax = fig.add_subplot(g[r, k]); lat, F, M, cg, _ = load(FILL[host, pct][0]); M = M if FILL[host, pct][1] else M[:0]; inv = np.linalg.inv(lat); full = [any(np.linalg.norm(((m @ lat - c[0]) - np.round((m @ lat - c[0]) @ inv * [1, 1, 0]) @ lat)) < 2.5 for m in M) for c in cg]
            assert round(100 * np.mean(full)) == pct, (host, pct, full)
            c0 = cg[full.index(True)][0] if any(full) else cg[0][0]
            rows_y = 8.0 if host == 'qHP' else 9.1                                   # 4 x 4 cages
            for i in range(-6, 9):
                for j in range(-6, 9):
                    for c, f in zip(cg, full):
                        x, y = (c[0] - c0 + np.array([i, j, 0]) @ lat)[:2]
                        if -0.5 < x < 3.6 * 9.15 and -0.5 < y < 3.3 * rows_y:
                            ax.add_patch(Circle((x, y), 3.7, fc=METAL_L if f else 'white', ec=METAL if f else '#8c8c8c', lw=0.55, zorder=3))
                            if f: ax.add_patch(Circle((x, y), 1.4, fc=METAL, lw=0, zorder=4))
            ax.set_xlim(-4.2, 36.5); ax.set_ylim(-4.2, 3 * rows_y + 4.2); ax.set_aspect('equal', anchor='N'); ax.axis('off')
            if r == 0: ax.set_title(f'{pct} %', fontsize=7, pad=2)
            if k == 0: ax.text(-0.04, 0.5, 'qHP' if host == 'qHP' else 'qTP', transform=ax.transAxes, rotation=90, ha='right', va='center', color=INK, fontsize=7)
            rows.append(dict(network=host, filling_pct=pct, cages_in_cell=len(cg), filled_cages=int(sum(full))))
    return rows


B = {}
for r in rows_of(f'{HERE}/data/fig2_binding_energy_series.csv'): B.setdefault(r['metal'], {})[r['host']] = float(r['binding_eV'])


@panel('fig1d_metals_screened', (W2 * 0.42, 1.9))
def p1d(fig, spec):
    ax = fig.add_subplot(spec); rows = []
    pos = {m: (0, i) for i, m in enumerate(ALK)} | {m: (1, i) for i, m in enumerate(AE)} | {m: (2 + i, 2) for i, m in enumerate(TM)} | {m: (2 + i, 3) for i, m in enumerate(TM4)}
    for m, (x, y) in pos.items():
        h = next(q for q in ('qHP', 'iso', 'qTP2') if q in B[m]); ok = B[m][h] < 0; n = 1 if m in ALK else 2
        fc, tc = (('#ececec', INK2) if not ok else (METAL_L, INK) if n == 1 else (METAL, 'white'))
        ax.add_patch(FancyBboxPatch((x + .06, y + .06), .88, .88, boxstyle='round,pad=0,rounding_size=0.12', fc=fc, lw=0)); ax.text(x + .5, y + .52, m, ha='center', va='center', color=tc, fontsize=6.5)
        rows.append(dict(metal=m, host_used=h, binding_eV=B[m][h], bound=ok, valence_electrons=n if m in ALK + AE else ''))
    n = [sum(1 for r in rows if not r['bound']), sum(1 for r in rows if r['bound'] and r['valence_electrons'] == 1), sum(1 for r in rows if r['bound'] and r['valence_electrons'] == 2)]
    for i, (fc, t) in enumerate((('#ececec', f'not bound ({n[0]} metals)'), (METAL_L, f'bound, gives 1 electron ({n[1]})'), (METAL, f'bound, gives 2 electrons ({n[2]})'))):
        ax.add_patch(FancyBboxPatch((2.9, .06 + i * .62), .42, .42, boxstyle='round,pad=0,rounding_size=0.08', fc=fc, lw=0)); ax.text(3.55, .28 + i * .62, t, va='center', fontsize=6.5)
    ax.set_xlim(-0.05, 12.05); ax.set_ylim(5.05, -0.05); ax.set_aspect('equal'); ax.axis('off')
    return rows


# ================================================================ Fig. 2 which metals stay in the cage, and why qHP gains
@panel('fig2a_binding_energy', (W2, 2.5))
def p2a(fig, spec):
    ax = fig.add_subplot(spec); rows = []; off = {'iso': -0.22, 'qHP': 0.0, 'qTP2': 0.22}
    for h, (col, mk, lab) in HOST.items():
        s = [(i + off[h], B[m][h], m) for i, m in enumerate(ORDER) if h in B[m]]
        ax.scatter([q[0] for q in s], [q[1] for q in s], s=20, marker=mk, color=col, edgecolor='white', linewidth=0.5, zorder=3, label=lab); rows += [dict(metal=m, host=h, binding_eV=y) for _, y, m in s]
    ax.axhline(0, color=INK, lw=0.7, zorder=2); ax.set_ylim(-2.0, 7.4)
    for i, (a, b, t) in enumerate(((0, 4, 'Alkali'), (5, 9, 'Alkaline earth'), (10, 19, '3d'), (20, 29, '4d'))):
        if i % 2: ax.axvspan(a - .5, b + .5, color=BAND, zorder=0, lw=0)
        ax.text((a + b) / 2, 6.85, t, ha='center', va='bottom', fontsize=6.5, color=INK2)
    ax.set_xlim(-0.6, 29.6); ax.set_xticks(range(30)); ax.set_xticklabels(ORDER); ax.set_ylabel('Binding energy (eV per metal)')
    ax.text(29.45, -0.15, 'bound', fontsize=6.5, color=INK2, va='top', ha='right'); ax.text(29.45, 0.12, 'not bound', fontsize=6.5, color=INK2, va='bottom', ha='right')
    ax.legend(loc='upper left', bbox_to_anchor=(0.0, 0.93), facecolor='white', edgecolor='none', framealpha=1, handletextpad=0.3); grid(ax)
    return rows


def cost(name, src, title, legend):
    @panel(name, (W2 * 0.24, 2.0))
    def p(fig, spec):
        ax = fig.add_subplot(spec); R = rows_of(f'{HERE}/data/{src}.csv'); x = [float(r['ionisation_cost_eV']) for r in R]; col = HOST['iso'][0]
        a, b = [float(r['binding_pbe_d3_eV']) for r in R], [float(r['binding_pbe_only_eV']) for r in R]
        ax.plot(x, a, color=col, lw=1.0, marker='o', ms=4.2, mec='white', mew=0.5, label='PBE+D3', zorder=3)
        ax.plot(x, b, color=col, lw=1.0, ls='--', marker='o', ms=4.2, mfc='white', mec=col, mew=0.8, label='PBE', zorder=3)
        for r, u, v, w in zip(R, x, a, b):
            dx, dy, ha = {'Ca': (4, -7, 'left'), 'Sr': (4, -7, 'left'), 'Ba': (5, -9, 'left'), 'Li': (-1, 4, 'center')}.get(r['metal'], (0, 4, 'center'))
            ax.annotate(r['metal'], (u, max(v, w)), xytext=(dx, dy), textcoords='offset points', ha=ha, fontsize=6.5)
        ax.axhline(0, color=INK, lw=0.6, zorder=1); ax.set_xlabel('$\\Sigma I + E_{\\rm coh}$ (eV)'); ax.set_ylabel('Binding energy (eV)'); ax.set_title(title, loc='left', fontsize=7, color=INK2); ax.margins(y=0.14); ax.yaxis.set_major_locator(mpl.ticker.MultipleLocator(0.5 if legend else 1))
        if legend: ax.legend(frameon=False, loc='lower right', handlelength=2.0, borderaxespad=0.1)
        return [dict(metal=r['metal'], ionisation_cost_eV=u, binding_PBE_D3_eV=v, binding_PBE_eV=w) for r, u, v, w in zip(R, x, a, b)]
    return p


cost('fig2b_ionisation_cost_alkali', 'fig3a_alkali_ionisation_cost', 'Alkali, isolated cage', True)
cost('fig2c_ionisation_cost_alkaline_earth', 'fig3b_alkaline_earth_ionisation_cost', 'Alkaline earth, isolated cage', False)
RB = rows_of(f'{C}/polymerisation_rigid_band_2026-12-25/data/rigid_band.csv')


def sblock(ax):
    ax.axvspan(4.5, 9.6, color=BAND, zorder=0, lw=0); ax.set_xticks(range(10)); ax.set_xticklabels([r['metal'] for r in RB]); ax.set_xlim(-0.6, 9.6); ax.axhline(0, color=INK, lw=0.7, zorder=4); grid(ax)


@panel('fig2d_polymerisation_energy', (W2 * 0.45, 2.0))
def p2d(fig, spec):
    ax = fig.add_subplot(spec)
    for j, (h, k) in enumerate((('qHP', 'dE_poly_qHP_eV'), ('qTP2', 'dE_poly_qTP_eV'))):
        ax.bar([i + (j - .5) * .4 for i in range(10)], [float(r[k]) for r in RB], width=.36, color=HOST[h][0], lw=0, zorder=3, label=HOST[h][2])
    sblock(ax); ax.set_ylim(-0.85, 0.22); ax.set_ylabel('$\\Delta E_{\\rm poly}$ (eV per cage)'); ax.legend(frameon=False, loc='lower left', borderaxespad=0.2, handlelength=1.0, handleheight=0.8)
    return [dict(metal=r['metal'], qHP_eV_per_cage=r['dE_poly_qHP_eV'], qTP_eV_per_cage=r['dE_poly_qTP_eV']) for r in RB]


@panel('fig2e_rigid_band_test', (W2 * 0.45, 2.0))
def p2e(fig, spec):
    ax = fig.add_subplot(spec); y = [float(r['DFT_qHP_minus_qTP_eV']) for r in RB]
    ax.scatter(range(10), y, s=24, color=INK, edgecolor='white', linewidth=0.5, zorder=5)
    for a, b, i, xt, t in ((-0.4, 4.4, 0, 3.0, '1 electron'), (4.6, 9.4, 5, 5.7, '2 electrons')):
        v = float(RB[i]['rigid_band_qHP_minus_qTP_eV']); ax.plot([a, b], [v, v], color=INK2, lw=1.2, ls='--', zorder=4); ax.text(xt, v + 0.03, t, color=INK2, fontsize=6.5, va='bottom', ha='center')
    sblock(ax); ax.set_ylim(-0.85, 0.22); ax.set_ylabel('qHP − qTP (eV per cage)')
    ax.legend(handles=[Line2D([], [], color=INK, marker='o', ls='none', ms=4, label='DFT'), Line2D([], [], color=INK2, ls='--', lw=1.2, label='rigid-band estimate')], frameon=False, loc='lower left', borderaxespad=0.2)
    return [dict(metal=r['metal'], DFT_eV=r['DFT_qHP_minus_qTP_eV'], rigid_band_eV=r['rigid_band_qHP_minus_qTP_eV']) for r in RB]


# ================================================================ render
def save(fig, path):
    fig.savefig(f'{path}.pdf', bbox_inches='tight'); fig.savefig(f'{path}.png', bbox_inches='tight'); plt.close(fig)


for name, (fn, size) in PANELS.items():
    fig = plt.figure(figsize=size); R = fn(fig, fig.add_gridspec(1, 1)[0]); save(fig, f'{OUT}/panels/{name}')
    with open(f'{OUT}/data/{name}.csv', 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=list(R[0]), lineterminator='\n'); w.writeheader(); w.writerows(R)


def letter(fig, spec, t, dx=0.0, dy=0.012):
    p = spec.get_position(fig); fig.text(p.x0 + dx, p.y1 + dy, t, fontsize=9, fontweight='bold', va='bottom', ha='left')


get = lambda pre: next(v[0] for k, v in PANELS.items() if k.startswith(pre))
fig = plt.figure(figsize=(W2, 5.35)); g = fig.add_gridspec(2, 1, height_ratios=[3.25, 1.72], hspace=0.13, left=0.02, right=0.99, top=0.95, bottom=0.01)
t, b = g[0].subgridspec(1, 2, wspace=0.06), g[1].subgridspec(1, 2, width_ratios=[1.22, 1], wspace=0.08)
for s, k in ((t[0], 'a'), (t[1], 'b'), (b[0], 'c'), (b[1], 'd')): get('fig1' + k)(fig, s); letter(fig, s, k)
for s, n in ((t[0], 'qHP network'), (t[1], 'qTP network')): fig.text(s.get_position(fig).x0 + 0.025, s.get_position(fig).y1 + 0.013, n, fontsize=7.5, va='bottom')
save(fig, f'{OUT}/combined/fig1_networks_and_filling')
fig = plt.figure(figsize=(W2, 6.4)); g = fig.add_gridspec(3, 1, height_ratios=[2.3, 1.75, 1.75], hspace=0.42, left=0.075, right=0.99, top=0.96, bottom=0.05)
m, b = g[1].subgridspec(1, 2, wspace=0.22), g[2].subgridspec(1, 2, wspace=0.22)
for s, k in ((g[0], 'a'), (m[0], 'b'), (m[1], 'c'), (b[0], 'd'), (b[1], 'e')): get('fig2' + k)(fig, s); letter(fig, s, k, dx=-0.065)
save(fig, f'{OUT}/combined/fig2_binding_and_polymerisation')
print(len(PANELS), 'panels, 2 figures ->', OUT)
