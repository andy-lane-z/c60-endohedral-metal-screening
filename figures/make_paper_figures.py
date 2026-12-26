#!/usr/bin/env python3
"""Main figures of the paper, Figs 1-7 (the numbered figures of the project report are in make_figures.py).

Missing data: a filling without a value in calculations/filling_series_2026-12-25/data/filling_series.csv is drawn as a hatched
"pending" column and fills itself once the value is there; panels without any data yet are empty frames made by frame().

usage (from anywhere):  python3 figures/make_paper_figures.py [figure numbers, e.g. 3 4; default all]

figures/paper/panels/<panel>.pdf/.png, figures/paper/data/<panel>.csv, figures/paper/combined/<figure>.pdf/.png
Colours: isolated cage blue, qHP orange, qTP green, metal purple.  Numbers of Fig. 2 come from figures/data/ (make_figures.py).
"""
import csv, functools, gzip, os, re, sys
import numpy as np
import matplotlib as mpl
import matplotlib.pyplot as plt
import matplotlib.ticker
from matplotlib.collections import LineCollection, PatchCollection
from matplotlib.lines import Line2D
from matplotlib.patches import Circle, FancyBboxPatch, Polygon, Rectangle
from scipy.spatial import ConvexHull

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); C = f'{ROOT}/calculations'; OUT = f'{HERE}/paper'
for sub in ('panels', 'data', 'combined'):
    os.makedirs(f'{OUT}/{sub}', exist_ok=True)
mpl.rcParams.update({
    'font.family': 'sans-serif', 'font.sans-serif': ['Liberation Sans', 'Arial', 'Helvetica', 'DejaVu Sans'],
    'font.size': 7, 'axes.labelsize': 7.5, 'axes.titlesize': 7.5, 'xtick.labelsize': 6.5, 'ytick.labelsize': 6.5,
    'legend.fontsize': 6.5, 'axes.linewidth': 0.8, 'xtick.major.width': 0.8, 'ytick.major.width': 0.8, 'hatch.linewidth': 0.5,
    'xtick.major.size': 2.5, 'ytick.major.size': 2.5, 'axes.spines.top': False, 'axes.spines.right': False,
    'pdf.fonttype': 42, 'ps.fonttype': 42, 'savefig.dpi': 600, 'axes.edgecolor': '#111111',
    'xtick.color': '#111111', 'ytick.color': '#111111', 'axes.labelcolor': '#111111', 'text.color': '#111111'})
W2 = 7.09                      # double column width (in)
INK, INK2, GRID, BAND, GREY = '#111111', '#666666', '#d9d9d9', '#f4f4f4', '#7f7f7f'
HOST = {'iso': ('#257de0', 'o', 'Isolated C$_{60}$'), 'qHP': ('#f47230', 's', 'qHP network'), 'qTP2': ('#00b894', '^', 'qTP network')}
METAL, METAL_L = '#6b3fa0', '#cbb8e3'      # metal atoms; light step of the same hue
CARBON = '#8a8f96'
ALK, AE = ['Li', 'Na', 'K', 'Rb', 'Cs'], ['Be', 'Mg', 'Ca', 'Sr', 'Ba']
TM = ['Sc', 'Ti', 'V', 'Cr', 'Mn', 'Fe', 'Co', 'Ni', 'Cu', 'Zn']; TM4 = ['Y', 'Zr', 'Nb', 'Mo', 'Tc', 'Ru', 'Rh', 'Pd', 'Ag', 'Cd']
ORDER = ALK + AE + TM + TM4
rows_of = lambda p: list(csv.DictReader(open(p)))
PANELS = {}
ONLY = set(sys.argv[1:]) or set('1234567')


def panel(name, size):
    def deco(fn):
        PANELS[name] = (fn, size); return fn
    return deco


def ball(ax, xy, r, col, z):
    """shaded spheres: rings that become lighter towards the upper left"""
    c = np.array(mpl.colors.to_rgb(col))
    ax.add_collection(PatchCollection([Circle(p, r) for p in xy], fc=c * 0.72, ec=c * 0.5, lw=0.25, zorder=z))
    for k, f in enumerate((0.88, 1.0, 0.8, 0.6, 0.35)):
        s, d = (0.88, 0.70, 0.50, 0.32, 0.16)[k], (0.05, 0.13, 0.20, 0.26, 0.31)[k]
        ax.add_collection(PatchCollection([Circle((p[0] - d * r, p[1] + d * r), r * s) for p in xy], fc=c * f if k < 2 else 1 - (1 - c) * f, lw=0, zorder=z + 0.01 * (k + 1)))


def pending(ax, x0, x1, top=1.0, t='pending'):
    """hatched column: this value has not been calculated yet"""
    ax.axvspan(x0, x1, 0, top, facecolor='white', edgecolor='#c4c4c4', hatch='/////', lw=0, zorder=0.5)
    ax.text((x0 + x1) / 2, top / 2, t, transform=ax.get_xaxis_transform(), rotation=90, ha='center', va='center', fontsize=6, color=INK2, zorder=6, bbox=dict(fc='white', ec='none', pad=1.2))


