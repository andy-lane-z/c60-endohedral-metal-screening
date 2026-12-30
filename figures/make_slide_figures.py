#!/usr/bin/env python3
"""Group figures for slides: every panel is a figure of its own, drawn at the size it has on a 13.33 x 7.5 in slide.

    python3 figures/make_slide_figures.py [fig03 fig11 ...]        default: all

figures/slides/<figure>/<letter>_<panel>.pdf/.png   one panel, complete with its own axis labels and legend, without the letter
figures/slides/<figure>.pdf/.png                    the group figure, put together from the panels, with the letters
figures/slides/data/<figure>_<letter>.csv           the numbers of the panel
figures/slides/layout.json                          place and size of every panel, read by make_slides.js

Where a panel is the same as in the paper, the code of make_paper_figures.py / make_si_figures.py / make_report_figures.py draws
it: these scripts put their panels on a Sheet, and here the Sheet gives every panel its own figure.
"""
import contextlib, csv, io, json, os, sys
WANT, sys.argv = sys.argv[1:], sys.argv[:1]
import numpy as np
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.ticker import ScalarFormatter
from PIL import Image
import make_paper_figures as MP, make_si_figures as MS, make_report_figures as MR
from paper_style import *
from make_paper_figures import ALK, AE, TM, TM4, BIND, PFL, E, num

SL = f'{HERE}/slides'; K = 1.75                       # drawn at the letter sizes of the paper, shown 1.75 times larger: 7 pt -> 12 pt
GAP = 0.08                                            # inches on the slide between panels
SPEC, LAYOUT, NOW = {}, {}, {}                        # SPEC[sheet, panel] = where a panel of the old scripts goes and what is changed


class Alone:
    """one panel on a figure of its own; margins l, r, t, b in inches of the paper"""
    def __init__(self, w, h, l=0.47, r=0.07, t=0.24, b=0.36): self.W, self.H = w / K, h / K; self.fig = plt.figure(figsize=(self.W, self.H)); self.m = (l, r, t, b)

    def ax(self, *at):
        l, r, t, b = self.m; x, y, w, h = at or (l, t, self.W - l - r, self.H - t - b); return self.fig.add_axes([x / self.W, 1 - (y + h) / self.H, w / self.W, h / self.H])

    def write(self, fid, tag, name, rows):
        r = self.fig.canvas.get_renderer(); q = self.fig.get_tightbbox(r)
        if q.x0 < -0.005 or q.y0 < -0.005 or q.x1 > self.W + 0.005 or q.y1 > self.H + 0.005: print(f'   !! {fid} {tag}: drawn outside its panel by', [round(v, 2) for v in (-q.x0, q.x1 - self.W, -q.y0, q.y1 - self.H)], '(left, right, bottom, top; in)')
        os.makedirs(f'{SL}/{fid}', exist_ok=True); os.makedirs(f'{SL}/data', exist_ok=True)
        self.fig.savefig(f'{SL}/{fid}/{tag}_{name}.pdf'); self.fig.savefig(f'{SL}/{fid}/{tag}_{name}.png', dpi=300 * K)
        if rows:
            with open(f'{SL}/data/{fid}_{tag}.csv', 'w', newline='') as fh: w = csv.DictWriter(fh, fieldnames=list(rows[0]), lineterminator='\n'); w.writeheader(); w.writerows(rows)
        plt.close(self.fig)


class Split:
    """takes the place of paper_style.Sheet: a panel that is listed in SPEC is drawn alone, everything else is thrown away"""
    def __init__(self, name, height, width=7.0, folder=None): self.name, self.w, self.h, self.scrap, self.now, self.parts = name, width, height, plt.figure(figsize=(width, height)), None, {}; self.fig = self.scrap

    def ax(self, x, y, w, h, **k):
        if self.now is None: return self.scrap.add_axes([x / self.w, 1 - (y + h) / self.h, w / self.w, h / self.h], **k)
        self.axes.append(self.now.ax()); return self.axes[-1]

    def text(self, x, y, s, **k): self.now is not None and self.words.append(s); return self.scrap.text(0, 0, s)
    def tag(self, *a): pass
    def bar(self, *a, **k): pass
    def save(self): plt.close(self.scrap)

    @contextlib.contextmanager
    def panel(self, name, rows=None):
        q = SPEC.get((self.name, name)); rows = []; self.axes, self.words = [], []
        if q is None or q['fid'] not in NOW: yield rows; return
        self.now = Alone(q['w'], q['h'], **q.get('m', {})); yield rows
        q.get('do', lambda a, s: None)(self.axes[0], self); self.now.write(q['fid'], q['tag'], q['name'], rows); self.now = None


MP.Sheet = MS.Sheet = MR.Sheet = Split


def group(fid, rows, x0=0.0):
    """rows = [(height, [(tag, name, width, source, extra), ...]), ...]; source = (sheet, panel) of an old script or a function that draws the panel"""
    y = 0.0; L = []; own = []
    for h, ps in rows:
        x = x0
        for tag, name, w, src, *more in ps:
            L.append(dict(tag=tag, name=name, x=round(x, 3), y=round(y, 3), w=w, h=h)); q = dict(fid=fid, tag=tag, name=name, w=w, h=h) | (more[0] if more else {})
            if callable(src): own.append((q, src))
            else: SPEC[src] = q
            x += w + GAP
        y += h + GAP
    LAYOUT[fid] = dict(w=round(max(p['x'] + p['w'] for p in L), 3), h=round(y - GAP, 3), panels=L); OWN[fid] = own


