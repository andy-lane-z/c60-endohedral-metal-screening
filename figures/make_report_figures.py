#!/usr/bin/env python3
"""Figures R1-R3: panels that only the total report needs, drawn in the style of the paper.

    python3 figures/make_report_figures.py [R1 R2 R3]          default: all          -> figures/report, numbers in figures/report/data

R1  distance of every metal from the center of its cage
R2  density of states of the calculated networks
R3  strain series behind the deformation potentials
"""
import glob, os, sys
import numpy as np
from matplotlib.lines import Line2D
from paper_style import *
sys.dont_write_bytecode = True; sys.path[:0] = [f'{ROOT}/data', f'{C}/transport_dpt_2026-12-25/scripts']
import make_tables as D                                                                  # noqa: E402  folders of the calculations
import run_dpt as DPT                                                                    # noqa: E402  strain series and fits

REP = f'{HERE}/report'; HOST = {'C60': ('o', 'white', TXT, 'isolated cage'), 'qHP': ('s', DEEP, DEEP, 'qHP'), 'qTP2': ('^', '#8fb4dc', '#5b8fc4', 'qTP2')}
title = lambda net, m, q=100: net if m == 'none' else f'{m}@{net}' + ('' if int(q) == 100 else f' {q}%')


def R1():
    S = Sheet('figR1_metal_position', 2.42, folder=REP); B = {r['metal']: r for r in rows_of(f'{ROOT}/data/01_binding_energies.csv')}; Z = {r['metal']: float(r['disp_centre_start_A']) for r in rows_of(f'{HERE}/data/fig1b_centre_vs_offcentre_displacement.csv')}
    with S.panel('_offset') as out:
        a = S.ax(0.46, 0.26, 6.48, 1.90); xs = {m: i + 0.6 * sum(i >= k for k in (5, 10, 20)) for i, m in enumerate(B)}
        for m, x in xs.items():
            v = {h: float(B[m][f'offset_{h}_A']) for h in HOST if B[m][f'offset_{h}_A']}; a.plot([x, x], [0, max(v.values())], color=LIGHT, lw=1, zorder=2)
            for h, u in v.items(): a.scatter(x, u, s=20, marker=HOST[h][0], facecolor=HOST[h][1], edgecolor=HOST[h][2], linewidth=0.8, zorder=4)
            m in Z and a.scatter(x, Z[m], s=13, marker='x', color=RED, linewidth=0.8, zorder=6); out.append(dict(metal=m, start_at_center_A=round(Z[m], 6) if m in Z else 'not calculated', **{f'{h}_A': v.get(h, 'not calculated') for h in HOST}))
        a.set_xticks(list(xs.values())); a.set_xticklabels(xs); a.tick_params(axis='x', length=0); a.set_xlim(-0.8, xs['Cd'] + 0.8); a.set_ylim(-0.12, 2.25); a.set_ylabel('Distance from the cage center (Å)')
        for g in D.FAMILY.values(): g = g.split(); a.text((xs[g[0]] + xs[g[-1]]) / 2, 1.02, {'Li': 'alkali', 'Be': 'alkaline earth', 'Sc': '3$d$ and Zn', 'Y': '4$d$ and Cd'}[g[0]], transform=a.get_xaxis_transform(), ha='center', va='bottom', fontsize=7)
        a.legend(handles=[Line2D([], [], ls='none', marker=k, ms=4.3, mfc=f, mec=e, mew=0.8, label=t) for k, f, e, t in HOST.values()] + [Line2D([], [], ls='none', marker='x', ms=3.6, color=RED, mew=0.8, label='isolated cage,\nstart at the center')], loc='upper center', bbox_to_anchor=((xs['Fe'] + xs['Y']) / 2, 1.0), bbox_transform=a.get_xaxis_transform(), handletextpad=0.2, labelspacing=0.3)
    S.save()


def dos(folder, cages, grid, width=0.025):
    """states per eV and cage from the eigenvalues of the dense mesh, Gaussian broadening; zero = top of the filled bands or Fermi level"""
    L = D.read(folder, 'EIGENVAL').split('\n'); nel, nk, nb = (int(float(x)) for x in L[5].split()[:3]); i, w, e = 6, [], []; spins = int(L[0].split()[3])
    for _ in range(nk):
        while not L[i].strip(): i += 1
        w.append(float(L[i].split()[3])); e.append([[float(u) for u in L[i + 1 + j].split()[1:1 + spins]] for j in range(nb)]); i += nb + 1
    w, e = np.array(w) / sum(w), np.array(e); n = nel // 2; v, c = e[:, n - 1].max(), e[:, n].min(); metal = nel % 2 == 1 or c < v         # an odd number of electrons per cell: the band above is half full
    if metal: o = np.argsort(e.ravel()); q = np.cumsum(np.repeat(w, nb * spins)[o]) / spins; v = e.ravel()[o][np.searchsorted(q, nel / 2)]          # Fermi level
    w, e = np.tile(w, spins) / spins, np.concatenate([e[:, :, s] for s in range(spins)])
    g = np.concatenate([(w[:, None, None] * np.exp(-(((e - v)[:, :, None] - p) / width) ** 2 / 2)).sum((0, 1)) for p in np.array_split(grid, 12)]) * 2 / cages / (width * np.sqrt(2 * np.pi)); return g, metal