def frame(ax, title, xl, yl, note, at=(0.5, 0.5)):
    """empty axes of a panel that has no data yet"""
    ax.set_xticks([]); ax.set_yticks([]); ax.set_xlabel(xl); ax.set_ylabel(yl); ax.set_title(title, loc='left', fontsize=7)
    ax.add_patch(Rectangle((0, 0), 1, 1, transform=ax.transAxes, facecolor='white', edgecolor='#d4d4d4', hatch='/////', lw=0, zorder=0.5))
    ax.text(*at, 'DATA PENDING\n' + note, transform=ax.transAxes, ha='center', va='center', fontsize=6.5, color=INK2, linespacing=1.5, zorder=6, bbox=dict(fc='white', ec='none', pad=3))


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
    segs = []; centres = []; front = []; y0 = keep[0][0][1]
    for t in im:
        for c, at, b in keep:
            p = c + t; centres.append(p); lo, hi = (-3.6, 3.6)
            if not (xlim[0] - 4 < p[h] < xlim[1] + 4 and ylim[0] - 4 < p[v] < ylim[1] + 4): continue
            P = np.array([[q[h] + t[h], q[v] + t[v], sgn * (q[d] + t[d] - (0 if view == 'top' else y0))] for q in at.values()])
            ax.add_patch(Polygon(P[ConvexHull(P[:, :2]).vertices, :2], fc=col, alpha=0.13, lw=0, zorder=1)); front += [q[:2] for q in P if q[2] > -0.2]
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
    ball(ax, [(s[1][h], s[1][v]) for s in segs if s[2] is None], 1.3, METAL, 4); ball(ax, front, 0.36, CARBON, 6)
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
            lab(1.5 * A, 2.35, '[2+2]'); lab(2.5 * A, 3.15, 'single'); triad(a, c0[0] + 2 * A - 1.5, c0[1] + B_ / 2 + 1.7, 'x', 'y', L=1.4)
        else:
            lab(1.5 * A, 3.7, '[2+2]'); lab(2 * A + 0.6, B_ / 2, '[2+2],\nedge-on', ha='left', linespacing=1.0); triad(a, c0[0] + 1.5 * A - 1.2, c0[1] + 1.5 * B_ - 1.0, 'x', 'y')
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
                            if f: ball(ax, [(x, y)], 1.7, METAL, 4)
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
    for i, (fc, t) in enumerate((('#ececec', f'not bound ({n[0]} metals)'), (METAL_L, f'bound, 1 valence electron ({n[1]})'), (METAL, f'bound, 2 valence electrons ({n[2]})'))):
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
    ax.legend(loc='upper left', bbox_to_anchor=(0.0, 0.93), facecolor='white', edgecolor='none', framealpha=1, handletextpad=0.3)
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
        ax.axhline(0, color=INK, lw=0.6, zorder=1); ax.set_xlabel('$\\Sigma I + E_{\\rm coh}$ (eV)'); ax.set_ylabel('Binding energy (eV)'); ax.set_title(title, loc='left', fontsize=7); ax.margins(y=0.14); ax.yaxis.set_major_locator(mpl.ticker.MultipleLocator(0.5 if legend else 1))
        if legend: ax.legend(frameon=False, loc='lower right', handlelength=2.0, borderaxespad=0.1)
        return [dict(metal=r['metal'], ionisation_cost_eV=u, binding_PBE_D3_eV=v, binding_PBE_eV=w) for r, u, v, w in zip(R, x, a, b)]
    return p


cost('fig2b_ionisation_cost_alkali', 'fig3a_alkali_ionisation_cost', 'Alkali, isolated cage', True)
cost('fig2c_ionisation_cost_alkaline_earth', 'fig3b_alkaline_earth_ionisation_cost', 'Alkaline earth, isolated cage', False)
RB = rows_of(f'{C}/polymerisation_rigid_band_2026-12-25/data/rigid_band.csv')


def sblock(ax):
    ax.axvspan(4.5, 9.6, color=BAND, zorder=0, lw=0); ax.set_xticks(range(10)); ax.set_xticklabels([r['metal'] for r in RB]); ax.set_xlim(-0.6, 9.6); ax.axhline(0, color=INK, lw=0.8, zorder=4)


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


# ================================================================ Fig. 3 electron counting, bands and gaps
T1 = f'{C}/round4_2026-12-14/calculations/transport_stage1'; R7 = f'{C}/round7_2026-12-25/calculations'
FS = rows_of(f'{C}/filling_series_2026-12-25/data/filling_series.csv')
FILLS = (0, 25, 50, 75, 100); GAPX = {0: 0, 25: 1, 50: 2, 75: 3, 100: 4}
MK = {'Ca': 'o', 'Sr': '^', 'Ba': 's'}; NET = {'qHP': 'qHP', 'qTP2': 'qTP'}
val = lambda r, k: float(r[k]) if r[k] else None


