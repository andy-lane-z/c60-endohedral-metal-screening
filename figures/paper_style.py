"""Look and layout of the figures of the paper (J. Phys. Chem. Lett.: at most 504 pt = 7.0 in wide, letters >= 4.5 pt, lines >= 0.5 pt).

    S = Sheet('fig1_metals', height)            # inches; every position below is in inches from the top left corner
    ax = S.ax(x, y, w, h); S.bar(...); S.tag(x, y, 'a')
    with S.panel('a_networks'): ...             # what is drawn inside is also saved on its own in figures/paper/panels
    S.save()                                    # single panels are written for the figures of the paper only
"""
import contextlib, csv, os
import numpy as np
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); C = f'{ROOT}/calculations'; OUT = f'{HERE}/paper'
INK, TXT, MID, LIGHT, GRID, PALE, BLUE0, DEEP, RED = '#1c2126', '#5c656e', '#878f98', '#c5cad0', '#d9dde1', '#f1f2f4', '#dbe8f5', '#12406f', '#c23b32'
COL = {'Li': '#239b76', 'Na': '#239b76', 'K': '#239b76', 'Rb': '#239b76', 'Cs': '#239b76', 'Ca': '#d4691f', 'Sr': '#2f78bd', 'Ba': '#a3336b', 'Y': '#6a51a3', 'Sc': '#8c564b', 'none': '#878f98'}     # one colour per metal in all figures
MK = {'none': 'D', 'Na': 'v', 'Cs': 'v', 'Ca': 'o', 'Sr': '^', 'Ba': 's', 'Sc': 'X', 'Y': 'P'}
mpl.rcParams.update({
    'font.family': 'sans-serif', 'font.sans-serif': ['Liberation Sans', 'Arial', 'Helvetica', 'DejaVu Sans'], 'mathtext.fontset': 'custom', 'mathtext.rm': 'Liberation Sans', 'mathtext.it': 'Liberation Sans:italic', 'mathtext.bf': 'Liberation Sans:bold',
    'font.size': 7, 'axes.labelsize': 7.5, 'axes.titlesize': 7.5, 'axes.titlepad': 4, 'xtick.labelsize': 6.5, 'ytick.labelsize': 6.5, 'legend.fontsize': 6.5, 'legend.frameon': False, 'axes.linewidth': 0.9, 'axes.edgecolor': INK, 'axes.labelcolor': INK, 'text.color': INK,
    'xtick.color': INK, 'ytick.color': INK, 'xtick.direction': 'in', 'ytick.direction': 'in', 'xtick.top': True, 'ytick.right': True, 'xtick.major.size': 2.8, 'ytick.major.size': 2.8, 'xtick.minor.size': 1.6, 'ytick.minor.size': 1.6, 'xtick.major.width': 0.8, 'ytick.major.width': 0.8,
    'xtick.minor.width': 0.6, 'ytick.minor.width': 0.6, 'xtick.major.pad': 2.5, 'ytick.major.pad': 2.5, 'axes.labelpad': 2, 'hatch.linewidth': 0.6, 'hatch.color': LIGHT, 'pdf.fonttype': 42, 'ps.fonttype': 42, 'savefig.dpi': 600})
tint = lambda c, f: tuple(1 - (1 - np.array(mpl.colors.to_rgb(c))) * f)
rows_of = lambda p: list(csv.DictReader(open(p)))