def R2():
    rows = [sum(k[0] == n for k in D.NET) for n in ('qHP', 'qTP2')]; S = Sheet('figR2_density_of_states', 0.22 + 0.475 * max(rows) + 0.42, folder=REP); x = np.linspace(-1.6, 1.6, 641); H = {(r['network'], r['metal'], r['filling_pct']): r['gap_HSE06_eV'] for r in rows_of(f'{ROOT}/data/04_band_gaps.csv')}
    for j, net in enumerate(('qHP', 'qTP2')):
        with S.panel(f'{"ab"[j]}_{net}') as out:
            K = sorted((k for k in D.NET if k[0] == net), key=lambda k: (D.GIVES.get(k[1], 0) * k[2], k[2], ['none', 'Na', 'Cs', 'Ca', 'Sr', 'Ba', 'Y', 'Sc'].index(k[1]))); S.tag(0.02 + 3.5 * j, 0.11, 'ab'[j]); S.text(1.98 + 3.5 * j, 0.11, f'{net}', ha='center', fontsize=7.5)
            for i, k in enumerate(K):
                a = S.ax(0.46 + 3.5 * j, 0.22 + 0.475 * i, 3.0, 0.475); g, metal = dos(D.NET[k][3], D.CAGES[net], x); c = COL[k[1]]; h = H[k[0], k[1], str(k[2])]
                a.fill_between(x[x <= 0], g[x <= 0], color=tint(c, 0.75), lw=0, zorder=2); a.fill_between(x[x >= 0], g[x >= 0], color=tint(c, 0.22), lw=0, zorder=2); a.plot(x, g, color=c, lw=0.9, zorder=3); a.axvline(0, color=TXT, lw=0.6, ls=(0, (2, 2)), zorder=4)
                a.set_xlim(-1.5, 1.5); a.set_ylim(0, 46); a.set_yticks([0, 20, 40] if i == 0 else [0, 20]); a.set_xticks([-1, 0, 1]); i < len(K) - 1 and a.set_xticklabels([]); a.text(-1.46, 41, 'no metal' if k[1] == 'none' else title(*k), va='top', fontsize=6.5, zorder=9, bbox=dict(fc='white', ec='none', pad=0.8))
                a.text(1.46, 41, 'metal (PBE)' if not h else f'HSE06 gap {float(h):.2f} eV', va='top', ha='right', fontsize=6.2, color=TXT, zorder=9, bbox=dict(fc='white', ec='none', pad=0.8)); out += [dict(network=net, metal=k[1], filling_pct=k[2], energy_eV=round(u, 3), dos_per_eV_and_cage=round(v, 3)) for u, v in zip(x, g)]
            a.set_xlabel('Energy (eV)'); S.text(0.10 + 3.5 * j, 0.22 + 0.475 * len(K) / 2, 'States per eV and cage (PBE)', rotation=90, ha='center', fontsize=7.5)
    b = S.ax(3.96, 0.22 + 0.475 * rows[1] + 0.55, 3.0, 0.6); b.axis('off'); b.legend(handles=[plt.Rectangle((0, 0), 1, 1, fc=tint(TXT, 0.75), lw=0, label='filled states'), plt.Rectangle((0, 0), 1, 1, fc=tint(TXT, 0.22), lw=0, label='empty states'), Line2D([], [], color=TXT, lw=0.6, ls=(0, (2, 2)), label='top of the filled bands or Fermi level')], loc='upper left', borderaxespad=0); S.save()