def bands(d):
    """k distance, energies (k, band), number of occupied bands, k points, Fermi energy"""
    o = gzip.open(f'{d}/OUTCAR.gz', 'rt', errors='replace').read(); L = gzip.open(f'{d}/EIGENVAL.gz', 'rt').read().split('\n') if os.path.exists(f'{d}/EIGENVAL.gz') else open(f'{d}/EIGENVAL').read().split('\n')
    ne, nk, nb = [int(x) for x in L[5].split()]; k = []; e = []; i = 7
    for _ in range(nk):
        k.append([float(x) for x in L[i].split()[:3]]); e.append([float(L[i + 1 + b].split()[1]) for b in range(nb)]); i += nb + 2
    k = np.array(k); m = re.search(r'direct lattice vectors\s+reciprocal lattice vectors\n((?:.*\n){3})', o); B = np.array([[float(x) for x in re.findall(r'-?\d+\.\d+', l)[3:6]] for l in m.group(1).strip('\n').split('\n')]) * 2 * np.pi
    return np.r_[0, np.cumsum(np.linalg.norm(np.diff(k, axis=0) @ B, axis=1))], np.array(e), ne // 2, k, float(re.findall(r'E-fermi :\s*(-?\d+\.\d+)', o)[-1])


def band_panel(name, d, title, n_transfer, first=False):
    """n_transfer = electrons per cell given by the metals; the bands that take them are purple"""
    @panel(name, (W2 * 0.23, 2.1))
    def p(fig, spec):
        ax = fig.add_subplot(spec); x, e, nocc, k, ef = bands(d); vbm, cbm = e[:, nocc - 1].max(), e[:, nocc].min(); gap = cbm - vbm; y = e - (vbm if gap > 0 else ef); rows = []
        cross = [b for b in range(e.shape[1]) if y[:, b].min() < 0 < y[:, b].max()] if gap <= 0 else []
        got = cross if gap <= 0 else list(range(nocc - n_transfer // 2, nocc))
        for b in range(e.shape[1]):
            if y[:, b].max() < -1.7 or y[:, b].min() > 1.7: continue
            kind = 'metal electrons' if b in got else 'filled' if b < nocc else 'empty'
            ax.plot(x, y[:, b], color=METAL if b in got else INK if b < nocc else '#b0b0b0', lw=1.3 if b in got else 0.7, zorder=4 if b in got else 3)
            rows += [dict(k_dist_invA=round(float(u), 5), band=b + 1, E_eV=round(float(v), 4), kind=kind) for u, v in zip(x, y[:, b])]
        nm = {(0.5, 0.0): 'X', (0.5, 0.5): 'U', (0.0, 0.5): 'Y', (0.0, 0.0): 'Γ'}; tk = [0] + [i for i in range(1, len(k)) if np.allclose(k[i], k[i - 1]) or i == len(k) - 1]
        for i in tk[1:-1]: ax.axvline(x[i], color=GRID, lw=0.6, zorder=1)
        ax.set_xticks([x[i] for i in tk]); ax.set_xticklabels([nm[tuple(np.round(k[i][:2], 3))] for i in tk]); ax.set_xlim(0, x[-1]); ax.set_ylim(-1.6, 1.6); ax.axhline(0, color=INK2, lw=0.6, ls=':', zorder=2)
        for s in ('top', 'right'): ax.spines[s].set_visible(True)
        ax.set_yticks([-1, 0, 1]); ax.set_title(title, loc='left', fontsize=7)
        ax.set_ylabel('$E - E_{\\rm VBM}$ (eV)' if gap > 0 else '$E - E_{\\rm F}$ (eV)', labelpad=1)
        ax.set_title(f'{gap:.2f} eV' if gap > 0 else 'metal', loc='right', fontsize=7, color=INK2)
        return rows
    return p


band_panel('fig3a_bands_qHP_0pct', f'{T1}/qHP_pristine/2_bands', 'qHP, 0 %', 0)
band_panel('fig3b_bands_Ca_qHP_50pct', f'{R7}/stage4/Ca_qHP_50pct_bands', 'Ca@qHP, 50 %', 2)
band_panel('fig3c_bands_Ca_qHP_100pct', f'{T1}/Ca_qHP/2_bands', 'Ca@qHP, 100 %', 4)
band_panel('fig3d_bands_Na_qHP_100pct', f'{T1}/Na_qHP/2_bands', 'Na@qHP, 100 %', 2)
band_panel('fig3e_bands_qTP_0pct', f'{T1}/qTP2_pristine/2_bands', 'qTP, 0 %', 0)
band_panel('fig3f_bands_Ca_qTP_100pct', f'{R7}/electronic/A_qTP2_Ca_full_filling/2_bands', 'Ca@qTP, 100 %', 2)


def by_filling(ax, host, key, top):
    """draw key(row) -> (low, high) for every metal of one network; hatch the fillings without any value"""
    rows = [r for r in FS if r['network'] == host]
    for q in FILLS:
        if not any(key(r) for r in rows if int(r['filling_pct']) == q): pending(ax, GAPX[q] - .42, GAPX[q] + .42, top)
    ax.set_xticks(range(5)); ax.set_xticklabels(FILLS); ax.set_xlim(-0.5, 4.6); ax.set_xlabel('Filled cages (%)'); return rows


def gap_panel(name, host):
    @panel(name, (W2 * 0.24, 2.1))
    def p(fig, spec):
        ax = fig.add_subplot(spec); g = lambda r: val(r, 'gap_HSE_eV'); rows = by_filling(ax, host, g, 0.62); col = HOST[host][0]; zero = next(r for r in rows if r['metal'] == 'none'); out = []
        for m, mk in MK.items():
            s = [(GAPX[int(r['filling_pct'])] + ('Ca Sr Ba'.split().index(m) - 1) * 0.22, g(r)) for r in rows if r['metal'] == m and g(r) is not None]
            ax.scatter(*zip(*s), s=22, marker=mk, color=col, edgecolor='white', linewidth=0.5, zorder=5, label=m)
            out += [dict(network=host, metal=r['metal'], filling_pct=r['filling_pct'], gap_HSE_eV=g(r) if g(r) is not None else 'pending') for r in rows if r['metal'] == m]
        ax.scatter([0], [g(zero)], s=22, marker='D', color=GREY, edgecolor='white', linewidth=0.5, zorder=5, label='no metal')
        ax.axhline(0.2, color=INK2, lw=0.8, ls='--', zorder=2); ax.text(-0.45, 0.17, '0.2 eV', fontsize=6, color=INK2, va='top'); ax.set_ylim(0, 1.7); ax.yaxis.set_major_locator(mpl.ticker.MultipleLocator(0.5)); ax.set_ylabel('HSE06 gap (eV)', labelpad=2); ax.set_title(NET[host], loc='left', fontsize=7)
        if host == 'qHP': ax.legend(frameon=False, loc='upper right', handletextpad=0.1, borderaxespad=0, labelspacing=0.3)
        return [dict(network=host, metal='none', filling_pct=0, gap_HSE_eV=g(zero))] + out
    return p


gap_panel('fig3g_gap_vs_filling_qHP', 'qHP'); gap_panel('fig3h_gap_vs_filling_qTP', 'qTP2')

# ================================================================ Fig. 4 power factor and relaxation time
light = lambda c, f=0.5: tuple(1 - (1 - np.array(mpl.colors.to_rgb(c))) * f)


def density_panel(name, car, title, xl, series):
    """300 K, tau = 1e-14 s, HSE gap by a rigid shift; c = component of the tensor"""
    @panel(name, (W2 * 0.45, 2.1))
    def p(fig, spec):
        ax = fig.add_subplot(spec); out = []
        for key, lab, col, ls, c in series:
            R = csv.DictReader(gzip.open(f'{C}/transport_screening_2026-12-25/btp2/btp2_{key}_rigid.csv.gz', 'rt'))
            s = sorted((abs(float(r['n2D_cm2'])), float(r[f'PF_teff_{c}_per_tau']) * 1e-14 * 1e4) for r in R if float(r['T']) == 300 and (float(r['n2D_cm2']) > 0) == (car == 'n') and 1e11 <= abs(float(r['n2D_cm2'])) <= 1e14)
            ax.plot(*zip(*s), color=col, ls=ls, lw=1.4, label=lab, zorder=3); out += [dict(system=key, direction=c[0], n2D_cm2=u, PF_uW_cmK2=v) for u, v in s]
        ax.set_xscale('log'); ax.set_xlim(1e12, 1e14); ax.set_ylim(0, 38); ax.set_xlabel(xl); ax.set_ylabel(PFLAB); ax.set_title(title, loc='left', fontsize=7); ax.legend(frameon=False, loc='upper left', handlelength=1.8)
        return out
    return p


PFLAB = 'PF (μW cm$^{-1}$ K$^{-2}$)'; oH, oT = HOST['qHP'][0], HOST['qTP2'][0]
density_panel('fig4a_pf_vs_density_qHP_n', 'n', 'qHP, n type', 'Electron density (cm$^{-2}$)', [('qHP_pristine', '0 %, $x$', GREY, '-', 'xx'), ('Ba_qHP_50pct', 'Ba, 50 %, $x$', light(oH, 0.6), '--', 'xx'), ('Ba_qHP', 'Ba, 100 %, $x$', oH, '-', 'xx')])
density_panel('fig4b_pf_vs_density_qTP_p', 'p', 'qTP, p type', 'Hole density (cm$^{-2}$)', [('qTP2_pristine', '0 %, $x$', GREY, '-', 'xx'), ('qTP2_pristine', '0 %, $y$', GREY, ':', 'yy'), ('Ca_qTP2', 'Ca, 100 %, $y$', light(oT, 0.6), '--', 'yy'), ('Sr_qTP2', 'Sr, 100 %, $y$', oT, '-', 'yy')])


def pf_panel(name, host):
    @panel(name, (W2 * 0.45, 2.1))
    def p(fig, spec):
        ax = fig.add_subplot(spec); col = HOST[host][0]; out = []
        rows = by_filling(ax, host, lambda r: val(r, 'PF_n_300K_min'), 0.76)
        for r in rows:
            ms = ['Ca', 'Sr', 'Ba']; off = 0 if r['metal'] == 'none' else (ms.index(r['metal']) - 1) * 0.13
            for car, sg in (('n', -1), ('p', 1)):
                a, b = val(r, f'PF_{car}_300K_min'), val(r, f'PF_{car}_300K_max')
                if a is not None:
                    x = GAPX[int(r['filling_pct'])] + sg * 0.21 + off; ec = GREY if r['metal'] == 'none' else col
                    ax.plot([x, x], [a, b], color=ec, lw=1.2, zorder=3, solid_capstyle='butt'); ax.scatter([x], [(a + b) / 2], s=20, marker=MK.get(r['metal'], 'D'), facecolor=ec if car == 'n' else 'white', edgecolor='white' if car == 'n' else ec, linewidth=0.5 if car == 'n' else 0.9, zorder=5, clip_on=False)
                out.append(dict(network=host, metal=r['metal'], filling_pct=r['filling_pct'], carrier=car, direction=r[f'{car}_direction'], PF_min=a if a is not None else 'pending', PF_max=b if a is not None else 'pending'))
        ax.set_ylim(0, 34); ax.set_ylabel(PFLAB); ax.set_title(f'{NET[host]}, best density of each structure', loc='left', fontsize=7)
        if host == 'qHP':
            h = [Line2D([], [], ls='none', marker=m, ms=4.2, color=c, mec='white', mew=0.5, label=l) for m, c, l in (('D', GREY, 'no metal'), ('o', col, 'Ca'), ('^', col, 'Sr'), ('s', col, 'Ba'))]
            a = ax.legend(handles=h, facecolor='white', edgecolor='none', framealpha=1, ncol=4, loc='upper left', columnspacing=0.9, handletextpad=0.1, borderaxespad=0.1); a.set_zorder(9)
            h = [Line2D([], [], ls='none', marker='o', ms=4.2, mfc=f, mec=INK2, mew=0.8, label=l) for f, l in ((INK2, 'n type'), ('white', 'p type'))]; ax.add_artist(a)
            ax.legend(handles=h, facecolor='white', edgecolor='none', framealpha=1, ncol=2, loc='upper left', bbox_to_anchor=(0, 0.91), columnspacing=0.9, handletextpad=0.1, borderaxespad=0.1).set_zorder(9)
        return out
    return p


pf_panel('fig4c_pf_by_filling_qHP', 'qHP'); pf_panel('fig4d_pf_by_filling_qTP', 'qTP2')
DP = {(r['system'], r['hse_treatment'], r['T_K'], r['carrier'], r['direction']): r for r in rows_of(f'{C}/transport_dpt_2026-12-25/data/dpt_summary.csv')}
PS = {(r['system'], r['hse_treatment'], r['T_K'], r['carrier'], r['direction'][0]): r for r in rows_of(f'{C}/transport_screening_2026-12-25/data/power_factor_summary.csv')}
TAU_ROWS = [('qHP_pristine', 'n', 'x', 'qHP 0 %, n'), ('Ca_qHP', 'n', 'x', 'Ca@qHP 100 %, n'), ('Ba_qHP', 'n', 'x', 'Ba@qHP 100 %, n'), ('Ba_qHP_50pct', 'n', 'x', 'Ba@qHP 50 %, n'), ('qHP_pristine', 'p', 'y', 'qHP 0 %, p'),
            ('qTP2_pristine', 'n', 'y', 'qTP 0 %, n'), ('Ca_qTP2', 'n', 'x', 'Ca@qTP 100 %, n'), ('Sr_qTP2', 'n', 'x', 'Sr@qTP 100 %, n'), ('qTP2_pristine', 'p', 'x', 'qTP 0 %, p'), ('Ca_qTP2', 'p', 'y', 'Ca@qTP 100 %, p'), ('Sr_qTP2', 'p', 'y', 'Sr@qTP 100 %, p')]
colour = lambda s: HOST['qTP2'][0] if 'qTP' in s else HOST['qHP'][0]


def rowaxis(ax, labels):
    ax.set_yticks(range(len(TAU_ROWS))); ax.set_yticklabels([r[3] for r in TAU_ROWS] if labels else []); ax.set_ylim(len(TAU_ROWS) - 0.4, -0.6)


def rowpending(ax, i, x0, x1, tr, log=False):
    ax.add_patch(Rectangle((x0, i - 0.32), x1 - x0, 0.64, transform=tr, facecolor='white', edgecolor='#c4c4c4', hatch='/////', lw=0, zorder=1)); ax.text((x0 * x1) ** 0.5 if log else (x0 + x1) / 2, i, 'pending', transform=tr, ha='center', va='center', fontsize=6, color=INK2, zorder=6, bbox=dict(fc='white', ec='none', pad=0.8))


@panel('fig4e_deformation_potential', (W2 * 0.45, 2.6))
def p4e(fig, spec):
    ax = fig.add_subplot(spec); out = []
    for i, (s, c, d, lab) in enumerate(TAU_ROWS):
        r = DP.get((s, 'rigid', '300', c, d)); e = float(r['E1_eff_eV']) if r else None
        if r: ax.barh(i, e, height=0.62, color=colour(s), lw=0, zorder=3); ax.text(e + 0.06, i, f'{e:.2f}', va='center', fontsize=6.5)
        else: rowpending(ax, i, 0, 1.5, ax.transData)
        o = DP.get((s, 'rigid', '300', c, 'y' if d == 'x' else 'x')); out.append(dict(structure=lab.replace(' %', 'pct'), direction=d, E1_all_phonon_directions_eV=e if r else 'pending', E1_along_transport_eV=float(r['E1_eV']) if r else 'pending', E1_perpendicular_eV=float(o['E1_eV']) if o else 'pending'))
    rowaxis(ax, True); ax.set_xlim(0, 4.2); ax.set_xlabel('Effective $E_1$ (eV)'); ax.set_title('Deformation potential, all phonon directions', loc='left', fontsize=7); return out


@panel('fig4f_pf_two_relaxation_times', (W2 * 0.45, 2.6))
def p4f(fig, spec):
    ax = fig.add_subplot(spec); out = []
    for i, (s, c, d, lab) in enumerate(TAU_ROWS):
        f = sorted(float(PS[s, h, '300', c, d]['PF_uW_cmK2_tau1e_14']) for h in ('rigid', 'hsek')); col = colour(s); y = np.sqrt(f[0] * f[1])
        D = [DP.get((s, h, '300', c, d)) for h in ('rigid', 'hsek')]; q = sorted(float(r['PF_uW_cmK2']) for r in D) if all(D) else None
        if q: z = np.sqrt(q[0] * q[1]); ax.plot([y, z], [i, i], color=light(col, 0.6), lw=1.6, zorder=2); ax.scatter([z], [i], s=26, color=col, edgecolor='white', linewidth=0.5, zorder=5)
        else: rowpending(ax, i, 60, 3000, ax.transData, True)
        ax.scatter([y], [i], s=22, facecolor='white', edgecolor=col, linewidth=1.0, zorder=5)
        out.append(dict(structure=lab.replace(' %', 'pct'), direction=d, PF_fixed_tau_min=f[0], PF_fixed_tau_max=f[1], PF_DPT_min=q[0] if q else 'pending', PF_DPT_max=q[1] if q else 'pending'))
    ax.set_xscale('log'); ax.set_xlim(6, 5000); rowaxis(ax, False); ax.set_xlabel(PFLAB); ax.set_title('PF for two relaxation times', loc='left', fontsize=7)
    ax.legend(handles=[Line2D([], [], ls='none', marker='o', ms=4.2, mfc='white', mec=INK2, label='$\\tau$ = 10$^{-14}$ s'), Line2D([], [], ls='none', marker='o', ms=4.6, color=INK2, mec='white', mew=0.5, label='$\\tau$ from DPT')], frameon=False, ncol=2, loc='lower right', bbox_to_anchor=(1.01, 1.005), borderaxespad=0, handletextpad=0.1, columnspacing=0.9)
    return out


# ================================================================ Fig. 5 metal vibrations and phonons
@panel('fig5a_metal_frequencies', (W2 * 0.3, 2.3))
def p5a(fig, spec):
    ax = fig.add_subplot(spec); R = rows_of(f'{HERE}/data/fig9_metal_modes.csv'); so = ['Ca', 'Sr', 'Ba', 'Na', 'Cs']
    for i, m in enumerate(so):
        y = [float(r['freq_THz']) for r in R if r['system'] == f'{m}@qHP']
        ax.plot([i - 0.13] * 2, [min(y), max(y)], color=METAL_L, lw=1.3, zorder=2); ax.scatter([i - 0.13] * len(y), y, s=18, facecolor='white', edgecolor=METAL, linewidth=0.9, zorder=3)
        z = [float(r['freq_THz']) for r in R if r['system'] == f'{m}@qTP2']
        if z:
            ax.plot([i + 0.13] * 2, [min(z), max(z)], color=METAL_L, lw=1.3, zorder=2); ax.scatter([i + 0.13] * len(z), z, s=20, color=METAL, edgecolor='white', linewidth=0.4, zorder=4)
    ax.set_xticks(range(5)); ax.set_xticklabels(so); ax.set_xlim(-0.5, 4.5); ax.set_ylim(0, 9); ax.set_ylabel('Frequency (THz)'); ax.set_title('Metal modes, cage fixed', loc='left', fontsize=7)
    ax.legend(handles=[Line2D([], [], ls='none', marker='o', ms=3.2, mfc='white', mec=METAL, label='qHP'), Line2D([], [], ls='none', marker='o', ms=3.4, color=METAL, label='qTP')], frameon=False, ncol=2, loc='upper right', bbox_to_anchor=(1.01, 0.98), handletextpad=0.1, columnspacing=0.8)
    return [dict(metal=r['system'].split('@')[0], host=r['host'], freq_THz=r['freq_THz'], metal_offset_A=r['metal_offset_A']) for r in R]


def empty(name, title, xl, yl, note):
    @panel(name, (W2 * 0.3, 2.2))
    def p(fig, spec):
        frame(fig.add_subplot(spec), title, xl, yl, note); return []


empty('fig5b_phonon_dispersion_no_metal', 'No metal', 'Wave vector', 'Frequency (THz)', 'full phonons')
empty('fig5c_phonon_dispersion_filled', 'Best filled structure', 'Wave vector', 'Frequency (THz)', 'metal weight\nas marker size')
empty('fig5d_phonon_dos', 'Projected DOS', 'DOS', 'Frequency (THz)', 'C and metal')
# ================================================================ Fig. 6 lattice thermal conductivity
KL = '$\\kappa_{\\rm L}$ (W m$^{-1}$ K$^{-1}$)'
empty('fig6a_kappa_vs_T', '$\\kappa_{\\rm L}$ against temperature', 'Temperature (K)', KL, 'each filling, $x$ and $y$')
empty('fig6b_kappa_vs_filling', '$\\kappa_{\\rm L}$ against filling, 300 K', 'Filled cages (%)', KL, '0, 25, 50, 75, 100 %')
empty('fig6c_kappa_spectral', 'Contribution by frequency', 'Frequency (THz)', 'Cumulative $\\kappa_{\\rm L}$', 'with and without metal')
empty('fig6d_phonon_lifetime', 'Phonon lifetime', 'Frequency (THz)', 'Lifetime (ps)', 'with and without metal')


# ================================================================ Fig. 7 ZT
@panel('fig7a_zt_vs_kappa', (W2 * 0.33, 2.3))
def p7a(fig, spec):
    ax = fig.add_subplot(spec); Z = rows_of(f'{C}/transport_screening_2026-12-25/data/zt_vs_kappaL.csv'); ks = [1, 3, 5, 10, 30, 100]; out = []
    for s, c, d, lab, col, mk, ls in (('Sr_qTP2', 'p', 'yy', 'Sr@qTP 100 %, p', oT, '^', '-'), ('qTP2_pristine', 'p', 'xx', 'qTP 0 %, p', oT, '^', '--'), ('Ba_qHP', 'n', 'xx', 'Ba@qHP 100 %, n', oH, 's', '-'), ('qHP_pristine', 'p', 'yy', 'qHP 0 %, p', oH, 's', '--')):
        v = np.array([[float(r[f'ZT_kappaL_{k}']) for k in ks] for h in ('rigid', 'hsek') for r in Z if (r['system'], r['hse_treatment'], r['T_K'], r['carrier'], r['direction']) == (s, h, '700', c, d)]); m = v.mean(0)
        ax.plot(ks, m, color=col, ls=ls, lw=1.2, marker=mk, ms=4.2, mfc=col if ls == '-' else 'white', mec='white' if ls == '-' else col, mew=0.5 if ls == '-' else 0.9, label=lab, zorder=4 if ls == '-' else 3)
        out += [dict(structure=lab.replace(' %', 'pct'), T_K=700, kappa_L_W_mK=k, ZT_min=a, ZT_max=b) for k, a, b in zip(ks, v.min(0), v.max(0))]
    ax.set_xscale('log'); ax.set_yscale('log'); ax.set_ylim(0.008, 3); ax.set_xlabel(KL); ax.set_ylabel('$ZT$ at 700 K'); ax.set_title('$ZT$ for an assumed $\\kappa_{\\rm L}$', loc='left', fontsize=7)
    ax.xaxis.set_major_formatter(mpl.ticker.FormatStrFormatter('%g')); ax.yaxis.set_major_formatter(mpl.ticker.FormatStrFormatter('%g')); ax.legend(frameon=False, loc='lower left', borderaxespad=0.1, handlelength=2.2, labelspacing=0.3, fontsize=6)
    return out


empty('fig7b_zt_vs_T', '$ZT$ against temperature', 'Temperature (K)', '$ZT$', 'needs $\\kappa_{\\rm L}$')


@panel('fig7c_decoupling_map', (W2 * 0.33, 2.3))
def p7c(fig, spec):
    ax = fig.add_subplot(spec); frame(ax, 'Filled against empty network', '$\\kappa_{\\rm L}$ / $\\kappa_{\\rm L}$(0 %)', 'PF / PF(0 %)', 'needs $\\kappa_{\\rm L}$', (0.7, 0.34)); ax.set_xlim(0, 1.5); ax.set_ylim(0, 1.5)
    ax.plot([0, 1.5], [0, 1.5], color=INK2, lw=0.8, ls='--', zorder=2); ax.scatter([1], [1], s=22, marker='D', color=GREY, edgecolor='white', linewidth=0.5, zorder=5); k = dict(fontsize=6.5, zorder=6, bbox=dict(fc='white', ec='none', pad=1))
    ax.text(1.06, 0.92, 'no metal', va='top', **k); ax.text(0.08, 1.4, 'filling helps', va='top', **k); ax.text(1.44, 0.1, 'filling hurts', ha='right', **k); ax.set_xticks([0, 1]); ax.set_yticks([0, 1]); return []


# ================================================================ render
def save(fig, path):
    fig.savefig(f'{path}.pdf', bbox_inches='tight'); fig.savefig(f'{path}.png', bbox_inches='tight'); plt.close(fig)


for name, (fn, size) in PANELS.items():
    if name[3] not in ONLY: continue
    fig = plt.figure(figsize=size); R = fn(fig, fig.add_gridspec(1, 1)[0]); save(fig, f'{OUT}/panels/{name}')
    if R:                                                                                  # empty frames have no data yet
        with open(f'{OUT}/data/{name}.csv', 'w', newline='') as fh:
            w = csv.DictWriter(fh, fieldnames=list(R[0]), lineterminator='\n'); w.writeheader(); w.writerows(R)


def letter(fig, spec, t, dx=0.0, dy=0.012):
    p = spec.get_position(fig); fig.text(p.x0 + dx, p.y1 + dy, t, fontsize=9, fontweight='bold', va='bottom', ha='left')


get = lambda pre: next(v[0] for k, v in PANELS.items() if k.startswith(pre))
if '1' in ONLY:
    fig = plt.figure(figsize=(W2, 5.6)); g = fig.add_gridspec(2, 1, height_ratios=[3.25, 1.72], hspace=0.2, left=0.02, right=0.99, top=0.95, bottom=0.01)
    t, b = g[0].subgridspec(1, 2, wspace=0.06), g[1].subgridspec(1, 2, width_ratios=[1.22, 1], wspace=0.08)
    for s, k in ((t[0], 'a'), (t[1], 'b'), (b[0], 'c'), (b[1], 'd')): get('fig1' + k)(fig, s); letter(fig, s, k)
    for s, n in ((t[0], 'qHP network'), (t[1], 'qTP network')): fig.text(s.get_position(fig).x0 + 0.025, s.get_position(fig).y1 + 0.013, n, fontsize=7.5, va='bottom')
    a = fig.add_axes([0.02, g[0].get_position(fig).y0 - 0.045, 0.97, 0.034]); a.set_xlim(0, 0.97 * W2); a.set_ylim(0, 0.034 * 5.6); a.axis('off'); y = 0.095
    for x, r, c, n in ((1.6, 0.07, METAL, 'Sr'), (2.2, 0.045, CARBON, 'C')): ball(a, [(x, y)], r, c, 3); a.text(x + 0.13, y, n, va='center', fontsize=6.5)
    for x, c, n in ((2.8, oH, 'bond between cages, qHP'), (4.5, oT, 'bond between cages, qTP')): a.plot([x, x + 0.2], [y, y], color=c, lw=1.8, solid_capstyle='butt'); a.text(x + 0.28, y, n, va='center', fontsize=6.5)
    save(fig, f'{OUT}/combined/fig1_networks_and_filling')
if '2' in ONLY:
    fig = plt.figure(figsize=(W2, 6.4)); g = fig.add_gridspec(3, 1, height_ratios=[2.3, 1.75, 1.75], hspace=0.42, left=0.075, right=0.99, top=0.96, bottom=0.05)
    m, b = g[1].subgridspec(1, 2, wspace=0.22), g[2].subgridspec(1, 2, wspace=0.22)
    for s, k in ((g[0], 'a'), (m[0], 'b'), (m[1], 'c'), (b[0], 'd'), (b[1], 'e')): get('fig2' + k)(fig, s); letter(fig, s, k, dx=-0.065)
    save(fig, f'{OUT}/combined/fig2_binding_and_polymerisation')


def compose(name, h, rows, letters, dx=-0.065, **kw):
    """rows = [(height ratio, [width ratios], wspace)]; letters = panel prefixes in reading order"""
    if name[3] not in ONLY: return
    fig = plt.figure(figsize=(W2, h)); g = fig.add_gridspec(len(rows), 1, height_ratios=[r[0] for r in rows], **(dict(left=0.075, right=0.99) | kw)); it = iter(letters)
    for i, (_, w, ws) in enumerate(rows):
        for s in g[i].subgridspec(1, len(w), width_ratios=w, wspace=ws): k = next(it); get(k)(fig, s); letter(fig, s, k[-1], dx=dx, dy=0.022 * 4 / h)
    save(fig, f'{OUT}/combined/{name}')


compose('fig3_electron_counting_and_gaps', 4.3, [(1, [1] * 4, 0.36), (1, [1] * 4, 0.36)], ['fig3' + c for c in 'abcdefgh'], dx=-0.05, hspace=0.42, top=0.94, bottom=0.09)
compose('fig4_power_factor', 6.6, [(1, [1, 1], 0.2), (1, [1, 1], 0.2), (1.15, [1, 1.25], 0.06)], ['fig4' + c for c in 'abcdef'], dx=-0.05, hspace=0.46, left=0.13, top=0.96, bottom=0.06)
compose('fig5_metal_vibrations_and_phonons', 2.3, [(1, [1.25, 1.1, 1.1, 0.7], 0.3)], ['fig5' + c for c in 'abcd'], dx=-0.045, top=0.88, bottom=0.14)
compose('fig6_lattice_thermal_conductivity', 2.3, [(1, [1] * 4, 0.24)], ['fig6' + c for c in 'abcd'], dx=-0.03, left=0.05, top=0.88, bottom=0.14)
compose('fig7_zt_and_map', 2.5, [(1, [1.25, 1, 1], 0.3)], ['fig7' + c for c in 'abc'], dx=-0.05, top=0.89, bottom=0.14)
print('figures', *sorted(ONLY), '->', OUT)