OWN = {}
key = lambda c=TXT, m='o', f=1, s=4.3, t='': Line2D([], [], ls='none', marker=m, ms=s, mfc=c if f else 'white', mec=c, mew=0.8, label=t)
under = lambda a, hs, n, dy=0.36, **k: a.legend(handles=hs, ncol=n, loc='upper center', bbox_to_anchor=(0.5, 0), bbox_transform=a.transAxes + mpl.transforms.ScaledTranslation(0, -dy, a.figure.dpi_scale_trans), borderaxespad=0, **({'handletextpad': 0.3, 'columnspacing': 1.0, 'handlelength': 1.0} | k))
def ylab(t, ticks=False):
    def f(a, s):
        a.set_ylabel(t)
        if ticks: a.tick_params(labelleft=True); a.yaxis.set_major_formatter(ScalarFormatter())
    return f
EV = ylab('Energy (eV)', True)
def say(a, start, new=None, xy=None, **k):
    for t in [t for t in a.texts if t.get_text().startswith(start)]:
        new is not None and t.set_text(new); xy and t.set_position(xy); t.set(**k)


# ---------------------------------------------------------------- pictures drawn by VESTA
def trimmed(path):
    im = Image.open(path).convert('RGB'); a = np.asarray(im).min(2) < 250; i, j = np.where(a.any(1))[0], np.where(a.any(0))[0]; return im.crop((j[0], i[0], j[-1] + 1, i[-1] + 1))


def show(P, img, x, y, w, h):
    a = P.ax(x, y, w, h); im = trimmed(f'{OUT}/vesta/{img}.png'); k = min(1, max(w * 525 / im.width, h * 525 / im.height)); a.imshow(np.asarray(im.resize((int(im.width * k), int(im.height * k)), Image.LANCZOS)), interpolation='none'); a.axis('off'); return a


def net_picture(img, head, foot):
    def f(P, out):
        P.fig.text(0.5, 1 - 0.11 / P.H, head, ha='center', va='center', fontsize=7.5, fontweight='bold'); P.fig.text(0.5, 0.09 / P.H, foot, ha='center', va='center', fontsize=6.5, color=TXT); show(P, img, 0.40, 0.25, P.W - 0.50, P.H - 0.47)
        b = P.ax(0.02, P.H - 0.85, 0.55, 0.62); b.axis('off'); b.set_xlim(0, 0.55); b.set_ylim(0, 0.62)
        for dx, dy, t, ha, va in ((0.25, 0, 'x', 'left', 'center'), (0, 0.25, 'y', 'center', 'bottom')): b.annotate('', (0.06 + dx, 0.06 + dy), (0.06, 0.06), arrowprops=dict(arrowstyle='-|>,head_width=0.13,head_length=0.28', color=INK, lw=0.8, shrinkA=0, shrinkB=0)); b.text(0.06 + dx * 1.18, 0.06 + dy * 1.2, t, style='italic', ha=ha, va=va, fontsize=7)
    return f


def pattern(net, q, done):
    def f(P, out): P.fig.text(0.5, 1 - 0.10 / P.H, f'{net}, {q}%', ha='center', va='center', fontsize=7.5, fontweight='bold'); P.fig.text(0.5, 0.08 / P.H, done or 'starting structure, pending', ha='center', va='center', fontsize=6.3, color=DEEP if done else TXT, style='normal' if done else 'italic'); show(P, f'pattern_{net}_{q}', 0.05, 0.22, P.W - 0.10, P.H - 0.40)
    return f


# ---------------------------------------------------------------- which metals stay
def binding_map(P, out):
    a = P.ax(0.03, 0.24, P.W - 0.06, P.H - 0.27); a.set_xlim(0, 12); a.set_ylim(5, 0); a.axis('off'); a.set_title('Binding energy in the best host (eV per metal atom)')
    pos = {m: (0, i) for i, m in enumerate(ALK)} | {m: (1, i) for i, m in enumerate(AE)} | {m: (2 + i, 2) for i, m in enumerate(TM)} | {m: (2 + i, 3) for i, m in enumerate(TM4)}
    for m, (x, y) in pos.items():
        e, h = min((v, k) for k, v in BIND[m].items()); ok = e < 0; c = COL[m] if ok else '#e6e9ec'; tc = 'white' if ok and m != 'Li' else INK; open_ = m == 'Sc' and 'qHP' not in BIND[m]
        a.add_patch(plt.Rectangle((x + 0.04, y + 0.04), 0.92, 0.92, fc='white' if open_ else tint(c, 0.45) if m == 'Li' else c, ec=MID if open_ else 'none', lw=0.8 if open_ else 0, hatch='//////' if open_ else None))
        t = dict(ha='center', va='center', color=tc, bbox=dict(fc='white', ec='none', pad=0.4) if open_ else None); a.text(x + 0.5, y + 0.36, m, fontsize=7.8, fontweight='bold', **t); a.text(x + 0.5, y + 0.74, f'{e:.2f}'.replace('-', '−'), fontsize=5.9, **t); out.append(dict(metal=m, best_host=h, binding_eV=round(e, 3), stays='qHP not calculated yet' if open_ else ok))
    for y, t, cs in ((0.45, 'stays in the cage', [COL[m] for m in ('Na', 'Ca', 'Sr', 'Ba', 'Y')]), (1.02, 'leaves the cage: the bulk metal is more stable', ['#e6e9ec'])):
        [a.add_patch(plt.Rectangle((2.5 + j * 1.2 / len(cs), y - 0.17), 1.2 / len(cs), 0.34, fc=c, lw=0)) for j, c in enumerate(cs)]; a.text(3.85, y, t, va='center', fontsize=6.6)
    if 'qHP' not in BIND['Sc']: a.add_patch(plt.Rectangle((2.5, 1.42), 1.2, 0.34, fc='white', ec=MID, lw=0.8, hatch='//////')); a.text(3.85, 1.59, 'open: Sc in qHP is not calculated yet', va='center', fontsize=6.6)
    a.text(2.5, 4.5, 'Sc, Y stay in qHP only (Sc −0.38, Y −0.70; qTP2 +1.14, +0.82 eV)', va='center', fontsize=6.0, color=INK)


