#!/usr/bin/env python3
"""Figures S1-S9 of the Supporting Information, same style and tables as the figures of the paper.

    python3 figures/make_si_figures.py [S1 ... S9]          default: all          -> figures/paper/si
"""
import sys
WANT, sys.argv = sys.argv[1:], sys.argv[:1]
from make_paper_figures import *                                                         # noqa: E402,F403
from make_paper_figures import E, DP, PS                                                 # noqa: E402

SI = f'{OUT}/si'; DEEPH = {'iso': ('o', 'white', TXT, 'isolated cage'), 'qHP': ('s', DEEP, DEEP, 'qHP'), 'qTP2': ('^', '#8fb4dc', '#5b8fc4', 'qTP2')}; ORDER = ALK + AE + TM + TM4
host = lambda ax, x, y, h, s=20, **k: ax.scatter(x, y, s=s, marker=DEEPH[h][0], facecolor=DEEPH[h][1], edgecolor=DEEPH[h][2], linewidth=0.8, **({'zorder': 4} | k)); hkey = lambda hs: [Line2D([], [], ls='none', marker=DEEPH[h][0], ms=4.3, mfc=DEEPH[h][1], mec=DEEPH[h][2], mew=0.8, label=DEEPH[h][3]) for h in hs]


def S1():
    S = Sheet('figS1_binding_energies', 2.58, folder=SI)
    with S.panel('_binding') as out:
        a = S.ax(0.46, 0.30, 6.48, 2.02); a.axhspan(-3, 0, color=BLUE0, lw=0, zorder=0); a.axhline(0, color=INK, lw=0.7, zorder=1); xs = {m: i + 0.6 * sum(i >= k for k in (5, 10, 20)) for i, m in enumerate(ORDER)}
        for m, x in xs.items():
            v = BIND[m]; a.plot([x, x], [min(v.values()), max(v.values())], color=LIGHT, lw=1, zorder=2)
            for h in ('iso', 'qHP', 'qTP2'): h in v and host(a, x, v[h], h); out.append(dict(metal=m, host=h, binding_eV=round(v[h], 3) if h in v else 'not calculated'))
        a.set_xticks(list(xs.values())); a.set_xticklabels(ORDER); a.tick_params(axis='x', length=0); a.set_xlim(-0.8, xs['Cd'] + 0.8); a.set_ylim(-2.2, 7.2); a.set_ylabel('Binding energy (eV per metal)'); a.legend(handles=hkey(('iso', 'qHP', 'qTP2')), loc='upper left', handletextpad=0.2, labelspacing=0.3)
        for g, t in ((ALK, 'alkali'), (AE, 'alkaline earth'), (TM, '3$d$ and Zn'), (TM4, '4$d$ and Cd')): a.text((xs[g[0]] + xs[g[-1]]) / 2, 1.02, t, transform=a.get_xaxis_transform(), ha='center', va='bottom', fontsize=7)
        a.text(xs['Cd'] + 0.6, -1.95, 'stays in the cage', ha='right', color=DEEP, fontsize=6.5)
    S.save()