class Sheet:
    def __init__(self, name, height, width=7.0, folder=OUT):
        self.name, self.w, self.h, self.fig, self.parts, self.folder = name, width, height, plt.figure(figsize=(width, height)), {}, folder

    def ax(self, x, y, w, h, **k): return self.fig.add_axes([x / self.w, 1 - (y + h) / self.h, w / self.w, h / self.h], **k)

    def text(self, x, y, s, **k): return self.fig.text(x / self.w, 1 - y / self.h, s, **({'va': 'center'} | k))

    def tag(self, x, y, s): return self.text(x, y, f'({s})', fontsize=9, fontweight='bold', va='center', ha='left')

    def box(self, x, y, w, h, c=PALE, r=0.05, **k):
        a = self.ax(x, y, w, h, zorder=-5); a.set_xlim(0, w); a.set_ylim(0, h); a.axis('off'); a.add_patch(FancyBboxPatch((r, r), w - 2 * r, h - 2 * r, boxstyle=f'round,pad={r},rounding_size={r}', fc=c, lw=0, **k)); return a

    def bar(self, x, y, w, name, facts, result='', note='', h=0.2):
        """pale header bar: name in bold, facts, result in bold at the right"""
        a = self.ax(x, y, w, h, zorder=-5); a.axis('off'); a.set_xlim(0, w); a.set_ylim(0, h); a.add_patch(plt.Rectangle((0, 0), w, h, fc=BLUE0, lw=0)); r = self.fig.canvas.get_renderer(); at = lambda t, side: a.transData.inverted().transform(t.get_window_extent(r).corners())[:, 0].max() if side else a.transData.inverted().transform(t.get_window_extent(r).corners())[:, 0].min()
        k = dict(va='center', fontsize=7.5); t = a.text(0.07, h / 2 - 0.005, name, fontweight='bold', **k); a.text(at(t, 1) + 0.12, h / 2 - 0.005, facts, **k); e = w - 0.07
        if note: t = a.text(e, h / 2 - 0.005, note, ha='right', color=TXT, **k); e = at(t, 0) - 0.1
        if result: a.text(e, h / 2 - 0.005, result, ha='right', color=DEEP, fontweight='bold', **k)

    @contextlib.contextmanager
    def panel(self, name, rows=None):
        """everything added to the sheet in this block belongs to one panel; put rows of its data table into the list that is returned"""
        old = set(self.fig.get_children()); rows = []; yield rows
        self.parts[name] = ([c for c in self.fig.get_children() if c not in old], rows)

    def save(self):
        f = self.folder; n = self.name.split('_')[0]; q = self.fig.get_tightbbox(); over = [round(float(v), 2) for v in (-q.x0, q.x1 - self.w, -q.y0, q.y1 - self.h)]
        if max(over) > 0.03: raise SystemExit(f'{self.name}: drawn outside the figure by {over} in (left, right, bottom, top): make the figure larger')
        main = f == OUT
        for d in (f, f'{f}/data') + ((f'{f}/panels',) if main else ()): os.makedirs(d, exist_ok=True)
        for e in ('pdf', 'png'): self.fig.savefig(f'{f}/{self.name}.{e}')
        everything = [c for c in self.fig.get_children() if c is not self.fig.patch]
        for p, (mine, rows) in self.parts.items():
            for c in everything: c.set_visible(c in mine)
            for e in ('pdf', 'png') if main else (): self.fig.savefig(f'{f}/panels/{n}{p}.{e}', bbox_inches='tight', pad_inches=0.02, dpi=300)
            if rows:
                with open(f'{f}/data/{n}{p}.csv', 'w', newline='') as fh: w = csv.DictWriter(fh, fieldnames=list(rows[0]), lineterminator='\n'); w.writeheader(); w.writerows(rows)
        for c in everything: c.set_visible(True)
        plt.close(self.fig); print(f'{f}/{self.name}', f'{self.w * 72:.0f} x {self.h * 72:.0f} pt')


def picture(ax, path, dpi=450):
    """picture made by VESTA, at most dpi pixels per inch at its final size (300 are required for color)"""
    from PIL import Image
    im = Image.open(path).convert('RGB'); b = ax.get_window_extent().transformed(ax.figure.dpi_scale_trans.inverted()); k = min(1, max(b.width * dpi / im.width, b.height * dpi / im.height)); im = im.resize((int(im.width * k), int(im.height * k)), Image.LANCZOS)
    ax.imshow(np.asarray(im), interpolation='none', zorder=0); ax.axis('off'); ax.set_anchor('C')


def pending(ax, note='', xy=(0.5, 0.5), rect=(0, 0, 1, 1), tr=None):
    """hatched area for values that are not calculated yet"""
    x, y, w, h = rect; ax.add_patch(plt.Rectangle((x, y), w, h, transform=tr or ax.transAxes, fc='white', ec=LIGHT, hatch='//////', lw=0, zorder=0.6))
    if note: ax.text(*xy, note, transform=ax.transAxes, ha='center', va='center', color=TXT, fontsize=6.5, linespacing=1.35, zorder=8, bbox=dict(fc='white', ec='none', pad=2))


def place(ax, pts, labels, size=6, pad=1.5, avoid=(), **k):
    """labels next to their points without covering points or other labels (greedy choice between eight sides)"""
    fig = ax.figure; r = fig.canvas.get_renderer(); s = fig.dpi / 72; P = ax.transData.transform(pts); taken = [(x - 2.4 * s, y - 2.4 * s, x + 2.4 * s, y + 2.4 * s) for x, y in P] + list(avoid); box = ax.get_window_extent(r); over = lambda a, b: max(0, min(a[2], b[2]) - max(a[0], b[0])) * max(0, min(a[3], b[3]) - max(a[1], b[1]))
    for i in np.argsort([-sum(np.hypot(*(P - p).T) < 25 * s) for p in P]):
        t = ax.text(0, 0, labels[i], fontsize=size, transform=None, **k); b = t.get_window_extent(r); w, h = b.width, b.height * 0.8; best = None
        for q, (dx, dy) in enumerate(((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, 1), (1, -1), (-1, -1))):
            d = (3 + pad) * s * (1 if 0 in (dx, dy) else 0.75); cx, cy = P[i][0] + dx * (d + w / 2), P[i][1] + dy * (d + h / 2); c = (cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2)
            cost = sum(over(c, o) for j, o in enumerate(taken)) + 1e3 * (c[0] < box.x0 + 3 or c[2] > box.x1 - 3 or c[1] < box.y0 + 3 or c[3] > box.y1 - 3) + 0.4 * q
            if best is None or cost < best[0]: best = (cost, cx, cy, c)
        t.set_transform(ax.transData); t.set_position(ax.transData.inverted().transform(best[1:3])); t.set_ha('center'); t.set_va('center'); taken.append(best[3])