def price(a, s):
    a.set_title('Price and gain of moving an atom into the cage')
    if 'qHP' not in BIND['Sc']: a.scatter(MP.ECOH['Sc'], min(BIND['Sc'].values()), s=19, facecolor='white', edgecolor=MID, linewidth=0.9, zorder=6)


# ---------------------------------------------------------------- where the band-edge states are
def shares(P, out):
    a = P.ax(); W = rows_of(f'{C}/round9_2026-12-27/data/cage_weights_bands.csv'); a.set_title('Where the edge states are'); x = 0; T = []
    for m in ('Ca', 'Ba', 'Na'):
        for r in (r for r in W if r['metal'] == m):
            f, e, z = float(r['cage1_pct']), float(r['cage2_pct'] or r['empty_cage_pct']), float(r['metal_atom_pct']); b = 0
            for v, c, tc in ((f, COL[m], 'white'), (e, tint(COL[m], 0.45) if m == 'Na' else '#dde0e4', INK), (z, INK, None)):
                a.bar(x, v, 0.72, bottom=b, color=c, lw=0); v > 4 and a.text(x, b + v / 2, f'{v:.0f}', ha='center', va='center', color=tc, fontsize=6.5); b += v
            T.append((x, 'filled' if r['role'] == 'VBM' else 'empty')); out.append(dict(system=r['label'], band=r['role'], cage_1_pct=round(f, 1), cage_2_pct=round(e, 1), metal_atom_pct=round(z, 1))); x += 1
        a.text(x - 1.5, 103, {'Ca': 'Ca 50%', 'Ba': 'Ba 50%', 'Na': 'Na 100%'}[m], ha='center', va='bottom', color=COL[m], fontweight='bold', fontsize=7); x += 0.35
    a.set_xticks([t for t, _ in T]); a.set_xticklabels([t for _, t in T], fontsize=5.2); a.tick_params(axis='x', length=0); a.set_ylim(0, 114); a.set_xlabel('Band next to the gap'); a.set_yticks([0, 25, 50, 75, 100]); a.set_ylabel('Share of the projection (%)')
    sq = lambda c, t: plt.Rectangle((0, 0), 1, 1, fc=c, lw=0, label=t); under(a, [sq(MID, 'cage 1 (metal)'), sq('#dde0e4', 'cage 2'), sq(INK, 'metal atom')], 3, 0.35, handlelength=0.8, handleheight=0.8, fontsize=5.9, columnspacing=0.45)


def band_shares(col, title, top):
    def f(P, out):
        a = P.ax(); A = rows_of(f'{C}/round9_2026-12-27/data/cage_weights_all_bands.csv'); a.set_title(title); a.axvspan(-0.5, 1.5, color=BLUE0, lw=0, zorder=0)
        for lab, m in (('Ca@qHP 50%', 'Ca'), ('Ba@qHP 50%', 'Ba'), ('Na@qHP 100%', 'Na')):
            q = sorted((int(r['band_offset']), float(r[col])) for r in A if r['label'] == lab); a.plot(*zip(*q), color=COL[m], lw=1.1, marker=MK[m], ms=3.4, mec='white', mew=0.4, zorder=4, label=lab.replace('@qHP', '')); out += [dict(system=lab, band_offset=u, share_pct=round(v, 2)) for u, v in q]
        a.set_xlabel('Band (0 = top filled band)'); a.set_ylabel('Share (%)'); a.set_ylim(0, top); a.set_xlim(-9.5, 11.5); a.set_xticks([-8, -4, 0, 4, 8]); under(a, a.get_legend_handles_labels()[0], 3, 0.36, fontsize=6, columnspacing=0.5, handlelength=1.2)
    return f