def S2():
    S = Sheet('figS2_ionization_and_networks', 4.62, folder=SI)
    for k, x, f, t in (('a', 0.46, 'fig3a_alkali_ionisation_cost', 'Alkali metals, one electron'), ('b', 2.80, 'fig3b_alkaline_earth_ionisation_cost', 'Alkaline-earth metals, two electrons')):
        with S.panel(f'{k}_cost') as out:
            S.tag(x - 0.44, 0.11, k); a = S.ax(x, 0.24, 1.80, 1.75); a.set_title(t); a.axhline(0, color=INK, lw=0.7, zorder=1); P, Q = [], []
            for r in rows_of(f'{HERE}/data/{f}.csv'):
                m, u, v, w = r['metal'], *[float(r[c]) for c in ('ionisation_cost_eV', 'binding_pbe_d3_eV', 'binding_pbe_only_eV')]; c = COL.get(m, MID); a.scatter(u, w, s=18, facecolor='white', edgecolor=c, linewidth=0.9, zorder=4); a.scatter(u, v, s=20, color=c, edgecolor='white', linewidth=0.5, zorder=5); P.append((u, max(v, w))); out.append(dict(metal=m, cost_of_ionization_eV=round(u, 3), binding_with_D3_eV=round(v, 3), binding_without_D3_eV=round(w, 3)))
                a.annotate(m, (u, max(v, w)), (0, 4), textcoords='offset points', ha='center', va='bottom', fontsize=6.5)
            a.set_xlabel('Ionization + cohesive energy (eV)'); k == 'a' and a.set_ylabel('Binding energy, isolated cage (eV)'); a.margins(0.12, 0.16); k == 'a' and a.legend(handles=[Line2D([], [], ls='none', marker='o', ms=4.2, color=TXT, label='with D3'), Line2D([], [], ls='none', marker='o', ms=4.2, mfc='white', mec=TXT, label='without D3')], loc='lower right', handletextpad=0.1, borderaxespad=0.2)
    with S.panel('c_networks') as out:
        S.tag(4.72, 0.11, 'c'); a = S.ax(5.16, 0.24, 1.80, 1.75); a.set_title('Change of the linking energy'); a.axhline(0, color=INK, lw=0.7, zorder=1); so = ALK + AE; R = {(r['metal'], r['host']): float(r['dE_poly_eV_per_cage']) for r in rows_of(f'{HERE}/data/fig4_polymerisation_effect.csv')}
        for i, m in enumerate(so):
            for h in ('qHP', 'qTP2'): v = R.get((m, h), R.get((m, 'qTP'))); host(a, i, v, h); out.append(dict(metal=m, network=h, change_of_linking_energy_eV_per_cage=round(v, 3)))
        a.axvline(4.5, color=GRID, lw=0.8, zorder=0); a.set_xticks(range(10)); a.set_xticklabels(so); a.tick_params(axis='x', length=0); a.set_xlim(-0.6, 9.6); a.set_ylabel('Change (eV/cage)'); a.legend(handles=hkey(('qHP', 'qTP2')), loc='lower left', handletextpad=0.1, borderaxespad=0.2)
    with S.panel('d_neutral') as out:
        S.tag(0.02, 2.50, 'd'); a = S.ax(0.46, 2.66, 3.0, 1.60); a.set_title('Be and Mg keep their electrons (PBE)'); N = rows_of(f'{EB}/neutral_metals.csv'); lab = []
        for i, r in enumerate(N):
            w, g, u, o = [float(r[k]) for k in ('width_of_filled_eV', 'gap_between_them_eV', 'width_of_first_empty_eV', 'width_of_first_empty_in_empty_network_eV')]; a.add_patch(plt.Rectangle((i - 0.3, -w), 0.6, w, fc=INK, lw=0, zorder=3)); a.add_patch(plt.Rectangle((i - 0.3, g), 0.6, u, fc='#aab1b9', lw=0, zorder=3)); lab.append(f'{r["metal"]}@{r["network"]}'); a.text(i, g + u + 0.03, f'{u:.2f} eV wide', fontsize=6, va='bottom', ha='center')
            out.append(dict(system=lab[-1], filled_metal_level_from_eV=round(-w, 3), filled_metal_level_to_eV=0, empty_network_band_from_eV=round(g, 3), empty_network_band_to_eV=round(g + u, 3), width_in_empty_network_eV=round(o, 3)))
        a.axhline(0, color=TXT, lw=0.6, ls=(0, (2, 2)), zorder=1); a.set_xticks(range(4)); a.set_xticklabels(lab); a.tick_params(axis='x', length=0); a.set_xlim(-0.5, 3.5); a.set_ylim(-0.42, 1.95); a.set_ylabel('Energy (eV)')
        a.text(-0.42, -0.33, 'black: $s$ level of the metal, filled', fontsize=6.2); a.text(-0.42, 1.80, 'gray: lowest band of the network, empty', fontsize=6.2, color=TXT)
    with S.panel('e_expected_gap') as out:
        S.tag(3.72, 2.50, 'e'); a = S.ax(4.16, 2.66, 2.80, 1.60); a.set_title('Gap expected from the empty network (PBE)'); a.axhline(0, color=INK, lw=0.7, zorder=1); x = 0; T = []
        for r in rows_of(f'{EB}/band_overlap.csv'):
            m, n, q = r['metal'], r['network'], r['filling_pct']; u, v = float(r['gap_expected_eV']), float(r['gap_calculated_eV']); a.plot([x - 0.32, x + 0.32], [u, u], color='#aab1b9', lw=3, zorder=3, solid_capstyle='butt'); a.scatter(x, v, s=22, marker=MK[m], color=COL[m], edgecolor='white', linewidth=0.5, zorder=5); T.append((x, m if q == '100' else f'{m}\n50%')); out.append(dict(network=n, metal=m, filling_pct=q, gap_expected_eV=u, gap_calculated_eV=v)); x += 1 + 0.5 * ((n, m, q) in (('qHP', 'Ba', '100'), ('qTP2', 'Ba', '100')))
        a.set_xticks([t for t, _ in T]); a.set_xticklabels([t for _, t in T]); a.tick_params(axis='x', length=0); a.set_ylim(-0.19, 0.27); a.set_ylabel('Gap (eV)'); [a.text(u, 0.96, t, transform=a.get_xaxis_transform(), ha='center', va='top', fontsize=6.5) for u, t in ((2, 'qHP, 100%'), (6.5, 'qTP2, 100%'), (9.5, 'qHP, 50%'))]; a.legend(handles=[Line2D([], [], color='#aab1b9', lw=3, label='expected')], loc='lower right', borderaxespad=0.2, handlelength=1.4)
    S.save()