def R3():
    S = Sheet('figR3_strain_series', 3.72, folder=REP); E1 = {(r['system'], r['direction'], r['carrier']): r for r in rows_of(f'{C}/transport_dpt_2026-12-25/data/deformation_potentials.csv')}; t = np.linspace(-1.1, 1.1, 45); data = {'a_energy': [], 'b_edges_x': [], 'c_edges_y': []}; keep = {k: [] for k in data}
    for i, s in enumerate(('qHP_pristine', 'Ca_qHP', 'Ba_qHP', 'qTP2_pristine', 'Ca_qTP2', 'Sr_qTP2')):
        P = {g.split('/')[-2]: DPT.strain_point((s, g))[2] for g in sorted(glob.glob(f'{C}/{DPT.SERIES[s]}/*/2_static'))}; z = P['eps_0']; n = z['n']; edge = {'n': (z['e'][:, n].argmin(), n), 'p': (z['e'][:, n - 1].argmax(), n - 1)}; m = s.split('_')[0] if 'pristine' not in s else 'none'; c = COL[m]; net = 'qTP2' if 'qTP2' in s else 'qHP'; assert len(P) == 9, (s, len(P)); x0 = 0.46 + 1.09 * i
        for r, (name, y0, h) in enumerate((('a_energy', 0.24, 0.92), ('b_edges_x', 1.24, 1.0), ('c_edges_y', 2.32, 1.0))):
            old = set(S.fig.get_children()); a = S.ax(x0, y0, 1.0, h); a.set_xlim(-1.25, 1.25); a.set_xticks([-1, 0, 1]); a.tick_params(labelbottom=r == 2, labelleft=i == 0); a.axhline(0, color=GRID, lw=0.7, zorder=0)
            for d in 'xy' if r == 0 else 'xy'[r - 1]:
                Q = sorted([v for k, v in P.items() if k == 'eps_0' or k[0] == d], key=lambda v: v['eps']); e = np.array([v['eps'] * 100 for v in Q]); assert len(Q) == 5
                if r == 0:
                    v = np.array([(q['E'] - z['E']) * 1000 / D.CAGES[net] for q in Q]); a.plot(t, np.polyval(np.polyfit(e, v, 2), t), color=c, lw=1.2, ls='-' if d == 'x' else (0, (3, 1.5)), zorder=3); a.scatter(e, v, s=13, marker='o' if d == 'x' else 'D', facecolor=c if d == 'x' else 'white', edgecolor=c, linewidth=0.8, zorder=5); data[name] += [dict(system=s, direction=d, strain_pct=round(u, 2), energy_meV_per_cage=round(w, 3)) for u, w in zip(e, v)]
                else:
                    for q in 'np':
                        ik, ib = edge[q]; f = lambda p: (p['e'][ik, ib] - 0.5 * (p['ref']['up'] + p['ref']['lo'])) * 1000; v = np.array([f(p) - f(z) for p in Q]); k = np.polyfit(e, v, 1); assert abs(k[0] / 10 - float(E1[s, d, q]['E1_vacmean_eV'])) < 1e-3, (s, d, q); a.plot(t, np.polyval(k, t), color=c, lw=1.2, ls='-' if q == 'n' else (0, (3, 1.5)), zorder=3)
                        a.scatter(e, v, s=13, marker='o' if q == 'n' else 'D', facecolor=c if q == 'n' else 'white', edgecolor=c, linewidth=0.8, zorder=5); data[name] += [dict(system=s, direction=d, carrier={'n': 'electrons', 'p': 'holes'}[q], strain_pct=round(u, 2), shift_of_band_edge_meV=round(w, 3)) for u, w in zip(e, v)]
            a.set_ylim(*((-6, 66) if r == 0 else (-62, 48))); a.set_yticks([0, 20, 40, 60] if r == 0 else [-40, 0, 40]); r == 0 and a.set_title(title(net, m)); i == 0 and a.set_ylabel(('Energy\n(meV/cage)', 'Band edge (meV),\nstrain along $x$', 'Band edge (meV),\nstrain along $y$')[r], linespacing=1.15); keep[name] += [k for k in S.fig.get_children() if k not in old]
    for (k, v), y in zip(data.items(), (0.11, 1.17, 2.25)): S.tag(0.02, y + (0.0 if k[0] == 'a' else 0.02), k[0]); S.parts[k] = (keep[k], v)
    S.text(0.46 + 3.22, 3.52, 'Strain (%)', ha='center', fontsize=7.5); b = S.ax(0.46, 3.58, 6.45, 0.14); b.axis('off')
    b.legend(handles=[Line2D([], [], color=TXT, lw=1.2, marker='o', ms=3.6, label='(a) along $x$; (b, c) electrons'), Line2D([], [], color=TXT, lw=1.2, ls=(0, (3, 1.5)), marker='D', ms=3.4, mfc='white', label='(a) along $y$; (b, c) holes')], ncol=2, loc='center', borderaxespad=0, columnspacing=1.6); S.save()


if __name__ == '__main__':
    for n in sys.argv[1:] or ['R1', 'R2', 'R3']: globals()[n]()