# ---------------------------------------------------------------- density of states, strain
def states(net, systems):
    def f(P, out):
        H = {(r['network'], r['metal'], r['filling_pct']): r['gap_HSE06_eV'] for r in rows_of(f'{ROOT}/data/04_band_gaps.csv')}; x = np.linspace(-1.6, 1.6, 641); l, t, n = 0.44, 0.24, len(systems); h = (P.H - t - 0.36) / n
        for i, (m, q) in enumerate(systems):
            k = (net, m, q); a = P.ax(l, t + i * h, P.W - l - 0.07, h); g, metal = MR.dos(MR.D.NET[k][3], MR.D.CAGES[net], x); c = COL[m]; e = H[net, m, str(q)]
            a.fill_between(x[x <= 0], g[x <= 0], color=tint(c, 0.75), lw=0); a.fill_between(x[x >= 0], g[x >= 0], color=tint(c, 0.22), lw=0); a.plot(x, g, color=c, lw=0.9, zorder=3); a.axvline(0, color=TXT, lw=0.6, ls=(0, (2, 2)), zorder=4); a.set_xlim(-1.5, 1.5); a.set_ylim(0, 44); a.set_yticks([0, 20, 40] if i == 0 else [0, 20]); a.set_xticks([-1, 0, 1]); a.tick_params(labelbottom=i == n - 1)
            w = dict(va='top', zorder=9, bbox=dict(fc='white', ec='none', pad=0.6)); a.text(-1.45, 41, 'no metal' if m == 'none' else f'{m}' + (f' {q}%' if q < 100 else ''), fontsize=6.6, fontweight='bold', color=c, **w); a.text(1.45, 41, f'gap {float(e):.2f} eV' if e else 'no gap (PBE)', ha='right', fontsize=6.2, color=TXT, **w); out += [dict(network=net, metal=m, filling_pct=q, energy_eV=round(u, 3), dos_per_eV_and_cage=round(v, 3)) for u, v in zip(x, g)]
            i == 0 and a.set_title(net + (', networks without a gap' if ('Cs', 100) in systems else ', networks with a gap' if net == 'qHP' else ', metal in every cage'))
        a.set_xlabel('Energy (eV)'); P.fig.text(0.09 / P.W, 1 - (t + n * h / 2) / P.H, 'States per eV and cage (PBE)', rotation=90, ha='center', va='center', fontsize=7.5)
    return f


STRAIN = {}
def strain(what):
    def f(P, out):
        E1 = {(r['system'], r['direction'], r['carrier']): r for r in rows_of(f'{C}/transport_dpt_2026-12-25/data/deformation_potentials.csv')}; t = np.linspace(-1.1, 1.1, 45); l, w, last = 0.62, (P.W - 0.66) / 6, what == 'y'; top = 0.2 if what == 'energy' else 0.06; bot = 0.34 if last else 0.18
        for i, s in enumerate(('qHP_pristine', 'Ca_qHP', 'Ba_qHP', 'qTP2_pristine', 'Ca_qTP2', 'Sr_qTP2')):
            if s not in STRAIN: STRAIN[s] = {g.split('/')[-2]: MR.DPT.strain_point((s, g))[2] for g in sorted(MR.glob.glob(f'{C}/{MR.DPT.SERIES[s]}/*/2_static'))}
            Q0 = STRAIN[s]; z = Q0['eps_0']; n = z['n']; m = MP.name(s); c = COL[m]; net = 'qTP2' if 'qTP2' in s else 'qHP'; a = P.ax(l + i * w, top, w - 0.06, P.H - top - bot); a.axhline(0, color=GRID, lw=0.7, zorder=0); a.set_xlim(-1.25, 1.25); a.set_xticks([-1, 0, 1]); a.tick_params(labelleft=i == 0)
            for d in 'xy' if what == 'energy' else what:
                Q = sorted((v for k, v in Q0.items() if k == 'eps_0' or k[0] == d), key=lambda v: v['eps']); e = np.array([v['eps'] * 100 for v in Q]); assert len(Q) == 5
                for q in ('E',) if what == 'energy' else 'np':
                    if q == 'E': v = np.array([(p['E'] - z['E']) * 1000 / MR.D.CAGES[net] for p in Q]); k = np.polyfit(e, v, 2); full = d == 'x'
                    else:
                        ik, ib = (z['e'][:, n].argmin(), n) if q == 'n' else (z['e'][:, n - 1].argmax(), n - 1); g = lambda p: (p['e'][ik, ib] - 0.5 * (p['ref']['up'] + p['ref']['lo'])) * 1000; v = np.array([g(p) - g(z) for p in Q]); k = np.polyfit(e, v, 1); full = q == 'n'; assert abs(k[0] / 10 - float(E1[s, d, q]['E1_vacmean_eV'])) < 1e-3, (s, d, q)
                    a.plot(t, np.polyval(k, t), color=c, lw=1.2, ls='-' if full else (0, (3, 1.5)), zorder=3); a.scatter(e, v, s=13, marker='o' if full else 'D', facecolor=c if full else 'white', edgecolor=c, linewidth=0.8, zorder=5); out += [dict(system=s, strain_along=d, quantity={'E': 'energy_meV_per_cage', 'n': 'shift_of_electron_edge_meV', 'p': 'shift_of_hole_edge_meV'}[q], strain_pct=round(u, 2), value=round(y, 3)) for u, y in zip(e, v)]
            a.set_ylim(*((-6, 66) if what == 'energy' else (-62, 48))); a.set_yticks([0, 20, 40, 60] if what == 'energy' else [-40, 0, 40]); what == 'energy' and a.set_title(net if m == 'none' else f'{m}@{net}'); a.tick_params(labelbottom=True)
            if i == 0: a.set_ylabel('Energy\n(meV/cage)' if what == 'energy' else f'Edge (meV),\nstrain along ${what}$', linespacing=1.15); a.legend(handles=[Line2D([], [], color=TXT, lw=1.1, marker='o', ms=3.2, label='along $x$' if what == 'energy' else 'electrons'), Line2D([], [], color=TXT, lw=1.1, ls=(0, (3, 1.5)), marker='D', ms=3, mfc='white', label='along $y$' if what == 'energy' else 'holes')], loc='upper center' if what == 'energy' else 'lower left', fontsize=5.6, borderaxespad=0.15, labelspacing=0.15, handlelength=1.8, handletextpad=0.4)
        last and P.fig.text((l + 3 * w) / P.W, 0.08 / P.H, 'Strain (%)', ha='center', va='center', fontsize=7.5)
    return f