def S3():
    S = Sheet('figS3_more_bands', 4.78, folder=SI)
    for i, (net, m, q) in enumerate((('qHP', 'Na', 100), ('qHP', 'Cs', 100), ('qHP', 'Sr', 100), ('qHP', 'Ba', 50), ('qTP2', 'Sr', 100))):
        with S.panel(f'{"abcde"[i]}_{m}_{net}_{q}') as out:
            x, y = 0.46 + (i % 3) * 2.32, 0.24 + (i // 3) * 2.42; S.tag(x - 0.44, y - 0.13, 'abcde'[i]); a = S.ax(x, y, 1.80, 1.86); r = next(r for r in rows_of(f'{EB}/band_overlap.csv') if (r['network'], r['metal'], r['filling_pct']) == (net, m, str(q))); overlay(a, net, m, q, out, title=f'{m}@{net}' + (', every second row' if q == 50 else ''))
            a.text(0.96, -0.5, f'{1000 * float(r["rms_taken_eV"]):.0f} meV', transform=a.get_yaxis_transform(), ha='right', va='center', fontweight='bold', color=COL[m], fontsize=7.5, zorder=9, bbox=dict(fc='white', ec='none', pad=0.6)); a.set_yticks([-1, -0.5, 0, 0.5, 1]); i % 3 == 0 and a.set_ylabel('Energy (eV)')
    b = S.ax(5.0, 2.9, 1.96, 0.9); b.axis('off'); b.legend(handles=[Line2D([], [], color='#dde0e4', lw=3.4, label='empty network'), Line2D([], [], color='#aab1b9', lw=3.4, label='empty network, bands that\ntake the electrons'), Line2D([], [], color=INK, lw=1.4, label='with metal (colored)')], loc='center left', handlelength=2.0, labelspacing=0.8)
    S.save()


def S4():
    S = Sheet('figS4_two_site_model', 2.50, folder=SI); x, tk, nm = path('qHP'); _, e0, n0 = E.path_bands(E.EMPTY['qHP']); a0, b0 = e0[:, n0], e0[:, n0 + 1]; up = lambda a, b, D: np.sqrt(((a - b) / 2) ** 2 + D * D / 4); H = {(r['network'], r['metal']): r for r in rows_of(f'{EB}/half_filling.csv')}
    for k, m, x0 in (('a', 'Ca', 0.46), ('b', 'Ba', 2.62)):
        with S.panel(f'{k}_{m}') as out:
            r = H['qHP', m]; D = float(r['D_eV']); _, e, n = E.path_bands(E.PATHS['qHP', m, 50]); S.tag(x0 - 0.44, 0.11, k); a = S.ax(x0, 0.24, 1.70, 1.75); a.set_title(f'{m} in every second row of qHP'); z = e[:, n - 1].max(); c = np.r_[e[:, n - 1], e[:, n]].mean() - np.r_[a0, b0].mean() - z
            for d, col, lw, ls in ((0, '#c5cad0', 2.6, '-'), (D, INK, 1.0, (0, (3, 1.6)))):
                for q in (-1, 1): a.plot(x, (a0 + b0) / 2 + q * up(a0, b0, d) + c, color=col, lw=lw, ls=ls, zorder=3 if not d else 6)
            for b in (n - 1, n): a.plot(x, e[:, b] - z, color=COL[m], lw=1.6, zorder=5)
            out += [dict(k_invA=round(u, 4), DFT_lower_eV=round(v, 4), DFT_upper_eV=round(w, 4), model_lower_eV=round(p, 4), model_upper_eV=round(q, 4)) for u, v, w, p, q in zip(x, e[:, n - 1] - z, e[:, n] - z, (a0 + b0) / 2 - up(a0, b0, D) + c, (a0 + b0) / 2 + up(a0, b0, D) + c)]
            [a.axvline(t, color=INK, lw=0.6, zorder=1) for t in tk[1:-1]]; a.set_xticks(tk); a.set_xticklabels(nm); a.tick_params(axis='x', length=0); a.set_xlim(0, x[-1]); a.set_ylim(-0.12, 0.52); a.set_yticks([0, 0.2, 0.4]); a.text(0.5, 0.955, f'$D$ = {D:.2f} eV, rms {1000 * float(r["rms_eV"]):.0f} meV', transform=a.transAxes, ha='center', va='top', fontsize=6.3, zorder=9, bbox=dict(fc='white', ec='none', pad=1)); k == 'a' and a.set_ylabel('Energy (eV)')
    with S.panel('c_gap_of_model') as out:
        n, k, e = E.RS.eigenval(E.RS.SYS['qTP2_pristine'][0]); n //= 2; N = [int(v) for v in [l.split() for l in open(f'{C}/{E.RS.SYS["qTP2_pristine"][0]}/KPOINTS').read().split('\n') if l.strip()][3][:2]]; g = np.full(N, np.nan)
        for q, v in zip(k, e[:, n]):
            for s in (1, -1): g[tuple(np.round(s * q[:2] * N).astype(int) % N)] = v
        f = lambda a, b, D: ((a + b) / 2 + up(a, b, D)).min() - ((a + b) / 2 - up(a, b, D)).max(); D = np.linspace(0, 0.45, 91); h = np.roll(g, (N[0] // 2, N[1] // 2), (0, 1)); S.tag(4.50, 0.11, 'c'); a = S.ax(4.94, 0.24, 2.02, 1.75); a.set_title('Gap of the model, half of the cages filled'); y1, y2 = [f(a0, b0, d) for d in D], [f(g, h, d) for d in D]
        a.axhline(0, color=INK, lw=0.7); a.plot(D, y1, color=DEEP, lw=1.6); a.plot(D, y2, color='#5b8fc4', lw=1.4, ls=(0, (4, 2))); out += [dict(D_eV=round(d, 3), qHP_rows_eV=round(u, 4), qTP2_checkerboard_upper_limit_eV=round(v, 4)) for d, u, v in zip(D, y1, y2)]
        for m in ('Ca', 'Ba'): r = H['qHP', m]; a.scatter(float(r['D_eV']), float(r['gap_DFT_PBE_eV']), s=24, marker=MK[m], color=COL[m], edgecolor='white', linewidth=0.5, zorder=5); a.annotate(f'{m}@qHP, DFT', (float(r['D_eV']), float(r['gap_DFT_PBE_eV'])), (4, -5), textcoords='offset points', fontsize=6.3, va='top')
        a.text(0.20, 0.30, 'qTP2, checkerboard\n(upper limit)', fontsize=6.3, ha='right', va='center', color='#3b6fa5', linespacing=1.2); a.text(0.375, 0.235, 'qHP, rows', fontsize=6.3, ha='left', va='center', color=DEEP); a.set_xlim(0, 0.48); a.set_xticks([0, 0.1, 0.2, 0.3, 0.4]); a.set_ylim(-0.15, 0.45); a.set_xlabel('Energy difference of the cages, $D$ (eV)'); a.set_ylabel('PBE gap (eV)')
    b = S.ax(0.46, 2.22, 3.86, 0.2); b.axis('off'); b.legend(handles=[Line2D([], [], color='#c5cad0', lw=2.6, label='model, $D$ = 0'), Line2D([], [], color=INK, lw=1.0, ls=(0, (3, 1.6)), label='model, fitted $D$'), Line2D([], [], color=COL['Ca'], lw=1.6, label='DFT, Ca'), Line2D([], [], color=COL['Ba'], lw=1.6, label='DFT, Ba')], ncol=4, loc='center', borderaxespad=0, columnspacing=1.2); S.save()


def S5():
    S = Sheet('figS5_fixed_relaxation_time', 4.70, folder=SI)
    for k, x, net, c, ser, xl in (('a', 0.46, 'qHP', 'n', [('qHP_pristine', 'none', 'xx', '-'), ('Ca_qHP_50pct', 'Ca', 'xx', (0, (3, 1.5))), ('Ba_qHP_50pct', 'Ba', 'xx', (0, (3, 1.5))), ('Ca_qHP', 'Ca', 'xx', '-'), ('Sr_qHP', 'Sr', 'xx', '-'), ('Ba_qHP', 'Ba', 'xx', '-')], 'Electrons (cm$^{-2}$)'), ('b', 3.92, 'qTP2', 'p', [('qTP2_pristine', 'none', 'xx', '-'), ('qTP2_pristine', 'none', 'yy', (0, (1.2, 1))), ('Ca_qTP2', 'Ca', 'yy', '-'), ('Sr_qTP2', 'Sr', 'yy', '-'), ('Ba_qTP2', 'Ba', 'yy', '-')], 'Holes (cm$^{-2}$)')):
        with S.panel(f'{k}_density_{net}') as out:
            S.tag(x - 0.44, 0.11, k); a = S.ax(x, 0.24, 2.96, 1.60); a.set_title(f'{net}, {"electrons along $x$" if c == "n" else "holes along $y$"}')
            for key, m, d, ls in ser:
                R = csv.DictReader(gzip.open(f'{C}/transport_screening_2026-12-25/btp2/btp2_{key}_rigid.csv.gz', 'rt')); q = np.array(sorted((abs(float(r['n2D_cm2'])), float(r[f'PF_teff_{d}_per_tau']) * 1e-10) for r in R if float(r['T']) == 300 and (float(r['n2D_cm2']) > 0) == (c == 'n') and 3e11 <= abs(float(r['n2D_cm2'])) <= 1.5e14)); a.plot(*q.T, color='#aab1b9' if m == 'none' else COL[m], lw=3 if m == 'none' else 1.4, ls=ls, zorder=2 if m == 'none' else 4, solid_capstyle='butt'); out += [dict(system=key, direction=d[0], n2D_cm2=u, PF_uW_cmK2=round(v, 4)) for u, v in q]
            a.set_xscale('log'); a.set_xlim(1e12, 1e14); a.set_ylim(0, (24, 36)[k == 'b']); a.set_xlabel(xl); k == 'a' and a.set_ylabel(PFL)
            a.legend(handles=[Line2D([], [], color='#aab1b9', lw=3, label='no metal' + (', $x$' if k == 'b' else ''))] + ([Line2D([], [], color='#aab1b9', lw=3, ls=(0, (1.2, 1)), label='no metal, $y$')] if k == 'b' else [Line2D([], [], color=TXT, lw=1.4, ls=(0, (3, 1.5)), label='every second row filled')]) + [Line2D([], [], color=COL[m], lw=1.4, label=m) for m in ('Ca', 'Sr', 'Ba')], loc='upper left', labelspacing=0.25, borderaxespad=0.3, handlelength=1.8)
    for k, x, net in (('c', 0.46, 'qHP'), ('d', 3.92, 'qTP2')):
        with S.panel(f'{k}_filling_{net}') as out:
            S.tag(x - 0.44, 2.44, k); a = S.ax(x, 2.57, 2.96, 1.60); a.set_title(f'{net}, best carrier density'); R = [r for r in FS if r['network'] == net]; pos = {0: 0, 25: 1, 50: 2, 75: 3, 100: 4}
            for q, u in pos.items():
                if not any(num(r['PF_n_300K_min']) is not None for r in R if int(r['filling_pct']) == q): pending(a, rect=(u - 0.42, 0, 0.84, 1), tr=a.get_xaxis_transform()); a.text(u, 0.5, 'pending', transform=a.get_xaxis_transform(), rotation=90, ha='center', va='center', color=TXT, fontsize=6, zorder=8, bbox=dict(fc='white', ec='none', pad=1.5))
            for r in R:
                m, q = r['metal'], int(r['filling_pct'])
                for c, sg in (('n', -1), ('p', 1)):
                    v = [num(r[f'PF_{c}_300K_{t}']) for t in ('min', 'max')]; u = pos[q] + sg * 0.21 + {'Ca': -0.12, 'Sr': 0, 'Ba': 0.12, 'none': 0}[m]; out.append(dict(network=net, metal=m, filling_pct=q, carrier=c, direction=r[f'{c}_direction'], PF_min=v[0] if v[0] is not None else 'pending', PF_max=v[1] if v[1] is not None else 'pending'))
                    if v[0] is not None: a.plot([u, u], v, color=COL[m], lw=1.1, zorder=3); a.scatter(u, sum(v) / 2, s=19, marker=MK[m], facecolor=COL[m] if c == 'n' else 'white', edgecolor=COL[m], linewidth=0.9, zorder=5, clip_on=False)
            a.set_xticks(range(5)); a.set_xticklabels(pos); a.set_xlim(-0.5, 4.5); a.set_ylim(0, 34); a.set_xlabel('Filled cages (%)'); k == 'c' and a.set_ylabel(PFL)
    b = S.ax(0.5, 4.50, 6.0, 0.16); b.axis('off'); b.legend(handles=[Line2D([], [], ls='none', marker=MK[m], ms=4.2, color=COL[m], label='no metal' if m == 'none' else m) for m in ('none', 'Ca', 'Sr', 'Ba')] + [Line2D([], [], ls='none', marker='o', ms=4.2, color=TXT, label='electrons'), Line2D([], [], ls='none', marker='o', ms=4.2, mfc='white', mec=TXT, label='holes')], ncol=6, loc='center', handletextpad=0.1, columnspacing=1.2, borderaxespad=0); S.save()


ROWS = [('qHP_pristine', 'n', 'x', 'qHP, electrons'), ('Ca_qHP', 'n', 'x', 'Ca@qHP, electrons'), ('Ba_qHP', 'n', 'x', 'Ba@qHP, electrons'), ('Ba_qHP_50pct', 'n', 'x', 'Ba@qHP 50%, electrons'), ('qHP_pristine', 'p', 'y', 'qHP, holes'), ('Ca_qHP', 'p', 'y', 'Ca@qHP, holes'), ('Ba_qHP', 'p', 'y', 'Ba@qHP, holes'),
        ('qTP2_pristine', 'n', 'y', 'qTP2, electrons'), ('Ca_qTP2', 'n', 'x', 'Ca@qTP2, electrons'), ('Sr_qTP2', 'n', 'x', 'Sr@qTP2, electrons'), ('qTP2_pristine', 'p', 'x', 'qTP2, holes'), ('Ca_qTP2', 'p', 'y', 'Ca@qTP2, holes'), ('Sr_qTP2', 'p', 'y', 'Sr@qTP2, holes')]


def S6():
    S = Sheet('figS6_relaxation_times', 3.10, folder=SI); lim = (len(ROWS) - 0.4, -0.6)
    wait = lambda a, i, x0, x1, log=False: (a.add_patch(plt.Rectangle((x0, i - 0.32), x1 - x0, 0.64, fc='white', ec=LIGHT, hatch='//////', lw=0, zorder=1)), a.text((x0 * x1) ** 0.5 if log else (x0 + x1) / 2, i, 'pending', ha='center', va='center', fontsize=6, color=TXT, zorder=6, bbox=dict(fc='white', ec='none', pad=0.8)))
    with S.panel('a_E1') as out:
        S.tag(0.02, 0.11, 'a'); a = S.ax(1.42, 0.24, 2.30, 2.45); a.set_title('Effective deformation potential')
        for i, (s, c, d, t) in enumerate(ROWS):
            r = DP.get((s, 'rigid', '300', c, d)); v = float(r['E1_eff_eV']) if r else None; r and a.barh(i, v, 0.62, color=COL[name(s)], lw=0, zorder=3) and a.text(v + 0.07, i, f'{v:.2f}', va='center', fontsize=6.3); r or wait(a, i, 0, 1.5); out.append(dict(structure=t, direction=d, E1_all_directions_eV=v or 'pending', E1_along_transport_eV=float(r['E1_eV']) if r else 'pending'))
        a.set_yticks(range(len(ROWS))); a.set_yticklabels([r[3] for r in ROWS]); a.tick_params(axis='y', length=0); a.set_ylim(*lim); a.set_xlim(0, 4.4); a.set_xlabel('$E_1$ (eV)')
    with S.panel('b_PF') as out:
        S.tag(3.90, 0.11, 'b'); a = S.ax(4.06, 0.24, 2.90, 2.45); a.set_title('Power factor at 300 K for two relaxation times')
        for i, (s, c, d, t) in enumerate(ROWS):
            m = name(s); f = pf_fix(s, c, d); y = gm(f); q = pf_dpt(s, c, d) if (s, 'hsek', '300', c, d) in DP else None
            if q: z = gm(q); a.plot([y, z], [i, i], color=tint(COL[m], 0.5), lw=1.8, zorder=2); a.scatter(z, i, s=26, marker=MK[m], color=COL[m], edgecolor='white', linewidth=0.5, zorder=5)
            else: wait(a, i, 60, 3000, True)
            a.scatter(y, i, s=20, marker=MK[m], facecolor='white', edgecolor=COL[m], linewidth=0.9, zorder=5); out.append(dict(structure=t, direction=d, PF_10fs_min=min(f), PF_10fs_max=max(f), PF_DPT_min=min(q) if q else 'pending', PF_DPT_max=max(q) if q else 'pending'))
        a.set_xscale('log'); a.set_xlim(5, 5000); a.set_ylim(*lim); a.set_yticks(range(len(ROWS))); a.set_yticklabels([]); a.tick_params(axis='y', length=0); a.set_xlabel(PFL); a.legend(handles=[Line2D([], [], ls='none', marker='o', ms=4.2, mfc='white', mec=TXT, label='τ = 10 fs'), Line2D([], [], ls='none', marker='o', ms=4.6, color=TXT, label='τ from DPT')], loc='lower right', handletextpad=0.1, borderaxespad=0.4)
    S.save()


def S7():
    S = Sheet('figS7_filling_patterns', 3.02, folder=SI)
    for i, net in enumerate(('qHP', 'qTP2')):
        for j, q in enumerate((25, 50, 75, 100)):
            k = 'abcdefgh'[i * 4 + j]
            with S.panel(f'{k}_{net}_{q}'): x, y = 0.02 + j * 1.74, 0.02 + i * 1.50; S.tag(x, y + 0.10, k); S.text(x + 0.98, y + 0.10, f'{net}, {q}%' + ('' if (net, q) in (('qHP', 50), ('qHP', 100), ('qTP2', 100)) else ' (start)'), ha='center', fontsize=7.5); picture(S.ax(x + 0.16, y + 0.24, 1.54, 1.18), f'{OUT}/vesta/pattern_{net}_{q}.png')
    S.save()


def S8():
    S = Sheet('figS8_ZT', 2.55, folder=SI); KL = [1, 3, 5, 10, 30, 100]; Z = rows_of(f'{C}/transport_screening_2026-12-25/data/zt_vs_kappaL.csv'); L = [('qHP_pristine', 'p', 'y', 'qHP, holes'), ('Ba_qHP', 'n', 'x', 'Ba@qHP, electrons'), ('qTP2_pristine', 'n', 'y', 'qTP2, electrons'), ('Ca_qTP2', 'p', 'y', 'Ca@qTP2, holes'), ('Sr_qTP2', 'p', 'y', 'Sr@qTP2, holes')]
    for i, (k, t, T) in enumerate((('a', 'τ = 10 fs, 300 K', '300'), ('b', 'τ = 10 fs, 700 K', '700'), ('c', 'τ from DPT, 700 K', '700'))):
        with S.panel(f'{k}_ZT') as out:
            x = 0.46 + i * 2.32; S.tag(x - 0.44, 0.11, k); a = S.ax(x, 0.24, 1.80, 1.75); a.set_title(t)
            for s, c, d, lab in L:
                v = np.array([[float(r[f'ZT_kappaL_{u}']) for u in KL] for r in Z if (r['system'], r['T_K'], r['carrier'], r['direction']) == (s, T, c, 2 * d)]) if k != 'c' else np.array([[float(DP[s, h, T, c, d][f'ZT_kappaL_{u}']) for u in KL] for h in ('rigid', 'hsek')]); assert len(v) == 2; w = np.sqrt(v[0] * v[1]); m = name(s); e = 'qTP2_p' in s
                a.plot(KL, w, color=COL[m], lw=1.4, ls=(0, (2.5, 1.5)) if e else '-', marker=MK[m], ms=4, mfc='white' if e else COL[m], mec=COL[m] if e else 'white', mew=0.7 if e else 0.5, zorder=3 if m == 'none' else 4, clip_on=False, label=lab); out += [dict(structure=lab, T_K=T, kappa_L_W_mK=u, ZT_min=round(p, 4), ZT_max=round(q, 4)) for u, p, q in zip(KL, v.min(0), v.max(0))]
            a.axhline(1, color=RED, lw=0.8, ls=(0, (3, 2)), zorder=2); a.set_xscale('log'); a.set_yscale('log'); a.set_xlim(0.9, 130); a.set_ylim(0.002, 30); a.set_xticks([1, 10, 100]); a.set_xticklabels(['1', '10', '100']); a.set_yticks([0.01, 0.1, 1, 10]); a.set_yticklabels(['0.01', '0.1', '1', '10']); a.set_xlabel('$\\kappa_{\\rm L}$ (W m$^{-1}$ K$^{-1}$)'); i == 0 and a.set_ylabel('$ZT$'); hs = a.get_legend_handles_labels()
    b = S.ax(0.3, 2.34, 6.5, 0.18); b.axis('off'); b.legend(*hs, ncol=5, loc='center', handlelength=1.8, columnspacing=1.1, handletextpad=0.4, borderaxespad=0); S.save()


def S9():
    S = Sheet('figS9_cage_weights', 5.0, folder=SI)
    W = rows_of(f'{C}/round9_2026-12-27/data/cage_weights_bands.csv'); A = rows_of(f'{C}/round9_2026-12-27/data/cage_weights_all_bands.csv')
    CAGE, EMPTY, MET = '#3b6ea5', '#cfd8e3', '#d4691f'
    with S.panel('a_ca_ba') as out:
        S.tag(0.02, 0.11, 'a'); a = S.ax(0.50, 0.38, 2.90, 1.75); sub = [r for r in W if r['metal'] in ('Ca', 'Ba')]
        for x, r in enumerate(sub):
            f, e, m = float(r['metal_cage_pct']), float(r['empty_cage_pct']), float(r['metal_atom_pct'])
            a.bar(x, f, 0.62, color=CAGE); a.bar(x, e, 0.62, bottom=f, color=EMPTY); a.bar(x, m, 0.62, bottom=f + e, color=MET)
            a.text(x, f / 2, f'{f:.0f}%', ha='center', va='center', color='white', fontsize=6.5); a.text(x, f + e / 2, f'{e:.0f}%', ha='center', va='center', color=TXT, fontsize=6.2); a.text(x, 101, f'metal {m:.1f}%', ha='center', va='bottom', color=TXT, fontsize=6.0)
            out.append(dict(system=f'{r["metal"]}@qHP 50%', band_role=r['role'], metal_cage_pct=round(f, 1), empty_cage_pct=round(e, 1), metal_atom_pct=round(m, 1)))
        a.set_xticks(range(len(sub))); a.set_xticklabels([f'{r["metal"]} {r["role"]}' for r in sub]); a.set_ylim(0, 112); a.set_ylabel('share of the projection (%)'); a.set_title('One filled and one empty cage', loc='left', fontsize=7.2)
        a.legend(handles=[plt.Rectangle((0, 0), 1, 1, fc=CAGE), plt.Rectangle((0, 0), 1, 1, fc=EMPTY), plt.Rectangle((0, 0), 1, 1, fc=MET)], labels=['metal-containing cage', 'empty cage', 'metal atom'], frameon=False, fontsize=5.8, ncol=3, loc='upper center', bbox_to_anchor=(0.5, -0.13), handlelength=1.2, columnspacing=1.0)
    with S.panel('b_na') as out:
        S.tag(3.68, 0.11, 'b'); a = S.ax(4.14, 0.38, 2.50, 1.75); sub = [r for r in W if r['metal'] == 'Na']
        for x, r in enumerate(sub):
            c1, c2, m = float(r['cage1_pct']), float(r['cage2_pct']), float(r['metal_atom_pct'])
            a.bar(x, c1, 0.55, color='#239b76'); a.bar(x, c2, 0.55, bottom=c1, color='#a9d8c9'); a.bar(x, m, 0.55, bottom=c1 + c2, color=MET)
            a.text(x, c1 / 2, f'{c1:.0f}%', ha='center', va='center', color='white', fontsize=6.5); a.text(x, c1 + c2 / 2, f'{c2:.0f}%', ha='center', va='center', color=TXT, fontsize=6.5); a.text(x, 102, 'metal 0%', ha='center', va='bottom', fontsize=6.2, color='#8a6d1f')
            out.append(dict(system='Na@qHP 100%', band_role=r['role'], cage1_pct=round(c1, 1), cage2_pct=round(c2, 1), metal_atom_pct=round(m, 1)))
        a.set_xticks(range(len(sub))); a.set_xticklabels([f'Na {r["role"]}' for r in sub]); a.set_ylim(0, 112); a.set_title('Both cages filled', loc='left', fontsize=7.2)
        a.legend(handles=[plt.Rectangle((0, 0), 1, 1, fc='#239b76'), plt.Rectangle((0, 0), 1, 1, fc='#a9d8c9'), plt.Rectangle((0, 0), 1, 1, fc=MET)], labels=['cage 1', 'cage 2', 'metal atom'], frameon=False, fontsize=5.8, ncol=3, loc='upper center', bbox_to_anchor=(0.5, -0.13), handlelength=1.2, columnspacing=1.0)
    COL9 = {'Ca@qHP 50%': COL['Ca'], 'Ba@qHP 50%': COL['Ba'], 'Na@qHP 100%': COL['Na']}
    for k, col, title, key, yl in (('c_cage', 'cage1_pct', 'Cage 1', 'cage1_pct', 'share on cage 1 (%)'), ('d_metal', 'metal_atom_pct', 'Metal atom', 'metal_atom_pct', 'share on the metal atom (%)')):
        with S.panel(k) as out:
            x0 = 0.52 if k == 'c_cage' else 3.90; S.tag(x0 - 0.44, 2.60, k[0]); a = S.ax(x0, 2.84, 2.90, 1.80)
            for lab, c in COL9.items():
                q = sorted([r for r in A if r['label'] == lab], key=lambda r: int(r['band_offset']))
                a.plot([int(r['band_offset']) for r in q], [float(r[key]) for r in q], 'o-', color=c, ms=2.8, lw=1.1, label=lab); out += [dict(system=lab, band_offset=int(r['band_offset']), share_pct=round(float(r[key]), 2)) for r in q]
            a.axvline(0, color=GRID, lw=0.7, ls='--'); a.axvline(1, color=GRID, lw=0.7, ls='--'); a.set_xlabel('Band offset from the VBM (0 = VBM, 1 = CBM)'); a.set_ylabel(yl); a.set_title(title, loc='left', fontsize=7.2); a.set_ylim(0, 116 if k == 'c_cage' else 15)
            if k == 'c_cage': a.legend(frameon=False, fontsize=5.8, loc='upper center', ncol=3, handletextpad=0.2, columnspacing=1.0)
            else: a.text(9.5, 13.0, 'max Na 13.2%', fontsize=5.8, ha='right', color=COL['Na'])
    S.save()


if __name__ == '__main__':
    for n in WANT or [f'S{i}' for i in range(1, 10)]: globals()[n]()