# ---------------------------------------------------------------- vibrations of all structures that have them
def modes(P, out):
    a = P.ax(); a.set_title('Vibrations of the metal atom'); M = rows_of(f'{ROOT}/data/09_metal_vibrations.csv'); a.axvspan(0, 2, color=BLUE0, lw=0, zorder=0); y = 0; T = []; so = {(r['network'], r['metal'], r['filling_pct']) for r in M}; last = None
    for k in sorted(so, key=lambda k: (['Ca', 'Sc', 'Y', 'Sr', 'Ba', 'Li', 'Na', 'K', 'Rb', 'Cs'].index(k[1]), k[0], -int(k[2]))):
        n, m, q = k; group_ = 'alkali' if m in ALK else 'Sc, Y' if m in ('Sc', 'Y') else m
        if last not in (None, group_): a.axhline(y - 0.5, color=GRID, lw=0.6, zorder=1)
        last = group_; f = [float(r['frequency_THz']) for r in M if (r['network'], r['metal'], r['filling_pct']) == k]; a.scatter(f, [y] * len(f), s=20, marker=MK.get(m, 'v'), color=COL[m], edgecolor='white', linewidth=0.5, zorder=4); out += [dict(system=f'{m}@{n}', filling_pct=q, freq_THz=v, below_2_THz=v < 2) for v in f]; T.append(f'{m}@{n}' + (f' {q}%' if q != '100' else '')); y += 1
    a.set_yticks(range(y)); a.set_yticklabels(T); a.tick_params(axis='y', length=0); a.set_ylim(y - 0.4, -1.35); a.set_xlim(0, 13); a.set_xticks([0, 2, 4, 6, 8, 10, 12]); a.set_xlabel('Frequency (THz)'); a.annotate('carries most of the heat', (1.9, -0.85), (2.7, -0.85), fontsize=6.3, color=DEEP, va='center', fontweight='bold', arrowprops=dict(arrowstyle='-|>,head_width=0.13,head_length=0.26', color=DEEP, lw=0.9, shrinkA=1, shrinkB=0))


def band_key(P, out):
    a = P.ax(0, 0, P.W, P.H); a.axis('off'); a.legend(handles=[Line2D([], [], color='#dde0e4', lw=3.4, label='empty network'), Line2D([], [], color='#aab1b9', lw=3.4, label='empty network, bands that take the electrons'), Line2D([], [], color=COL['Ca'], lw=1.6, label='with metal (colored)')], ncol=3, loc='center', handlelength=2.2, columnspacing=1.6, borderaxespad=0)


# ---------------------------------------------------------------- changes to panels of the old scripts
def coupling(net):
    def f(a, s): a.set_aspect('equal', anchor='N'); ylab('With metal (eV)', True)(a, s); a.set_yticks(range(5)); a.set_title(f'Coupling $E_1$ in {net}'); a.set_xlabel('Predicted (eV)'); ms = ('Ca', 'Ba') if net == 'qHP' else ('Ca', 'Sr'); a.apply_aspect(); under(a, [key(COL[m], MK[m], t=m) for m in ms] + [key(t='electrons'), key(f=0, t='holes'), key(LIGHT, t='no added electrons')], 2, 0.38, fontsize=6, columnspacing=0.4, handletextpad=0.1)
    return f


def which(a, s): a.set_title('Network the electrons favor'); a.set_xlabel('Electrons per cage'); say(a, 'electrons in the', 'filling the empty\nbands only', (0.47, -0.42)); say(a, 'K, Rb', xy=(1.07, -0.125))
def expected(a, s): a.set_title('Gap (PBE): expected, found'); a.set_ylim(-0.19, 0.32); a.set_xticklabels([t.get_text().split('\n')[0] for t in a.get_xticklabels()], fontsize=6.3); [t.set_text(t.get_text().replace(', ', '\n')) for t in a.texts]
def cost(a, s): ylab('Binding energy (eV)')(a, s); l, h = a.get_ylim(); a.set_ylim(l, h + 0.1 * (h - l))
def neutral(a, s): [t.set_text(t.get_text().replace(' wide', '')) for t in a.texts]; say(a, 'gray', 'gray: empty band of the network, and its width'); a.set_title('Be and Mg keep their electrons')
def model_gap(a, s): a.set_title('Two-site model, 50% filled'); a.set_xlabel('Energy difference $D$ (eV)'); a.set_yticks([-0.1, 0, 0.1, 0.2, 0.3, 0.4]); a.set_ylim(-0.17, 0.5); say(a, 'qTP2', 'qTP2, checkerboard\n(upper limit)', (0.02, 0.44), ha='left'); say(a, 'qHP, rows', 'qHP, every second row', (0.075, -0.06)); say(a, 'Ca@', 'Ca, DFT'); say(a, 'Ba@', 'Ba, DFT')
def two(t): return lambda a, s: a.set_ylabel(f'{t}\n' + PFL[PFL.index('('):], linespacing=1.2)
def dens(top): return lambda a, s: (two('Power factor')(a, s), a.set_ylim(0, top))


def cause_key(a, s): under(a, [Line2D([], [], color=INK, lw=1.8, label='total')] + [plt.Rectangle((0, 0), 1, 1, fc=c, lw=0, label=t) for t, c in (('band shape', LIGHT), ('coupling $E_1$', DEEP), ('final states', '#8fb4dc'))], 4, 0.21, handlelength=0.8, handleheight=0.8, columnspacing=0.55, handletextpad=0.25, fontsize=6)
def metal_key(ms, way=False): return lambda a, s: (two('Power factor')(a, s) if way else ylab(a.get_ylabel() or 'HSE06 gap (eV)')(a, s), a.tick_params(labelleft=True), under(a, [key('#878f98' if m == 'none' else COL[m], MK[m], t='no metal' if m == 'none' else m) for m in ms] + ([key(t='electrons'), key(f=0, t='holes')] if way else []), 6, 0.35, columnspacing=0.45, handletextpad=0.05, fontsize=6))
def gap_key(net): return lambda a, s: metal_key(('none', 'Ca', 'Sr', 'Ba'))(a, s)
def levels(a, s): a.figure.text(0.5, 0.16 / s.now.H, s.words[0], ha='center', va='center', fontsize=6.5, linespacing=1.25)
def rows_named(a, s): a.set_yticklabels([r[3] for r in MS.ROWS]); a.set_title('Power factor at 300 K, two relaxation times')
def zt_key(a, s): ylab('$ZT$')(a, s); h, l = a.get_legend_handles_labels(); a.legend(h, l, loc='lower left', fontsize=5.7, handlelength=1.6, labelspacing=0.2, borderaxespad=0.25, handletextpad=0.4)
def model_key(m): return lambda a, s: (EV(a, s), a.set_title(f'{m}@qHP 50%'), a.set_yticks([0, 0.2, 0.4]), under(a, [Line2D([], [], color='#c5cad0', lw=2.6, label='$D$ = 0'), Line2D([], [], color=INK, lw=1.0, ls=(0, (3, 1.6)), label='fitted $D$'), Line2D([], [], color=COL[m], lw=1.6, label=f'DFT')], 3, 0.24, fontsize=6, columnspacing=0.6, handlelength=1.3))


# ---------------------------------------------------------------- the groups: height, then (letter, name, width, source, changes) of every panel in the row; inches on the slide
F2, F3, F4, F5 = 'fig2_empty_bands_predict', 'fig3_filling_is_not_doping', 'fig4_new_edges_scatter_differently', 'fig5_heat_remains'; T1, T2, T3, T4, T5, T6, T8 = 'figS1_binding_energies', 'figS2_ionization_and_networks', 'figS3_more_bands', 'figS4_two_site_model', 'figS5_fixed_relaxation_time', 'figS6_relaxation_times', 'figS8_ZT'
CALC = {('qHP', 50): 'calculated for Ca, Ba', ('qHP', 100): 'calculated', ('qTP2', 100): 'calculated'}; e = lambda **k: dict(do=EV) | k
group('fig01_networks', [(4.25, [('a', 'qHP', 6.5, net_picture('qHP_Ba100', 'qHP: 2 cages per cell, 6 neighbors', 'shown: Ba@qHP; per cage two [2+2] links and four single bonds')), ('b', 'qTP2', 5.7, net_picture('qTP2_Sr100', 'qTP2: 1 cage per cell, 4 neighbors', 'shown: Sr@qTP2; per cage four [2+2] links'))])])
group('fig02_filling_patterns', [(2.1, [('abcdefgh'[4 * i + j], f'{n}_{q}pct', 3.0, pattern(n, q, CALC.get((n, q)))) for j, q in enumerate((25, 50, 75, 100))]) for i, n in enumerate(('qHP', 'qTP2'))])
group('fig03_which_metals_stay', [(4.25, [('a', 'binding_map', 6.6, binding_map), ('b', 'price_and_gain', 5.6, ('fig1_which_metals_stay', 'd_price_and_gain'), dict(do=price, m=dict(l=0.40)))])])
wide = dict(l=0.46, t=0.2, b=0.2)
group('fig04_hosts_and_position', [(2.2, [('a', 'binding_energy', 12.3, (T1, '_binding'), dict(m=wide, do=lambda a, s: a.set_ylabel('Binding energy\n(eV per metal)')))]), (2.2, [('b', 'distance_from_center', 12.3, ('figR1_metal_position', '_offset'), dict(m=wide, do=lambda a, s: a.set_ylabel('Distance from\nthe cage center (Å)')))])])
group('fig05_who_gives_electrons', [(2.8, [('a', 'alkali_cost', 4.1, (T2, 'a_cost'), dict(do=cost)), ('b', 'alkaline_earth_cost', 4.1, (T2, 'b_cost'), dict(do=cost))]), (2.8, [('c', 'linking_energy', 4.1, (T2, 'c_networks'), dict(m=dict(b=0.2))), ('d', 'Be_Mg_neutral', 4.1, (T2, 'd_neutral'), dict(m=dict(b=0.2), do=neutral))])])
group('fig06_electrons_enter_empty_bands', [(3.85, [(k, f'{m}_{n}', 3.01, (F2, f'{k}_bands_{m}_{n}'), e(m=dict(b=0.2))) for k, m, n in (('a', 'Ca', 'qHP'), ('b', 'Ba', 'qHP'), ('c', 'Ca', 'qTP2'), ('d', 'Ba', 'qTP2'))]), (0.32, [('', 'key', 12.28, band_key)])])
group('fig07_what_the_empty_network_predicts', [(4.1, [('a', 'which_network', 3.55, (F2, 'e_which_network'), dict(do=which)), ('b', 'coupling_qHP', 2.7, (F2, 'f_coupling_qHP'), dict(do=coupling('qHP'), m=dict(l=0.36, r=0.1, b=0.78))), ('c', 'coupling_qTP2', 2.7, (F2, 'g_coupling_qTP2'), dict(do=coupling('qTP2'), m=dict(l=0.36, r=0.1, b=0.78))), ('d', 'expected_gap', 3.1, (T2, 'e_expected_gap'), dict(m=dict(b=0.22), do=expected))])])
group('fig08_filling_is_not_doping', [(2.8, [(k[0], f'{m}_structure', 2.75, (F3, f'{k[0]}_picture_{m}'), dict(m=dict(l=0.08, r=0.04, t=0.12, b=0.08))), (k[1], f'{m}_levels', 2.1, (F3, f'{k[1]}_levels_{m}'), dict(do=levels, m=dict(l=0.05, r=0.05, t=0.14, b=0.42))), (k[2], f'{m}_bands', 3.3, (F3, f'{k[2]}_bands_{m}'), dict(m=dict(t=0.1, b=0.2)))]) for k, m in (('abc', 'Na'), ('def', 'Ca'))])
group('fig09_gap_and_filling', [(4.2, [('a', 'gap_qHP', 2.88, (F3, 'g_gap_qHP'), dict(m=dict(t=0.1, b=0.56), do=lambda a, s: (gap_key('qHP')(a, s), a.set_xlabel('Filled cages (%)')))), ('b', 'gap_qTP2', 2.88, (F3, 'h_gap_qTP2'), dict(m=dict(t=0.1, b=0.56), do=gap_key('qTP2'))), ('c', 'gap_of_model', 2.88, (T4, 'c_gap_of_model'), dict(m=dict(b=0.56), do=model_gap)), ('d', 'band_edge_states', 3.4, shares, dict(m=dict(l=0.42, b=0.56)))])])
group('fig10_density_of_states', [(4.3, [('a', 'qHP_with_gap', 4.05, states('qHP', [('none', 0), ('Ca', 50), ('Ba', 50), ('Ca', 100), ('Sr', 100), ('Ba', 100)])), ('b', 'qHP_without_gap', 4.05, states('qHP', [('Na', 100), ('Cs', 100), ('Sc', 100), ('Y', 100)])), ('c', 'qTP2', 4.05, states('qTP2', [('none', 0), ('Na', 100), ('Ca', 100), ('Sr', 100), ('Ba', 100)]))])])
for f, n, k in (('fig11_qHP_acoustic_phonons', 'qHP', 'abc'), ('fig12_qTP2_acoustic_phonons', 'qTP2', 'def')):
    ms = ('none', 'Ca', 'Ba' if n == 'qHP' else 'Sr'); group(f, [(4.1, [('a', 'power_factor', 4.3, (F4, f'{k[0]}_PF_{n}'), dict(m=dict(t=0.1, r=0.14))), ('b', 'causes', 4.5, (F4, f'{k[1]}_causes_{n}'), dict(do=cause_key, m=dict(t=0.1, b=0.39))), ('c', 'carriers', 3.35, (F4, f'{k[2]}_carriers_{n}'), dict(do=lambda a, s, ms=ms: under(a, [key(COL[m], MK[m], t='no metal' if m == 'none' else m) for m in ms], 3, 0.21, columnspacing=0.7, handletextpad=0.1, fontsize=6), m=dict(t=0.1)))])])
group('fig13_fixed_relaxation_time', [(2.8, [('a', 'density_qHP', 4.1, (T5, 'a_density_qHP'), dict(do=dens(29), m=dict(r=0.14))), ('b', 'density_qTP2', 4.1, (T5, 'b_density_qTP2'), dict(do=dens(46), m=dict(r=0.14)))]), (2.8, [(k, f'filling_{n}', 4.1, (T5, f'{k}_filling_{n}'), dict(do=metal_key(('none', 'Ca', 'Sr', 'Ba'), True), m=dict(b=0.51))) for k, n in (('c', 'qHP'), ('d', 'qTP2'))])])
group('fig14_two_relaxation_times', [(4.25, [('a', 'coupling_E1', 5.6, (T6, 'a_E1'), dict(m=dict(l=1.28))), ('b', 'power_factor', 6.6, (T6, 'b_PF'), dict(m=dict(l=1.28), do=rows_named))])])
group('fig15_vibrations_and_heat', [(4.2, [('a', 'vibrations', 4.4, modes, dict(m=dict(l=0.85))), ('b', 'ZT_300K', 4.0, (F5, 'b_ZT')), ('c', 'lattice_heat', 3.75, (F5, 'c_kappa'), dict(m=dict(b=0.52), do=lambda a, s: a.set_title('Heat carried by the lattice')))])])
group('figA1_more_bands', [(3.85, [(k, f'{m}_{n}_{q}pct', 2.39, (T3, f'{k}_{m}_{n}_{q}'), e(m=dict(b=0.2, l=0.43, r=0.05), do=lambda a, s, q=q: (EV(a, s), q == 50 and a.set_title('Ba@qHP 50%')))) for k, m, n, q in (('a', 'Na', 'qHP', 100), ('b', 'Cs', 'qHP', 100), ('c', 'Sr', 'qHP', 100), ('d', 'Ba', 'qHP', 50), ('e', 'Sr', 'qTP2', 100))]), (0.32, [('', 'key', 12.27, band_key)])])
group('figA2_strain_series', [(1.45, [('a', 'energy', 12.3, strain('energy'))]), (1.38, [('b', 'edges_strain_x', 12.3, strain('x'))]), (1.6, [('c', 'edges_strain_y', 12.3, strain('y'))])])
group('figA3_model_and_cage_shares', [(4.1, [('a', 'model_Ca', 2.88, (T4, 'a_Ca'), dict(do=model_key('Ca'), m=dict(b=0.42))), ('b', 'model_Ba', 2.88, (T4, 'b_Ba'), dict(do=model_key('Ba'), m=dict(b=0.42))), ('c', 'share_cage_1', 3.17, band_shares('cage1_pct', 'States on cage 1', 104), dict(m=dict(b=0.56, l=0.40))), ('d', 'share_metal', 3.17, band_shares('metal_atom_pct', 'States on the metal atom', 15), dict(m=dict(b=0.56, l=0.40)))])])
group('figA4_ZT', [(4.1, [(k, t, 4.05, (T8, f'{k}_ZT'), dict(do=zt_key)) for k, t in (('a', '10fs_300K'), ('b', '10fs_700K'), ('c', 'DPT_700K'))])])


def together(fid):
    """the group figure from its panels: PNG by pasting, PDF by placing the vector pages"""
    from pypdf import PdfReader, PdfWriter, Transformation, PageObject
    L = LAYOUT[fid]; W, H = L['w'], L['h']; D = 300; f = plt.figure(figsize=(W, H)); f.patch.set_alpha(0)
    for p in L['panels']: p['tag'] and f.text(p['x'] / W, 1 - p['y'] / H, f"({p['tag']})", fontsize=16, fontweight='bold', ha='left', va='top')
    b = io.BytesIO(); f.savefig(b, format='pdf', transparent=True); g = io.BytesIO(); f.savefig(g, format='png', dpi=D, transparent=True); plt.close(f); page = PageObject.create_blank_page(width=W * 72, height=H * 72); im = Image.new('RGB', (round(W * D), round(H * D)), 'white')
    for p in L['panels']:
        n = f"{SL}/{fid}/{p['tag'] or 'z'}_{p['name']}"; q = PdfReader(n + '.pdf').pages[0]; page.merge_transformed_page(q, Transformation().scale(K).translate(p['x'] * 72, (H - p['y'] - p['h']) * 72)); s = Image.open(n + '.png').convert('RGB').resize((round(p['w'] * D), round(p['h'] * D)), Image.LANCZOS); im.paste(s, (round(p['x'] * D), round(p['y'] * D)))
    page.merge_page(PdfReader(b).pages[0]); w = PdfWriter(); w.add_page(page); w.compress_identical_objects(); w.write(f'{SL}/{fid}.pdf'); t = Image.open(g).convert('RGBA'); im.paste(t, (0, 0), t); im.save(f'{SL}/{fid}.png', dpi=(D, D), optimize=True)


if __name__ == '__main__':
    NOW = {f for f in LAYOUT if not WANT or f.split('_')[0] in WANT}; done = set()
    for fid in LAYOUT:
        if fid in NOW:
            for q, draw in OWN[fid]: P = Alone(q['w'], q['h'], **q.get('m', {})); rows = []; draw(P, rows); P.write(fid, q['tag'] or 'z', q['name'], rows)
    for (sheet, _), q in SPEC.items():
        if q['fid'] in NOW and sheet not in done:
            done.add(sheet); n = sheet.split('_')[0]; getattr(MR if n[3] == 'R' else MS if n[3] == 'S' else MP, n if n[3] not in 'RS' else n[3:])()
    for fid in sorted(NOW): together(fid); print(f'figures/slides/{fid}', len([p for p in LAYOUT[fid]['panels'] if p['tag']]), 'panels')
    json.dump(LAYOUT, open(f'{SL}/layout.json', 'w'), indent=1)
