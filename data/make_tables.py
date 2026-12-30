#!/usr/bin/env python3
"""Summary tables of the whole project: one CSV per quantity, one Excel workbook, and the list of columns.
    python3 data/make_tables.py          (a few seconds; needs numpy, and openpyxl for the workbook)

Energies, geometries, gaps and vibrations are read from the raw VASP output in calculations/ and compared with the
tables of the single rounds (every difference is printed).  Transport numbers come from the BoltzTraP2 result tables.
Do not edit the CSV files by hand: correct the source, then run this script again.
"""
import csv, gzip, os, re, sys, zipfile
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); C = f'{ROOT}/calculations'
sys.path.insert(0, f'{C}/pilot_2026-11-18/scripts'); sys.dont_write_bytecode = True
import analyze_pilot as ap                                                       # geometry functions used in every round
PIL, R2, R3A, R3B, R4, R5, R6, R7, R8, R10, R11 = ('pilot_2026-11-18', 'round2_2026-11-19', 'round3a_2026-11-23', 'round3b_2026-12-04',
    'round4_2026-12-14', 'round5_2026-12-18', 'round6_2026-12-21', 'round7_2026-12-25', 'round8_2026-12-26', 'round10_2026-12-29', 'round11_2026-12-30')
SCREEN, DPT, EMPTY = 'transport_screening_2026-12-25', 'transport_dpt_2026-12-25', 'empty_band_prediction_2026-12-26'
FAMILY = {'alkali': 'Li Na K Rb Cs', 'alkaline earth': 'Be Mg Ca Sr Ba', '3d': 'Sc Ti V Cr Mn Fe Co Ni Cu Zn', '4d': 'Y Zr Nb Mo Tc Ru Rh Pd Ag Cd'}
METALS = [m for f in FAMILY.values() for m in f.split()]; GIVES = {**dict.fromkeys(('Na', 'Cs'), 1), **dict.fromkeys(('Ca', 'Sr', 'Ba'), 2)}
CAGES = {'isolated C60': 1, 'qHP': 2, 'qTP2': 1}
rows = lambda p: list(csv.DictReader(open(p)))
num = lambda x: float(x) if x not in ('', None) else None
CHECKED, BAD = [], []


def same(what, a, b, tol):
    CHECKED.append(what)
    if (a is None) != (b is None) or (a is not None and abs(a - b) > tol): BAD.append(f'{what}: {a} here, {b} in the older table')


def read(folder, name):
    p = f'{C}/{folder}/{name}'
    for q in (p, p + '.gz'):
        if os.path.exists(q): return (gzip.open(q, 'rt', errors='replace') if q.endswith('.gz') else open(q, errors='replace')).read()


# ------------------------------------------------------------------ raw VASP output
D3B = {r['path']: r for r in rows(f'{C}/{R3B}/data/round3b_d3_energies.csv')}     # OUTCAR files of this round are in the Release


def energies(folder):
    """E0 (sigma -> 0) and the D3 part of it, last ionic step"""
    if folder.startswith(R3B):
        r = D3B[folder.split('/calculations/')[1]]; return float(r['E0_eV']), float(r['E_D3_eV'])
    t = read(folder, 'OUTCAR'); d = re.findall(r'Edisp \(eV\)\s*(-?\d+\.\d+)', t)
    return float(re.findall(r'energy\(sigma->0\) =\s*(-?\d+\.\d+)', t)[-1]), float(d[-1]) if d else None


def geometry(folder, host):
    lat, _, _, _, blocks = ap.read_structure(ap.Path(f'{C}/{folder}/CONTCAR')); L = np.linalg.norm(lat, axis=1); o = {}
    if host == 'bulk metal': return dict(a_A=L[0], b_A=L[1], c_A=L[2])
    if host != 'isolated C60': o = dict(a_A=L[0], b_A=L[1], area_per_cage_A2=abs(np.cross(lat[0], lat[1])[2]) / CAGES[host])
    n, coord, bonds = ap.carbon_network(blocks['C'], lat); o.update(longest_CC_A=bonds.max(), n_CC_bonds=n)
    env = [ap.metal_environment(blocks['C'], lat, x) for s, b in blocks.items() if s != 'C' for x in b]
    if env: o.update(metal_offset_A=np.mean([e['disp'] for e in env]), shortest_MC_A=min(e['mc_min'] for e in env))
    return o


def eigenvalues(folder):
    L = read(folder, 'EIGENVAL').split('\n'); nel, nk, nb = (int(float(x)) for x in L[5].split()[:3]); i, k, e = 6, [], []
    for _ in range(nk):
        while not L[i].strip(): i += 1
        k.append([float(x) for x in L[i].split()[:2]]); e.append([float(L[i + 1 + j].split()[1]) for j in range(nb)]); i += nb + 1
    return nel, np.array(k), np.array(e)


POINT = {(0, 0): 'Γ', (.5, 0): 'X', (0, .5): 'Y', (.5, .5): 'U'}


def where(k):
    k = tuple(round(abs(x) + 0., 3) for x in k); return POINT.get(k, '({:g}, {:g})'.format(*k))


def gap(folder):
    """gap (negative: the bands overlap), direct gap, and the places of the band edges"""
    nel, k, e = eigenvalues(folder); v, c = e[:, nel // 2 - 1], e[:, nel // 2]
    return c.min() - v.max(), (c - v).min(), where(k[v.argmax()]), where(k[c.argmin()])


def modes(folder):
    """frequencies of the metal atoms and the share of the motion that is perpendicular to the sheet"""
    t = read(folder, 'OUTCAR'); L = t[t.index('Eigenvectors and eigenvalues of the dynamical matrix'):].split('Eigenvectors after division')[0].split('\n'); out = []
    for i, l in enumerate(L):
        f = re.match(r'\s*\d+ (f  |f/i)\s*=\s*([\d.]+) THz', l)
        if not f: continue
        v = []
        for q in L[i + 2:]:
            if len(q.split()) != 6: break
            v.append([float(x) for x in q.split()[3:]])
        v = np.array(v) ** 2; out.append(((-1 if f[1] == 'f/i' else 1) * float(f[2]), v[:, 2].sum() / v.sum()))
    return sorted(out)


# ------------------------------------------------------------------ 02  every finished relaxation, and 01  binding energies
def relaxations():
    out = []
    for r in rows(f'{C}/CALCULATION_INDEX.csv'):
        stage, p = r['path'].split('/')[0], r['path']
        if r['status'] != 'ok' or r['task'] != 'structure relaxation' or 'cation' in p: continue
        if stage == R10 and not (p.endswith('39_Y_qHP_100pct/1_relax') or p.endswith('40_Y_qTP2_100pct/1_relax')): continue
        if stage == R11 and not p.endswith('41_Sc_qHP_100pct/1_relax'): continue
        if not (stage in (PIL, R2, R3A, R3B, R10, R11) or '4d_isolated' in p or 'filling_50pct' in p): continue
        host = {'bulk': 'bulk metal', 'isolated': 'isolated C60'}.get(r['host'], r['host']); m = r['metal'] or 'none'
        s = re.search(r'(\d)unpaired|(high|low)_spin|(nonmagnetic)', p)
        start = (f'{s[1]} unpaired' if s[1] else f'{s[2]} spin' if s[2] else 'nonmagnetic') if s else ''
        e, d = energies(p); text = open(f'{C}/{p}/POSCAR').read().split('\n'); n = dict(zip(text[5].split(), map(int, text[6].split())))
        o = dict(metal=m, host=host, filling_pct=num(r['filling_pct']) if host in ('qHP', 'qTP2') else None, spin_start=start, n_metal=n.get(m, 0), E0_eV=e, E_D3_eV=d)
        o.update(geometry(p, host)); o.update(moment_uB=round(num(r['mag_uB']), 2) + 0. if r['mag_uB'] else None, Fmax_eV_A=num(r['fmax_eVA']), folder='calculations/' + p); out.append(o)
    key = lambda o: (o['metal'], o['host'], o['filling_pct'])
    low = {}
    for o in out: low[key(o)] = min(low.get(key(o), 1e9), o['E0_eV'])
    for o in out: o['above_lowest_eV'] = o['E0_eV'] - low[key(o)]; o['lowest'] = 'yes' if o['above_lowest_eV'] == 0 else 'no'
    order = {m: i for i, m in enumerate(['none'] + METALS)}; hosts = ['bulk metal', *CAGES]
    return sorted(out, key=lambda o: (order[o['metal']], hosts.index(o['host']), o['filling_pct'] or 0, o['above_lowest_eV']))


OPEN_QHP = {r['metal']: r for r in rows(f'{C}/polymerisation_rigid_band_2026-12-25/data/open_networks.csv')}            # metals without a value on qHP


def binding(S):
    low = {(o['metal'], o['host']): o for o in S if o['lowest'] == 'yes' and o['filling_pct'] in (None, 0, 100)}
    EXP = {r['metal']: r for r in rows(f'{HERE}/sources/elements_experiment.csv')}; out = []
    why = {r['metal']: r for r in rows(f'{C}/{R3B}/data/round3b_per_metal.csv')}
    for f, ms in FAMILY.items():
        for m in ms.split():
            o = dict(metal=m, group=f); B = low[m, 'bulk metal']; note = []
            for tag, part in (('', lambda x: x['E0_eV']), ('_noD3', lambda x: x['E0_eV'] - x['E_D3_eV'])):
                for h, n in CAGES.items():
                    x = low.get((m, h)); s = {'isolated C60': 'C60'}.get(h, h)
                    o[f'binding_{s}{tag}_eV'] = (part(x) - part(low['none', h])) / x['n_metal'] - part(B) / B['n_metal'] if x else None
            have = {h: o[f'binding_{h}_eV'] for h in ('C60', 'qHP', 'qTP2') if o[f'binding_{h}_eV'] is not None}
            q = None if 'qHP' in have else OPEN_QHP[m]                          # no value on qHP: does the estimate leave a chance?
            o['best_host'] = min(have, key=have.get); o['stays'] = 'yes' if min(have.values()) < 0 else 'undecided' if q and q['needs_a_calculation'] == 'yes' else 'no'
            if q: o['estimate_qHP_low_eV'], o['estimate_qHP_high_eV'] = num(q['estimate_qHP_low_eV']), num(q['estimate_qHP_high_eV'])
            for h in ('qHP', 'qTP2'):
                o[f'linking_{h}_eV_per_cage'] = o[f'binding_{h}_eV'] - o['binding_C60_eV'] if h in have and 'C60' in have else None
                if h not in have: note.append(f'{h}: ' + ('not calculated' if f == '4d' else f'{why[m][f"n_{h}_total"]} runs, none converged'))
            if 'C60' not in have: note.append(f'C60: {why[m]["n_iso_total"]} runs, none converged')
            x = low.get((m, 'isolated C60')); o['moment_C60_uB'] = (x['moment_uB'] or 0.) if x else None
            for h, s in (('isolated C60', 'C60'), ('qHP', 'qHP'), ('qTP2', 'qTP2')): o[f'offset_{s}_A'] = low[m, h]['metal_offset_A'] if (m, h) in low else None
            e = EXP[m]; o['cohesive_exp_eV'] = num(e['cohesive_energy_eV'])
            if e['ionization_1_eV']: o['ionization_cost_eV'] = o['cohesive_exp_eV'] + sum(num(e[k]) or 0 for k in ('ionization_1_eV', 'ionization_2_eV'))
            o['note'] = '; '.join(note); out.append(o)
    return out


def check_binding(B, S):
    B = {b['metal']: b for b in B}
    for f in (f'{R3A}/data/round3a_per_metal.csv', f'{R3B}/data/round3b_per_metal.csv', f'{R4}/data/4d_isolated_per_metal.csv'):
        for r in rows(f'{C}/{f}'):
            for h, k in (('C60', 'iso'), ('qHP', 'qHP'), ('qTP2', 'qTP2')):
                if r.get(f'binding_{k}'): same(f'binding {r["metal"]} {h}', B[r['metal']][f'binding_{h}_eV'], num(r[f'binding_{k}']), 2e-6)
                if r.get(f'poly_{k}'): same(f'linking {r["metal"]} {h}', B[r['metal']][f'linking_{h}_eV_per_cage'], num(r[f'poly_{k}']) / CAGES[h], 2e-6)
    for r in rows(f'{ROOT}/figures/data/fig2_binding_energy_series.csv'): same(f'figure: binding {r["metal"]} {r["host"]}', B[r['metal']][f'binding_{r["host"].replace("iso", "C60")}_eV'], num(r['binding_eV']), 1e-3)
    for r in rows(f'{ROOT}/figures/data/fig5_metal_position.csv'): same(f'figure: position {r["metal"]} {r["host"]}', B[r['metal']][f'offset_{r["host"].replace("iso", "C60")}_A'], num(r['displacement_A']), 6e-3)
    for f, m_ in (('fig3a_alkali_ionisation_cost', 'binding_pbe_only_eV'), ('fig3b_alkaline_earth_ionisation_cost', 'binding_pbe_only_eV')):
        for r in rows(f'{ROOT}/figures/data/{f}.csv'):
            same(f'figure: no D3 {r["metal"]}', B[r['metal']]['binding_C60_noD3_eV'], num(r[m_]), 1e-4); same(f'figure: cost {r["metal"]}', B[r['metal']]['ionization_cost_eV'], num(r['ionisation_cost_eV']), 1e-3)
    for r in rows(f'{ROOT}/figures/paper/data/fig1d_price_and_gain.csv'): same(f'figure: cohesive energy {r["metal"]}', B[r['metal']]['cohesive_exp_eV'], num(r['cohesive_energy_exp_eV']), 1e-9)


# ------------------------------------------------------------------ networks: folders of the electronic calculations
T1 = f'{R4}/calculations/transport_stage1'; A7 = f'{R7}/calculations/electronic/A_qTP2_%s_full_filling'; F5 = f'{R5}/calculations/filling_50pct/%s_qHP_50pct'
H5, H6 = f'{R5}/calculations/transport_stage2/hse_gap', f'{R6}/calculations/hse_gap'
NET = {('qHP', 'none', 0): ('qHP_pristine', f'{T1}/qHP_pristine/1_scf', f'{T1}/qHP_pristine/2_bands', f'{T1}/qHP_pristine/3_dense_dos_boltztrap', f'{H6}/qHP_pristine'),
       ('qTP2', 'none', 0): ('qTP2_pristine', f'{T1}/qTP2_pristine/1_scf', f'{T1}/qTP2_pristine/2_bands', f'{T1}/qTP2_pristine/3_dense_dos_boltztrap', f'{T1}/qTP2_pristine/5_hse_gap_optional')}
for m in ('Na', 'Cs', 'Ca', 'Sr', 'Ba'):
    NET['qHP', m, 100] = (f'{m}_qHP', f'{T1}/{m}_qHP/1_scf', f'{T1}/{m}_qHP/2_bands', f'{T1}/{m}_qHP/3_dense_dos_boltztrap', f'{H5}/{m}_qHP' if GIVES[m] == 2 else None)
for m in ('Ca', 'Sr', 'Ba'): NET['qTP2', m, 100] = (f'{m}_qTP2', *(f'{A7 % m}/{s}' for s in ('1_scf', '2_bands', '3_dense_dos_boltztrap', '4_hse_gap')))
for m, b in (('Ca', f'{R7}/calculations/stage4/Ca_qHP_50pct_bands'), ('Ba', f'{R6}/calculations/bands/Ba_qHP_50pct')):
    NET['qHP', m, 50] = (f'{m}_qHP_50pct', f'{F5 % m}/2_scf', b, f'{F5 % m}/3_dense_dos_boltztrap', f'{H6}/{m}_qHP_50pct')
NET['qHP', 'Y', 100] = ('Y_qHP', f'{R10}/calculations/39_Y_qHP_100pct/2_scf', None, f'{R10}/calculations/39_Y_qHP_100pct/3_dense', None)
NET['qHP', 'Sc', 100] = ('Sc_qHP', f'{R11}/calculations/41_Sc_qHP_100pct/2_scf', None, f'{R11}/calculations/41_Sc_qHP_100pct/3_dense', None)
NET['qTP2', 'Na', 100] = ('Na_qTP2', f'{R11}/calculations/35_Na_qTP2_100pct/2_scf', None, f'{R11}/calculations/35_Na_qTP2_100pct/3_dense', None)
KEY = {v[0]: k for k, v in NET.items()}
ident = lambda s: dict(zip(('network', 'metal', 'filling_pct'), KEY[s]))
sys.path.insert(0, f'{C}/{DPT}/scripts'); from run_dpt import SERIES                                                           # strain series that are finished    # noqa: E402
STRAINED = {KEY[k]: v for k, v in SERIES.items()}; ALKALI = ('Li', 'Na', 'K', 'Rb', 'Cs'); GIVES.update(dict.fromkeys(ALKALI, 1), Sc=3, Y=3)
ORDER = ['none', *ALKALI, 'Ca', 'Sr', 'Ba', 'Sc', 'Y']; where_net = lambda k: (list(CAGES).index(k[0]), ORDER.index(k[1]), k[2])
# every structure that has to be compared: both empty networks, every metal in the networks where it stays (partly filled for two electrons per
# metal atom), and the networks in which nobody knows yet whether the metal stays
EVERY = [(n, 'none', 0) for n in ('qHP', 'qTP2')] + [('qHP', m, 100) for m in ALKALI] + [('qTP2', m, 100) for m in ALKALI[1:]] + [(n, m, p) for n in ('qHP', 'qTP2') for m in ('Ca', 'Sr', 'Ba') for p in (25, 50, 75, 100)] + [('qHP', 'Y', 100), ('qHP', 'Sc', 100)]
UNDECIDED = []
PACKAGE = 'inputs/stability_and_L1'; LATER = 'inputs/later_checks'; STEPS = {'1_relax': 'relaxation', '1b_spin': 'spin state', '3_dense': 'bands', '4_vibration': 'metal vibrations', '5_hse_gap': 'HSE06 gap', '6_strain': 'strain series'}


def tasks():
    """(number, network, metal, filling, steps, inputs) of everything that has no result yet"""
    out = []
    for top, d in [(top, d) for top in (PACKAGE, LATER) for d in sorted(os.listdir(f'{ROOT}/{top}'))]:
        m = re.fullmatch(r'(\d\d)_([A-Z][a-z]?)_(qHP|qTP2)_(?:(\d+)pct|spin)(_\w+)?', d)
        if m and not (top == PACKAGE and int(m[1]) in (8, 31, 35, 39, 40, 41)): out.append((int(m[1]), m[3], m[2], int(m[4] or 100), open(f'{ROOT}/{top}/{d}/steps.txt').read().split() if m[4] else ['spin'], f'{top}/{d}'))
    return sorted(out)


TASKS = tasks()


def pending():
    out = []
    for n, net, m, pct, st, folder in TASKS:
        assert os.path.exists(f'{ROOT}/{folder}'), folder; k = (net, m, pct)
        if n in (6, 7): what, why = 'relaxation, bands', 'does the 50 % gap depend on the arrangement: ' + {6: 'zigzag chains', 7: 'double rows'}[n]
        elif st == ['spin']: what, why = 'spin state, HSE06', 'is Na@qHP an insulator with one electron fixed on every cage: ' + folder.split('_spin_')[1]
        elif k in UNDECIDED: what, why = 'relaxation' + ', spin state' * ('1b_spin' in st) + '; bands and vibrations if the metal stays', 'stability: does the metal stay'
        else:
            what = ', '.join(v for s, v in STEPS.items() if s in st)
            why = '; '.join(t for t, s in (('stability', ('1_relax', '4_vibration')), ('level-1 transport', ('3_dense', '5_hse_gap', '6_strain'))) if set(s) & set(st))
        large = open(f'{ROOT}/{folder}/1_relax/POSCAR').read().split('\n')[6].split() if os.path.exists(f'{ROOT}/{folder}/1_relax/POSCAR') else [0]; large = sum(map(int, large)) > 200
        batch = 'later' if folder.startswith(LATER) else 'on hold' if large else 'now'
        out.append(dict(task=n, batch=batch, network=net, metal=m, filling_pct=pct, calculation=what, gives=why, inputs=folder))
    return out


def steps(k, folders):
    """state of every step of one structure: done, the task that does it, or why it is not needed"""
    mine = [t for t in TASKS if t[1:4] == k and t[5].startswith(PACKAGE)]; to = lambda s: next(('task %02d' % t[0] for t in mine if s in t[4]), None); metal = k[1] in (*ALKALI, 'Sc', 'Y'); o = {}
    for col, s in (('step_relaxation', '1_relax'), ('step_vibrations', '4_vibration'), ('step_bands', '3_dense'), ('step_HSE06', '5_hse_gap'), ('step_strain', '6_strain')):
        o[col] = 'done' if folders.get(s) else to(s) or ('no metal' if k[1] == 'none' and s == '4_vibration' else 'not needed: no gap' if metal and s in ('5_hse_gap', '6_strain') else 'from neighbouring fillings' if s == '5_hse_gap' and k[2] in (25, 75) else 'missing')
    assert 'missing' not in o.values(), (k, o); return o


# ------------------------------------------------------------------ folders with the raw files of every structure
def sources(S, V):
    low = {(o['host'], o['metal'], int(o['filling_pct'] or 0)): o for o in S if o['lowest'] == 'yes' and o['host'] in ('qHP', 'qTP2')}; vib = {(o['network'], o['metal'], o['filling_pct']): o['folder'] for o in V}; out = {}
    for k in EVERY + UNDECIDED:
        r = low.get(k); f = {'1_relax': r and r['folder'], '4_vibration': vib.get(k)}
        if k in NET: f.update({s: 'calculations/' + v for s, v in zip(('2_scf', 'bands', '3_dense', '5_hse_gap'), NET[k][1:]) if v})
        if k in STRAINED: f['6_strain'] = 'calculations/' + STRAINED[k]
        out[k] = {s: v for s, v in f.items() if v}
        for v in out[k].values(): assert os.path.isdir(f'{ROOT}/{v}'), v
    return out


# ------------------------------------------------------------------ 04  gaps
def gaps():
    SC = {r['system']: r for r in rows(f'{C}/{SCREEN}/data/scissors.csv')}; out = []
    for k in sorted(NET, key=where_net):
        s, scf, path, dense, hse = NET[k]; o = ident(s); r = SC.get(s, {}); o['electrons_per_cage'] = GIVES.get(k[1], 0) * k[2] / 100
        o['gap_PBE_path_eV'] = gap(path)[0] if path else None; g = gap(dense) if eigenvalues(dense)[0] % 2 == 0 else (None,) * 4; o['gap_PBE_dense_eV'] = g[0]          # odd number of electrons per cell: the top band is half full, there is no gap to give
        if r: same(f'PBE gap {s}', g[0], num(r['gap_PBE_dense_eV']), 1e-4); o['gap_PBE_at_HSE_points_eV'] = num(r['gap_PBE_same_k_eV'])
        if hse:
            h = gap(hse); o.update(gap_HSE06_eV=h[0], direct_gap_HSE06_eV=h[1], VBM_at=h[2], CBM_at=h[3], gap_HSE06_interpolated_eV=num(r['gap_HSE_interpolated_dense_eV'])); same(f'HSE06 gap {s}', h[0], num(r['gap_HSE_mesh_eV']), 6e-4)
        else: o.update(VBM_at=g[2], CBM_at=g[3])
        o['kind'] = 'metal in PBE' if not hse else 'semiconductor' if min(h[0], o['gap_HSE06_interpolated_eV']) >= 0.2 else 'borderline (0.2 eV)' if h[0] >= 0.2 else 'gap below 0.2 eV'
        o['folder_PBE'], o['folder_HSE06'] = f'calculations/{dense}', f'calculations/{hse}' if hse else 'not calculated'; out.append(o)
    return out


# ------------------------------------------------------------------ 07  power factor and ZT
HSE = {'rigid': 'rigid shift', 'hsek': 'k-dependent'}; Q = {'n': 'electrons', 'p': 'holes'}; KL = (1, 3, 5, 10, 30, 100)


def transport():
    ZT = {(r['system'], r['hse_treatment'], r['T_K'], r['carrier'], r['direction']): r for r in rows(f'{C}/{SCREEN}/data/zt_vs_kappaL.csv')}; out = []
    for r in rows(f'{C}/{SCREEN}/data/power_factor_summary.csv'):
        z = ZT[r['system'], r['hse_treatment'], r['T_K'], r['carrier'], r['direction']]; same('power factor ' + ' '.join(list(r.values())[:6]), num(r['PF_uW_cmK2_tau1e_14']), num(z['PFmax_uW_cmK2']), 1e-9)
        out.append(dict(**ident(r['system']), relaxation_time='fixed 10 fs', hse_correction=HSE[r['hse_treatment']], T_K=num(r['T_K']), carrier=Q[r['carrier']], direction=r['direction'][0], PF_uW_cmK2=num(r['PF_uW_cmK2_tau1e_14']), S_uV_K=num(r['S_uVK']),
                        density_cm2=abs(num(r['n2D_cm2'])), tau_fs=10., kappa_e_W_mK=num(z['kappa_e_at_PFmax_W_mK']), **{f'ZT_at_kappaL_{k}': num(z[f'ZT_kappaL_{k}']) for k in KL}))
    for r in rows(f'{C}/{DPT}/data/dpt_summary.csv'):
        out.append(dict(**ident(r['system']), relaxation_time='DPT', hse_correction=HSE[r['hse_treatment']], T_K=num(r['T_K']), carrier=Q[r['carrier']], direction=r['direction'], PF_uW_cmK2=num(r['PF_uW_cmK2']), S_uV_K=num(r['S_uVK']),
                        density_cm2=abs(num(r['n2D_cm2'])), tau_fs=num(r['tau_eff_at_PFmax_s']) * 1e15, kappa_e_W_mK=num(r['kappa_e_W_mK']), **{f'ZT_at_kappaL_{k}': num(r[f'ZT_kappaL_{k}']) for k in KL}))
    return sorted(out, key=lambda o: (where_net((o['network'], o['metal'], o['filling_pct'])), o['relaxation_time'] != 'DPT', o['T_K'], o['carrier'], o['direction'], o['hse_correction'] != 'rigid shift'))


# ------------------------------------------------------------------ 09  vibrations of the metal atoms
def vibrations(S):
    out = []; OFF = {(o['metal'], o['host'], int(o['filling_pct'] or 0)): o['metal_offset_A'] for o in S if o['lowest'] == 'yes' and o['metal'] != 'none' and o['host'] in ('qHP', 'qTP2')}
    old = {}
    for r in rows(f'{C}/{R4}/data/transport_hessian.csv'): old.setdefault(r['system'], []).append(num(r['freq_thz']))
    for r in rows(f'{C}/{R8}/data/hessian_qTP2.csv'): old.setdefault(r['system'], []).append(num(r['freq_THz']))
    ITEMS = [('qHP', m, f'{T1}/{m}_qHP/4_metal_hessian', 100) for m in ('Na', 'Cs', 'Ca', 'Sr', 'Ba')] + [('qTP2', m, f'{R8}/calculations/hessian/{m}_qTP2/vasp', 100) for m in ('Ca', 'Sr', 'Ba')]
    ITEMS += [('qHP', 'Y', f'{R10}/calculations/39_Y_qHP_100pct/4_vibration', 100), ('qHP', 'Ba', f'{R10}/calculations/08_Ba_qHP_50pct/4_vibration', 50), ('qHP', 'Sc', f'{R11}/calculations/41_Sc_qHP_100pct/4_vibration', 100), ('qTP2', 'Na', f'{R11}/calculations/35_Na_qTP2_100pct/4_vibration', 100)]
    for net, m, f, pct in ITEMS:
        M = modes(f); assert len(M) == 3 * round(CAGES[net] * pct / 100), (f, len(M))
        oldkey = f'{m}_{net}' if pct == 100 else None; oldv = sorted(old[oldkey]) if oldkey in old else []
        for i, (v, z) in enumerate(M):
            if oldv: same(f'mode {m}@{net} {i + 1}', v, oldv[i], 3e-4)
            out.append(dict(network=net, metal=m, filling_pct=pct, mode=i + 1, frequency_THz=v, frequency_cm1=v * 33.35641, out_of_plane_pct=100 * z, metal_offset_A=OFF.get((m, net, pct)), folder='calculations/' + f))
    return out


# ------------------------------------------------------------------ 03  one row per network
def overview(G, T, V, S, B, F):
    G = {(o['network'], o['metal'], o['filling_pct']): o for o in G}; B = {b['metal']: b for b in B}; low = {o['folder']: o for o in S}; out = []; e0 = {n: energies(NET[n, 'none', 0][1])[0] for n in ('qHP', 'qTP2')}
    OLD = {(r['network'], r['metal'], int(r['filling_pct'])): r for r in rows(f'{C}/filling_series_2026-12-25/data/filling_series.csv')}
    todo = {}
    for t in TASKS: todo.setdefault(t[1:4], []).append(t[0])
    assert not set(todo) - {*EVERY, *UNDECIDED} and not set(NET) - set(EVERY)
    for k in EVERY + UNDECIDED:
        net, m, pct = k; st = steps(k, F[k]); known = [v for v in st.values() if v not in ('no metal', 'not needed: no gap', 'from neighbouring fillings')]
        o = dict(network=net, metal=m, filling_pct=pct, electrons_per_cage=GIVES.get(m, 0) * pct / 100, status='not yet calculated' if 'done' not in known else 'complete' if set(known) == {'done'} else 'partly calculated', **st, pending_tasks=', '.join(f'{x:02d}' for x in todo.get(k, [])))
        if k not in NET and '1_relax' in F[k]:                                          # relaxed in the first screening, no electronic structure yet
            r = low[F[k]['1_relax']]; o.update({x: r[x] for x in ('a_A', 'b_A', 'area_per_cage_A2')}, binding_eV=B[m][f'binding_{net}_eV'])
        if k in NET:
            s, scf, *_ = NET[k]; e = energies(scf)[0]; g = geometry(scf, net) if os.path.exists(f'{C}/{scf}/CONTCAR') else {}; o.update({x: g[x] for x in ('a_A', 'b_A', 'area_per_cage_A2')})
            if m != 'none':
                b = next((o for o in S if o['metal'] == m and o['host'] == 'bulk metal'), None); bulk = b['folder'][len('calculations/'):] if b else next((f'{R3A}/calculations/{m}/{d}' for d in os.listdir(f'{C}/{R3A}/calculations/{m}') if d.startswith('0_REF'))); n = sum(map(int, open(f'{C}/{bulk}/POSCAR').read().split('\n')[6].split()))
                nm = CAGES[net] * pct / 100; o['binding_eV'] = (e - e0[net]) / nm - energies(bulk)[0] / n
                if pct < 100: full = energies(NET[net, m, 100][1])[0]; o['mixing_meV_per_cage'] = 1000 * (e - (1 - pct / 100) * e0[net] - pct / 100 * full) / CAGES[net]
            o.update(gap_PBE_eV=G[k]['gap_PBE_dense_eV'], gap_HSE06_eV=G[k].get('gap_HSE06_eV'), kind=G[k]['kind']); old = OLD.get(k)
            for q in Q.values():
                t = [x for x in T if (x['network'], x['metal'], x['filling_pct']) == k and x['carrier'] == q and x['T_K'] == 300]
                if not t: continue
                best = max((x for x in t if x['relaxation_time'] != 'DPT' and x['hse_correction'] == 'rigid shift'), key=lambda x: x['PF_uW_cmK2'])['direction']; o[f'{q}_direction'] = best
                for tag, name in (('fixed 10 fs', '10fs'), ('DPT', 'DPT')):
                    v = [x['PF_uW_cmK2'] for x in t if x['relaxation_time'] == tag and x['direction'] == best]
                    if v: o[f'PF_{q}_{name}_min'], o[f'PF_{q}_{name}_max'] = min(v), max(v)
                    if v and old: same(f'filling series PF {k} {q} {name}', max(v), num(old[f'PF_{"n" if q == "electrons" else "p"}_300K{"_DPT" if name == "DPT" else ""}_max']), 0.51 if name == 'DPT' else 0.051)
            f = [x['frequency_THz'] for x in V if (x['network'], x['metal'], x['filling_pct']) == k]; o['lowest_metal_mode_THz'] = min(f) if f else None
            if old: [same(f'filling series {k} {a}', o.get(b), num(old[a]), t) for a, b, t in (('a_A', 'a_A', 6e-4), ('b_A', 'b_A', 6e-4), ('binding_eV_per_metal', 'binding_eV', 6e-4), ('mixing_meV_per_cage', 'mixing_meV_per_cage', 0.06), ('gap_PBE_eV', 'gap_PBE_eV', 6e-4), ('gap_HSE_eV', 'gap_HSE06_eV', 6e-4))]
        o['stays'] = 'undecided' if k in UNDECIDED else 'yes' if o.get('binding_eV') is not None and o['binding_eV'] < 0 else None; assert o['stays'] or m == 'none' or '1_relax' not in F[k], k
        out.append(o)
    return sorted(out, key=lambda o: where_net((o['network'], o['metal'], o['filling_pct'])))


# ------------------------------------------------------------------ 15  networks without a gap
def metals():
    out = []
    for r in rows(f'{C}/{SCREEN}/data/metals_as_filled.csv'):
        net, m = r['system'].split('_')[::-1]; area = geometry(NET[net, m, 100][1], net)['area_per_cage_A2']
        out.append(dict(network=net, metal=m, filling_pct=100, T_K=num(r['T_K']), direction=r['direction'][0], density_cm2=GIVES[m] / area * 1e16, S_uV_K=num(r['S_uVK']), PF_uW_cmK2=num(r['PF_uW_cmK2']), kappa_e_W_mK=num(r['kappa_e_W_mK']),
                        best_PF_uW_cmK2=num(r['best_PF_uW_cmK2']), best_S_uV_K=num(r['best_S_uVK']), best_change_cm2=num(r['best_change_n2D_cm2'])))
    return out


# ------------------------------------------------------------------ 05, 06, 08, 10-12  tables of the later analyses
def arrangements():
    return [dict(network='qHP', metal='Ba', filling_pct=50, arrangement=r['arrangement'], energy_vs_ordered_meV_per_Ba=num(r['dE0_vs_ordered_meV_per_Ba']), gap_PBE_eV=num(r['PBE_gap_eV']), Fmax_eV_A=num(r['Fmax_eVA']), k_mesh=r['k_mesh']) for r in rows(f'{C}/{SCREEN}/data/ba50_arrangements_preliminary.csv')]


def couplings():
    EDGE = {(r['network'], r['metal'], r['carrier']): num(r['edge_eV_from_vacuum']) for r in rows(f'{C}/{EMPTY}/data/band_edges.csv') if r['source'] == 'calculated'}; out = []
    for r in rows(f'{C}/{DPT}/data/deformation_potentials.csv'):
        i = ident(r['system']); k = tuple(float(x) for x in r['edge_k'].strip('()').split(','))
        out.append(dict(**i, carrier=Q[r['carrier']], direction=r['direction'], C2D_N_m=num(r['C2D_N_per_m']), E1_eV=num(r['E1_vacmean_eV']), E1_fit_R2=num(r['R2_vacmean']), E1_effective_eV=num(r['E1_eff_eV']), band_edge_at=where(k), band_edge_from_vacuum_eV=EDGE.get((i['network'], i['metal'], r['carrier'])),
                        mass_x=num(r['m_x']), mass_y=num(r['m_y']), note='; '.join(x for x in ('E1 fit poor (R2 < 0.9)' * ('R2 < 0.9' in r['note']), 'flat band: the mass along y has no meaning' * ('flat band' in r['note']), 'PBE metallic (HSE 0.14 eV), 5 points: tentative' * ('PBE metallic' in r['note'])) if x)))
    return sorted(out, key=lambda o: (where_net((o['network'], o['metal'], o['filling_pct'])), o['carrier'], o['direction']))


def kappa():
    DOI = {'Mortazavi': 'Carbon 2023, 213, 118293', 'Dong': 'Int. J. Heat Mass Transfer 2023, 206, 123943', 'Meirzadeh': 'Nature 2023, 613, 71'}; LINK = {'Mortazavi': '10.1016/j.carbon.2023.118293', 'Dong': '10.1016/j.ijheatmasstransfer.2023.123943', 'Meirzadeh': '10.1038/s41586-022-05401-w'}; out = []
    for r in rows(f'{ROOT}/figures/data/kappa_L_300K.csv'):
        if r['kind'] == 'pending': continue
        a = r['source'].split()[0]; out.append(dict(system=r['system'] + ' (no metal)', direction=r['direction'], kappa_W_mK=num(r['kappa_W_mK']), error_W_mK=num(r['error_W_mK']), thickness_A=num(r['thickness_A']), kind='experiment' if r['kind'] == 'experiment' else 'calculation', method=r['source'].split(', ', 2)[-1] if r['kind'] != 'experiment' else 'few-layer sheet', reference=f'{a} et al., {DOI[a]}', doi=LINK[a]))
    return out


def predicted_bands():
    H = {(r['network'], r['metal']): num(r['rms_taken_HSE_eV']) for r in rows(f'{C}/{EMPTY}/data/hse_check.csv')}; HALF = {(r['network'], r['metal']): r for r in rows(f'{C}/{EMPTY}/data/half_filling.csv')}; out = []
    for r in rows(f'{C}/{EMPTY}/data/band_overlap.csv'):
        k = r['network'], r['metal'], int(r['filling_pct']); w = num(r['width_filled_eV']); h = HALF.get(k[:2]) if k[2] == 50 else None; width = max(w, num(r['width_empty_eV'])); wide = num(r['width_empty_eV'])
        out.append(dict(network=k[0], metal=k[1], filling_pct=k[2], electrons_per_cage=GIVES[k[1]] * k[2] / 100, width_empty_network_eV=wide, width_filled_network_eV=w, rms_PBE_meV=1000 * num(r['rms_taken_eV']), rms_over_width_pct=100 * num(r['rms_taken_eV']) / wide, rms_HSE06_meV=1000 * H[k[:2]] if k[2] == 100 and k[:2] in H else None,
                        gap_from_empty_network_eV=num(r['gap_expected_eV']), gap_PBE_eV=num(r['gap_calculated_eV']), site_energy_D_eV=num(h['D_eV']) if h else None, gap_two_site_model_eV=num(h['gap_model_eV']) if h else None))
    return sorted(out, key=lambda o: where_net((o['network'], o['metal'], o['filling_pct'])))


def predicted_linking(B):
    B = {b['metal']: b for b in B}; out = []
    for r in rows(f'{C}/polymerisation_rigid_band_2026-12-25/data/rigid_band.csv'):
        b = B[r['metal']]; d = b['linking_qHP_eV_per_cage'] - b['linking_qTP2_eV_per_cage']; same(f'linking difference {r["metal"]}', d, num(r['DFT_qHP_minus_qTP_eV']), 1.5e-3)
        out.append(dict(metal=r['metal'], valence_electrons=int(r['valence_electrons']), linking_qHP_eV_per_cage=b['linking_qHP_eV_per_cage'], linking_qTP2_eV_per_cage=b['linking_qTP2_eV_per_cage'], DFT_qHP_minus_qTP2_eV=d, empty_bands_qHP_minus_qTP2_eV=num(r['rigid_band_qHP_minus_qTP_eV']), gives_its_electrons='no' if r['metal'] in ('Be', 'Mg') else 'yes'))
    return out


def predicted_couplings():
    E = {(r['network'], r['metal'], r['source'], r['carrier']): r for r in rows(f'{C}/{EMPTY}/data/band_edges.csv')}; out = []
    for net, ms in (('qHP', ('Ca', 'Ba')), ('qTP2', ('Ca', 'Sr'))):
        for m in ms:
            for q in 'np':
                for d in 'xy':
                    f = lambda *k: num(E[k][f'E1_eff_{d}_eV']); a, b, c = f(net, m, 'calculated', q), f(net, 'none', 'expected', q), f(net, 'none', 'calculated', q)
                    out.append(dict(network=net, metal=m, filling_pct=100, carrier=Q[q], direction=d, E1_calculated_eV=a, E1_expected_eV=b, error_eV=b - a, E1_own_edges_of_empty_network_eV=c, error_if_own_edges_eV=c - a))
    FIG = {(r['metal'], r['network'], Q[r['carrier']], r['direction']): r for f in ('fig2f_coupling_qHP', 'fig2g_coupling_qTP2') for r in rows(f'{ROOT}/figures/paper/data/{f}.csv')}
    for o in out:
        r = FIG[o['metal'], o['network'], o['carrier'], o['direction']]
        for a, b in (('E1_calculated_eV', 'calculated_eV'), ('E1_expected_eV', 'expected_from_empty_bands_eV'), ('E1_own_edges_of_empty_network_eV', 'edges_of_empty_network_eV')): same(f'figure: E1 {o["metal"]}@{o["network"]}', o[a], num(r[b]), 1e-3)
    return out


def cage_weights():
    """PROCAR cage weights of the VBM and CBM (round 9); shares of the classified atomic projection."""
    out = []
    for r in rows(f'{C}/round9_2026-12-27/data/cage_weights_bands.csv'):
        out.append(dict(network=r['network'], metal=r['metal'], filling_pct=int(r['filling_pct']),
                        band_role={'VBM': 'VBM (highest occupied)', 'CBM': 'CBM (lowest empty)'}[r['role']],
                        band=int(r['band']), energy_min_eV=num(r['energy_min_eV']), energy_max_eV=num(r['energy_max_eV']),
                        band_width_meV=num(r['width_meV']), metal_cage_pct=num(r['metal_cage_pct']),
                        cage_1_pct=num(r['cage1_pct']), cage_2_pct=num(r['cage2_pct']) if r['cage2_pct'] != '' else '',
                        empty_cage_pct=num(r['empty_cage_pct']) if r['empty_cage_pct'] != '' else '',
                        metal_atom_pct=num(r['metal_atom_pct'])))
    return sorted(out, key=lambda o: (o['network'], o['metal'], o['filling_pct'], o['band_role']))


# ------------------------------------------------------------------ columns: name in the CSV -> (Chinese heading, number format, meaning)
P3, P2, P1, P0 = '0.000', '0.00', '0.0', '0'
ID = {'network': ('网络', '', 'qHP 或 qTP2'), 'metal': ('金属', '', 'none = 不填金属'), 'filling_pct': ('填充率 (%)', P0, '填了金属的笼占全部笼的百分比；每个填充率是一个单独的结构，不是掺杂量'),
      'electrons_per_cage': ('电子/笼', P1, '金属给出的电子，按所有笼平均；碱金属每个原子算 1 个，Ca、Sr、Ba 算 2 个，Sc、Y 算 3 个'), 'carrier': ('载流子', '', 'electrons = 电子（n 型），holes = 空穴（p 型）'), 'direction': ('方向', '', 'x 沿 a，y 沿 b')}
B1 = '结合能 = [E(有金属) − E(无金属) − n·E(块体金属)] / n；负 = 金属留在笼里，正 = 倾向于析出成块体'
TABLES = [
    ('01_binding_energies', '01 结合能', '30 种金属的结合能（PBE+D3，单位 eV/金属原子）', B1, {
        'metal': ('金属', '', ''), 'group': ('类别', '', 'alkali 碱金属，alkaline earth 碱土金属，3d、4d 过渡金属'),
        'binding_C60_eV': ('孤立 C60', P3, B1), 'binding_qHP_eV': ('qHP', P3, '同上'), 'binding_qTP2_eV': ('qTP2', P3, '同上'),
        'binding_C60_noD3_eV': ('孤立 C60，去掉 D3', P3, '每一项都去掉色散能 D3；结构不变'), 'binding_qHP_noD3_eV': ('qHP，去掉 D3', P3, '同上'), 'binding_qTP2_noD3_eV': ('qTP2，去掉 D3', P3, '同上'),
        'best_host': ('结合最强的宿主', '', '只在已算出的宿主里比较'), 'stays': ('能否留在笼里', '', 'yes = 算出的结合能里有负值；no = 都为正，没算的 qHP 估计也为正；undecided = 还没有定，要算 qHP（任务 41）'),
        'linking_qHP_eV_per_cage': ('成键能变化 qHP (eV/笼)', P3, '金属使笼间成键的能量改变多少 = 网络中的结合能 − 孤立笼中的结合能；负 = 金属让网络更稳'), 'linking_qTP2_eV_per_cage': ('成键能变化 qTP2 (eV/笼)', P3, '同上'),
        'moment_C60_uB': ('孤立笼磁矩 (μB)', P0, '最低能量态的磁矩'), 'offset_C60_A': ('偏心 孤立 C60 (Å)', P2, '金属离笼中心的距离'), 'offset_qHP_A': ('偏心 qHP (Å)', P2, '同上，取晶胞内两个金属的平均'), 'offset_qTP2_A': ('偏心 qTP2 (Å)', P2, '同上'),
        'cohesive_exp_eV': ('内聚能，实验 (eV)', P3, '出处见 sources/elements_experiment.csv'), 'ionization_cost_eV': ('电离代价，实验 (eV)', P3, '内聚能 + 交出价电子的电离能；只列 s 区金属'), 'estimate_qHP_low_eV': ('qHP 估计值，下限 (eV)', P2, '只给没有算出 qHP 的金属；只用来判断要不要补算，不是结果。方法见 calculations/polymerisation_rigid_band_2026-12-25/'), 'estimate_qHP_high_eV': ('qHP 估计值，上限 (eV)', P2, '同上'), 'note': ('没有数据的原因', '', '')}),
    ('02_structures', '02 结构与能量', '全部算完的结构优化：能量、晶格、金属位置（同一体系试过多种自旋时每种一行）', '总能只能与同一套设置的结果相减。算完但没收敛的见 16 计算索引', {
        'metal': ('金属', '', 'none = 不填金属'), 'host': ('宿主', '', 'bulk metal = 块体金属参考，isolated C60 = 孤立笼'), 'filling_pct': ID['filling_pct'], 'spin_start': ('自旋起点', '', '空 = 只算了一种'), 'moment_uB': ('磁矩 (μB/晶胞)', P2, '空 = 不开自旋'),
        'lowest': ('能量最低', '', 'yes = 01 表用的就是这一行'), 'above_lowest_eV': ('高出最低态 (eV/晶胞)', P3, ''), 'n_metal': ('金属原子数', P0, '每个晶胞'), 'E0_eV': ('总能 E0 (eV/晶胞)', '0.000000', 'energy(sigma→0)，含 D3'), 'E_D3_eV': ('其中 D3 (eV)', '0.00000', '色散能'),
        'a_A': ('a (Å)', P3, ''), 'b_A': ('b (Å)', P3, ''), 'c_A': ('c (Å)', P3, '只列块体金属；网络的 c = 25 Å，含真空'), 'area_per_cage_A2': ('面积/笼 (Å²)', P2, ''), 'metal_offset_A': ('金属偏心 (Å)', P3, '离笼中心的距离，取平均'), 'shortest_MC_A': ('最短金属–碳 (Å)', P3, ''),
        'longest_CC_A': ('最长 C–C (Å)', P3, '1.80 Å 以内算成键'), 'n_CC_bonds': ('C–C 键数', P0, '孤立笼 90，qHP 188，qTP2 94'), 'Fmax_eV_A': ('最大受力 (eV/Å)', '0.0000', ''), 'folder': ('计算文件夹', '', '结构在其中的 CONTCAR')}),
    ('03_networks', '03 网络总览', '每个网络结构一行：稳定性、每一步算没算、带隙、功率因子、待算任务', '包括两个空网络和金属留得住的全部网络（30 种金属的筛选已经完成：10 种留得住）。功率因子单位 μW cm⁻¹ K⁻²，300 K，厚度 7 Å，各取自己的最佳载流子浓度；最小–最大来自两种 HSE06 修正。DPT 只含声学声子，是上限', {
        **{k: ID[k] for k in ('network', 'metal', 'filling_pct', 'electrons_per_cage')}, 'stays': ('能否留在笼里', '', '这个网络自己的结合能是否为负；空 = 还没有算；undecided = 未定'), 'status': ('状态', '', 'complete = 稳定性和 L1 输运需要的步骤都算完；partly calculated = 算了一部分'),
        'step_relaxation': ('弛豫', '', 'done = 已算，原始文件夹见 ../materials/README.md；task N = 等任务 N（13 表）'), 'step_vibrations': ('金属振动', '', '同上'), 'step_bands': ('能带（密网格）', '', '同上'), 'step_HSE06': ('HSE06 带隙', '', '同上；not needed: no gap = 没有带隙，不用算；from neighbouring fillings = 晶胞有 241–243 个原子，算不动 HSE06，用相邻填充率的修正值'), 'step_strain': ('形变势', '', '同上'),
        'pending_tasks': ('待算任务编号', '', '见 13 表'), 'a_A': ('a (Å)', P3, ''), 'b_A': ('b (Å)', P3, ''), 'area_per_cage_A2': ('面积/笼 (Å²)', P2, ''),
        'binding_eV': ('结合能 (eV/金属)', P3, '有静态 SCF 的用静态能量，与 01 表相差不超过 0.03 eV；其余同 01 表'), 'mixing_meV_per_cage': ('混合能 (meV/笼)', P1, '相对于“一部分全填 + 一部分不填”；正 = 倾向于分开'), 'gap_PBE_eV': ('PBE 带隙 (eV)', P3, '密网格；负 = 能带交叠'), 'gap_HSE06_eV': ('HSE06 带隙 (eV)', P3, ''), 'kind': ('类型', '', '分界线 0.2 eV'),
        **{f'{q}_direction' if t == 'direction' else f'PF_{q}_{t}': (f'{n}{h}', '' if t == 'direction' else P1 if '10fs' in t else P0, '') for q, n in (('electrons', '电子'), ('holes', '空穴')) for t, h in (('direction', '方向'), ('10fs_min', ' PF，10 fs，最小'), ('10fs_max', ' PF，10 fs，最大'), ('DPT_min', ' PF，DPT，最小'), ('DPT_max', ' PF，DPT，最大'))},
        'lowest_metal_mode_THz': ('金属最低振动 (THz)', P2, '')}),
    ('04_band_gaps', '04 带隙', 'PBE 和 HSE06 带隙', 'PBE 带隙与 k 点有关，三列分别标明；负 = 能带交叠。讨论用 HSE06', {
        **{k: ID[k] for k in ('network', 'metal', 'filling_pct', 'electrons_per_cage')}, 'gap_HSE06_eV': ('HSE06 带隙 (eV)', P3, 'qHP 4×3×1，qTP2 4×4×1'), 'direct_gap_HSE06_eV': ('HSE06 直接带隙 (eV)', P3, ''), 'gap_HSE06_interpolated_eV': ('HSE06，插值到密网格 (eV)', P3, '带边不在 HSE06 的 k 点上时更准'),
        'gap_PBE_dense_eV': ('PBE，密网格 (eV)', P3, 'qHP 16×9×1，qTP2 16×16×1；负值 = 能带重叠；空 = 每个晶胞的电子数是奇数（Na@qTP2），最上面的带只填一半，没有带隙'), 'gap_PBE_path_eV': ('PBE，能带路径 (eV)', P3, 'Γ–X–U–Y–Γ，160 个点'), 'gap_PBE_at_HSE_points_eV': ('PBE，HSE06 的 k 点 (eV)', P3, '算剪刀值时用'), 'VBM_at': ('价带顶位置', '', 'HSE06；没有 HSE06 的用 PBE'), 'CBM_at': ('导带底位置', '', '同上'),
        'kind': ('类型', '', '分界线 0.2 eV'), 'folder_PBE': ('PBE 文件夹', '', ''), 'folder_HSE06': ('HSE06 文件夹', '', '')}),
    ('05_Ba50_arrangements', '05 Ba 50% 排列', 'Ba@qHP 填一半时三种排列的能量和带隙（初步值）', '取自弛豫最后一步，后两种没有完全弛豫到 0.02 eV/Å。正式结果等任务 06、07', {
        **{k: ID[k] for k in ('network', 'metal', 'filling_pct')}, 'arrangement': ('排列', '', 'ordered chains 直链，zigzag chains 之字链，double rows 双排'), 'energy_vs_ordered_meV_per_Ba': ('相对直链的能量 (meV/Ba)', P1, '小于室温 k_BT（26 meV）'), 'gap_PBE_eV': ('PBE 带隙 (eV)', P3, ''), 'Fmax_eV_A': ('最大受力 (eV/Å)', '0.0000', ''), 'k_mesh': ('k 网格', '', '')}),
    ('06_deformation_potentials', '06 形变势', '形变势、弹性模量和有效质量', '应变 0、±0.5%、±1.0%；能量零点取片层上下两侧真空能级的平均。计算 τ 用等效 E1', {
        **{k: ID[k] for k in ('network', 'metal', 'filling_pct', 'carrier', 'direction')}, 'C2D_N_m': ('C2D (N/m)', P1, '二维弹性模量'), 'E1_eV': ('E1，该方向 (eV)', P2, '带边随应变移动的速率'), 'E1_fit_R2': ('E1 拟合 R²', P3, ''), 'E1_effective_eV': ('等效 E1 (eV)', P2, '计入各个方向的纵波和横波声子'),
        'band_edge_at': ('带边位置', '', 'PBE'), 'band_edge_from_vacuum_eV': ('带边能级，相对真空 (eV)', P2, 'PBE'), 'mass_x': ('有效质量 x (m0)', P2, 'PBE'), 'mass_y': ('有效质量 y (m0)', P2, 'PBE'), 'note': ('说明', '', '')}),
    ('07_transport', '07 输运', '功率因子和 ZT', 'BoltzTraP2，厚度 7 Å，浓度不超过 10¹⁴ cm⁻²。κL 是假设值，ZT 只说明需要多低的 κL。DPT 只含声学声子，是上限', {
        **{k: ID[k] for k in ('network', 'metal', 'filling_pct')}, 'relaxation_time': ('弛豫时间', '', 'fixed 10 fs = 统一假设 10⁻¹⁴ s；DPT = 由形变势算出'), 'hse_correction': ('HSE06 修正', '', 'rigid shift 整体平移，k-dependent 随 k 变化'), 'T_K': ('温度 (K)', P0, ''), 'carrier': ID['carrier'], 'direction': ID['direction'],
        'PF_uW_cmK2': ('功率因子 (μW cm⁻¹ K⁻²)', '0.0', '最佳浓度处'), 'S_uV_K': ('Seebeck (μV/K)', P0, '功率因子最大处'), 'density_cm2': ('载流子浓度 (cm⁻²)', '0.00E+00', '功率因子最大处'), 'tau_fs': ('平均弛豫时间 (fs)', '0.0', '功率因子最大处'), 'kappa_e_W_mK': ('电子热导 (W/mK)', P2, '功率因子最大处'),
        **{f'ZT_at_kappaL_{k}': (f'ZT，κL = {k}', P2 if k < 30 else P3, '假设的晶格热导，W/mK；取 ZT 最大的浓度') for k in KL}}),
    ('08_lattice_heat_conduction', '08 晶格热导文献值', '不填金属的 qHP 的晶格热导（文献，300 K）', '两篇计算相差约 20–40 倍，还没有定论；填金属后的值没有算过', {
        'system': ('体系', '', ''), 'direction': ID['direction'], 'kappa_W_mK': ('κL (W/mK)', P1, ''), 'error_W_mK': ('误差', P1, ''), 'thickness_A': ('厚度 (Å)', P2, '换算体热导用的厚度'), 'kind': ('来源类型', '', ''), 'method': ('方法', '', ''), 'reference': ('文献', '', ''), 'doi': ('DOI', '', '')}),
    ('09_metal_vibrations', '09 金属振动', '金属原子的振动频率', '只让金属原子动（有限差分）；笼本身的振动没有算', {
        **{k: ID[k] for k in ('network', 'metal', 'filling_pct')}, 'mode': ('序号', P0, 'qHP 填满有 2 个金属、6 个模式；qHP 填一半有 1 个金属、3 个模式；qTP2 有 3 个'), 'frequency_THz': ('频率 (THz)', P2, ''), 'frequency_cm1': ('频率 (cm⁻¹)', P1, ''), 'out_of_plane_pct': ('垂直片层的成分 (%)', P0, '100 = 完全垂直片层，0 = 完全在面内'), 'metal_offset_A': ('金属偏心 (Å)', P2, ''), 'folder': ('计算文件夹', '', '')}),
    ('10_empty_network_bands', '10 预测 能带', '空网络的能带能否预测填充后的能带', '只比较接收电子的那几条能带，平移对齐后比形状。空网络给不出带隙大小', {
        **{k: ID[k] for k in ('network', 'metal', 'filling_pct', 'electrons_per_cage')}, 'width_empty_network_eV': ('带宽，空网络 (eV)', P3, '接收电子的能带'), 'width_filled_network_eV': ('带宽，填金属 (eV)', P3, '同上'), 'rms_PBE_meV': ('均方根差 PBE (meV)', P0, ''), 'rms_over_width_pct': ('占带宽 (%)', P0, '相对于空网络的带宽'), 'rms_HSE06_meV': ('均方根差 HSE06 (meV)', P0, ''),
        'gap_from_empty_network_eV': ('空网络给出的带隙 (eV)', P3, 'PBE，路径；负 = 能带交叠'), 'gap_PBE_eV': ('实际 PBE 带隙 (eV)', P3, '路径'), 'site_energy_D_eV': ('位点能差 D (eV)', P2, '两位点模型的唯一拟合参数，只用于填一半'), 'gap_two_site_model_eV': ('两位点模型带隙 (eV)', P3, '')}),
    ('11_empty_network_linking', '11 预测 成键能', '空网络的能带能否预测金属偏爱哪种网络', '把价电子填进空网络的空带，比较 qHP 与 qTP2 的能量差；负 = 偏爱 qHP', {
        'metal': ('金属', '', ''), 'valence_electrons': ('价电子数', P0, ''), 'linking_qHP_eV_per_cage': ('成键能变化 qHP (eV/笼)', P3, '同 01 表'), 'linking_qTP2_eV_per_cage': ('成键能变化 qTP2 (eV/笼)', P3, '同 01 表'), 'DFT_qHP_minus_qTP2_eV': ('DFT：qHP − qTP2 (eV/笼)', P3, ''), 'empty_bands_qHP_minus_qTP2_eV': ('空带预测：qHP − qTP2 (eV/笼)', P3, '同价电子数的金属预测值相同'), 'gives_its_electrons': ('是否交出电子', '', 'Be、Mg 不交出，预测对它们不适用')}),
    ('12_empty_network_couplings', '12 预测 形变势', '空网络的能带能否预测填充后的等效 E1', '预测值取自空网络中接收电子后成为带边的能带；最后两列是误用空网络原来的带边', {
        **{k: ID[k] for k in ('network', 'metal', 'filling_pct', 'carrier', 'direction')}, 'E1_calculated_eV': ('实际 (eV)', P2, '填充后的网络自己算出的等效 E1；有效质量取法不同，与 06 表最多差 0.01 eV'), 'E1_expected_eV': ('预测 (eV)', P2, ''), 'error_eV': ('误差 (eV)', P2, ''), 'E1_own_edges_of_empty_network_eV': ('空网络原来的带边 (eV)', P2, ''), 'error_if_own_edges_eV': ('用它的误差 (eV)', P2, '')}),
    ('13_pending_tasks', '13 待算任务', '还没有结果的计算：每个任务一个文件夹，输入都已备好', '批次：now = 现在继续的小晶胞；on hold = 17 和 11 个大晶胞（2026-12-30 已停）；later = 以后再算（06、07、20–22）。任务包 24 个，见 inputs/stability_and_L1/README.md', {
        'task': ('编号', '00', ''), 'batch': ('批次', '', 'now = 现在就交；after task 17 = 大晶胞，17 算通后由脚本自动交；later = 以后再算，不在任务包里'), **{k: ID[k] for k in ('network', 'metal', 'filling_pct')}, 'calculation': ('算什么', '', ''), 'gives': ('用来回答什么', '', ''), 'inputs': ('输入文件夹', '', '')}),
    ('14_cage_weights', '14 带边在哪个笼', '最高占据带和最低空带在哪个笼上（Ca、Ba@qHP 50% 和 Na@qHP 100%；Y@qHP 100% 是金属，见 round10）', 'PROCAR（LORBIT=11），160 个 k 点；百分比按所分类原子（笼碳 + 金属）的投影之和归一化，不是占总波函数；空笼与笼 2 按体系而定', {
        **{k: ID[k] for k in ('network', 'metal', 'filling_pct')}, 'band_role': ('带', '', 'VBM = 最高占据带；CBM = 最低空带'), 'band': ('能带序号', P0, ''), 'energy_min_eV': ('能量最低 (eV)', P3, ''), 'energy_max_eV': ('能量最高 (eV)', P3, ''),
        'band_width_meV': ('带宽 (meV)', P1, '沿 Γ–X–U–Y–Γ'), 'metal_cage_pct': ('含金属笼 (%)', P1, 'Ca/Ba 50%：填金属的笼；Na 100%：两个笼之和'), 'cage_1_pct': ('笼 1 (%)', P1, 'Ca/Ba：填金属的笼；Na：第一个笼'),
        'cage_2_pct': ('笼 2 (%)', P1, '只对 Na 100%'), 'empty_cage_pct': ('空笼 (%)', P1, '只对 Ca/Ba 50%'), 'metal_atom_pct': ('金属原子 (%)', P1, '金属原子本身的投影；很低')}),
    ('15_metallic_networks', '15 无带隙网络的输运', '没有带隙的网络（碱金属）在自己的电子数下的输运', 'BoltzTraP2，PBE 能带，不开自旋，弛豫时间固定 10 fs，厚度 7 Å。前三个量是按填充后的电子数；“最好”三列是再改变不超过 10¹⁴ cm⁻² 的电子数后最高的功率因子', {
        **{k: ID[k] for k in ('network', 'metal', 'filling_pct')}, 'T_K': ('温度 (K)', P0, ''), 'direction': ID['direction'], 'density_cm2': ('电子浓度 (cm⁻²)', '0.00E+00', '每个笼 1 个电子'), 'S_uV_K': ('Seebeck (μV/K)', P0, ''), 'PF_uW_cmK2': ('功率因子 (μW cm⁻¹ K⁻²)', P2, ''), 'kappa_e_W_mK': ('电子热导 (W/mK)', P2, ''),
        'best_PF_uW_cmK2': ('最好的功率因子', P1, ''), 'best_S_uV_K': ('此时的 Seebeck (μV/K)', P0, ''), 'best_change_cm2': ('电子数的改变 (cm⁻²)', '0.00E+00', '负 = 取走电子')})]
INDEX = {'stage': '轮次', 'path': '路径（calculations/ 下）', 'metal': '金属', 'host': '宿主', 'task': '任务', 'filling_pct': '填充率 (%)', 'spin': '自旋设置', 'nsw': 'NSW', 'functional': '泛函', 'outputs': '保存的输出', 'normal_end': '正常结束', 'n_ionic': '离子步数', 'last_scf_steps': '末步电子步数', 'nelm': 'NELM',
         'scf_at_nelm': '电子步到上限', 'fmax_eVA': '最大受力 (eV/Å)', 'E0_eV': 'E0 (eV)', 'mag_uB': '磁矩 (μB)', 'status': '状态'}
ZH = {'yes': '是', 'no': '否', 'electrons': '电子', 'holes': '空穴', 'none': '无', 'done': '已算', 'complete': '算完', 'partly calculated': '算了一部分', 'not yet calculated': '待算', 'undecided': '未定', 'no metal': '没有金属', 'not needed: no gap': '不用算（无带隙）', 'from neighbouring fillings': '用相邻填充率的修正', 'now': '现在', 'on hold': '暂停', 'after task 17': '等 17', 'later': '以后', 'alkali': '碱金属', 'alkaline earth': '碱土金属', 'bulk metal': '块体金属', 'isolated C60': '孤立 C60', 'C60': '孤立 C60', 'semiconductor': '半导体', 'metal in PBE': '金属（PBE）', 'borderline (0.2 eV)': '边缘（约 0.2 eV）',
      'gap below 0.2 eV': '带隙不足 0.2 eV', 'VBM (highest occupied)': 'VBM（最高占据带）', 'CBM (lowest empty)': 'CBM（最低空带）', 'fixed 10 fs': '固定 10 fs', 'rigid shift': '整体平移', 'k-dependent': '随 k 变化', 'not calculated': '未算', 'high spin': '高自旋', 'low spin': '低自旋', 'nonmagnetic': '无磁', 'experiment': '实验', 'calculation': '计算',
      'flat band: the mass along y has no meaning': '平带，y 方向质量无意义', 'E1 fit poor (R2 < 0.9)': 'E1 拟合差（R² < 0.9）', 'E1 fit poor (R2 < 0.9); flat band: the mass along y has no meaning': 'E1 拟合差（R² < 0.9）；平带，y 方向质量无意义',
      'ordered chains (round 5 cell)': '直链（第 5 轮的结构）', 'zigzag chains (2x1)': '之字链（2×1）', 'double rows (1x2)': '双排（1×2）', '2x3x1 (= folded 4x3x1)': '2×3×1（与 4×3×1 等价）', '4x2x1 (not equivalent)': '4×2×1（不等价）', '4x3x1': '4×3×1', 'qHP: not calculated; qTP2: not calculated': 'qHP、qTP2 没有算'}
ZH_TASK = {'relaxation': '弛豫', 'spin state': '自旋状态', 'bands': '能带（密网格）', 'metal vibrations': '金属振动', 'HSE06 gap': 'HSE06 带隙', 'strain series': '形变势', 'HSE06': 'HSE06', 'stability': '稳定性', 'level-1 transport': 'L1 电子输运',
           'bands and vibrations if the metal stays': '留得住再算能带和振动', 'stability: does the metal stay': '稳定性：金属留不留得住', 'does the 50 % gap depend on the arrangement: zigzag chains': '填一半的带隙是否依赖排列：之字链', 'does the 50 % gap depend on the arrangement: double rows': '填一半的带隙是否依赖排列：双排',
           **{f'is Na@qHP an insulator with one electron fixed on every cage: {a}': f'每个笼固定一个电子时 Na@qHP 是不是绝缘体：{b}' for a, b in (('antiparallel', '两个笼自旋相反'), ('nonmagnetic', '没有磁矩（参考）'), ('parallel', '两个笼自旋相同（对照）'))}}


def chinese(v):
    if not isinstance(v, str): return v
    if v in ZH or v in ZH_TASK: return ZH.get(v) or ZH_TASK[v]
    parts = re.split(r'(, |; )', v)
    if all(q in ZH_TASK for q in parts[::2]): return ''.join(ZH_TASK[q] if i % 2 == 0 else {', ': '、', '; ': '；'}[q] for i, q in enumerate(parts))
    if re.fullmatch(r'task \d\d', v): return v.replace('task ', '任务 ')
    v = re.sub(r'(\d) unpaired', r'\1 个未成对电子', v); return re.sub(r'(\w+): (\d+) runs, none converged', r'\1 试算 \2 次都没收敛', v).replace('; ', '；')


def write_csv(name, data, cols):
    def cell(k, v):
        if v is None: return ''
        if not isinstance(v, (float, np.floating)): return v
        t = f'{v:.8f}' if k == 'E0_eV' else '0' if abs(v) < 1e-9 else f'{v:.4g}' if cols[k][1].endswith('E+00') or abs(v) < 0.1 else f'{round(float(v), 5 if "gap" in k else 4):.9g}'
        assert abs(float(t) - v) <= max(2e-3 * abs(v), 1e-9), (name, k, v, t); return t
    extra = {k for o in data for k in o} - set(cols); assert not extra, (name, extra)
    with open(f'{HERE}/{name}.csv', 'w', newline='') as fh:
        w = csv.writer(fh, lineterminator='\n'); w.writerow(cols); w.writerows([cell(k, o.get(k)) for k in cols] for o in data)


def fixed_time(path):
    """take the time of writing out of the workbook, so that unchanged tables give an unchanged file"""
    with zipfile.ZipFile(path) as z: parts = [(i.filename, z.read(i)) for i in z.infolist()]
    with zipfile.ZipFile(path, 'w', zipfile.ZIP_DEFLATED) as z:
        for name, data in parts:
            if name == 'docProps/core.xml': data = re.sub(rb'\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ', b'2026-01-01T00:00:00Z', data)
            z.writestr(zipfile.ZipInfo(name, (2026, 1, 1, 0, 0, 0)), data, zipfile.ZIP_DEFLATED)


def workbook(out):
    try:
        from openpyxl import Workbook
        from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
        from openpyxl.utils import get_column_letter
    except ImportError: print('openpyxl is not installed: C60_data.xlsx was not written'); return
    F = lambda **k: Font(name='Arial', size=k.pop('size', 10), **k); fill = lambda c: PatternFill('solid', fgColor=c); line = Side(style='thin', color='BFBFBF')
    W = Workbook(); s = W.active; s.title = '说明'; s.sheet_view.showGridLines = False; wide = lambda t: sum(2 if ord(c) > 255 else 1 for c in str(t))
    s['A1'] = 'C60 网络内嵌金属：数据总表'; s['A1'].font = F(size=14, bold=True); s['A2'] = '由 data/make_tables.py 从计算输出生成，不要手改；要改就改原始数据，再运行脚本。'; s['A2'].font = F(color='595959')
    for j, t in enumerate(('工作表', '行数', '内容', '说明'), 1): c = s.cell(4, j, t); c.font = F(bold=True, color='FFFFFF'); c.fill = fill('1F4E79'); c.alignment = Alignment(vertical='center')
    r = 5
    for name, sheet, title, note, cols, data in out:
        c = s.cell(r, 1, sheet); c.hyperlink = f"#'{sheet}'!A1"; c.font = F(color='0563C1', underline='single'); s.cell(r, 2, len(data)); s.cell(r, 3, title); s.cell(r, 4, note); r += 1
    index = rows(f'{C}/CALCULATION_INDEX.csv'); c = s.cell(r, 1, '16 计算索引'); c.hyperlink = "#'16 计算索引'!A1"; c.font = F(color='0563C1', underline='single')
    for j, t in ((2, len(index)), (3, '每个 VASP 计算一行：路径、设置、是否收敛、能量'), (4, '状态 ok = 正常结束且收敛；check = 结束但没完全收敛；failed = 没有正常结束；no_outcar = 没有启动或没有上传')): s.cell(r, j, t)
    r += 2; s.cell(r, 1, '读数前先看').font = F(bold=True); r += 1
    for t in ('填充率是结构变量：几个笼里填了金属。它不是掺杂量；载流子浓度是另一个变量，每个结构各取自己的最佳值。', '结构和能量：VASP，PBE+D3(BJ)，520 eV。带隙另算 HSE06。', '功率因子有两套弛豫时间。固定 10 fs 只看能带；DPT 只含声学声子，得到的是上限。两套给出的排名不同。',
              '晶格热导没有算过，07 表里的 ZT 用的是假设值。', '空白 = 没有算或不适用；灰字 = 待算。'): c = s.cell(r, 1, '• ' + t); c.font = F(); r += 1
    for row in s.iter_rows(min_row=5, max_row=r):
        for c in row:
            if c.font.name != 'Arial': c.font = F()
            if c.column > 2 and c.row < 5 + len(out) + 1: c.alignment = Alignment(wrap_text=True, vertical='top')
            elif c.row < 5 + len(out) + 1: c.alignment = Alignment(vertical='top')
    for i in range(4, 5 + len(out) + 1): s.cell(i, 2).alignment = Alignment(horizontal='center', vertical='top')
    for col, w in zip('ABCD', (20, 8, 52, 84)): s.column_dimensions[col].width = w
    s.page_setup.orientation = 'landscape'; s.page_setup.fitToWidth, s.page_setup.fitToHeight = 1, 0; s.sheet_properties.pageSetUpPr.fitToPage = True
    def sheet(title, head, note, cols, data, translate):
        t = W.create_sheet(title); t['A1'] = head; t['A1'].font = F(size=12, bold=True); t['A2'] = note; t['A2'].font = F(color='595959'); keys = list(cols)
        for j, k in enumerate(keys, 1):
            c = t.cell(3, j, cols[k][0]); c.font = F(bold=True, color='FFFFFF'); c.fill = fill('1F4E79'); c.alignment = Alignment(wrap_text=True, vertical='center', horizontal='center')
        size = [max(9, max(wide(w) for w in re.split(r'[ ，]', cols[k][0])) + 3) for k in keys]
        middle = [k in ('filling_pct', 'task', 'mode') and bool(cols[k][1]) or max([wide(translate(o.get(k))) for o in data if isinstance(o.get(k), str)] or [99]) < 24 for k in keys]
        for i, o in enumerate(data, 4):
            grey = o.get('status') == 'not yet calculated'
            for j, k in enumerate(keys, 1):
                v = o.get(k); v = float(v) if isinstance(v, np.floating) else v; v = translate(v); c = t.cell(i, j, v if v != '' else None); c.font = F(color='7F7F7F' if grey else '000000'); c.border = Border(bottom=line); c.alignment = Alignment(vertical='center', horizontal='center' if middle[j - 1] else None)
                if cols[k][1] and isinstance(v, (int, float)): c.number_format = cols[k][1]
                n = wide(v) if isinstance(v, str) else len(f'{v:.0f}') + len(cols[k][1].split('.')[1]) + 2 if v is not None and '.' in cols[k][1] else 4
                size[j - 1] = max(size[j - 1], min(n + 2, 90))
            if o.get('stays') == 'yes' and 'group' in o: [setattr(t.cell(i, j), 'fill', fill('E2EFDA')) for j in range(1, len(keys) + 1)]
        for j, w in enumerate(size, 1): t.column_dimensions[get_column_letter(j)].width = w
        t.row_dimensions[3].height = 15 * max(1, max(-(-wide(cols[k][0]) // max(size[j] - 1, 1)) for j, k in enumerate(keys))) + 4
        n = sum(k in ('metal', 'network', 'filling_pct', 'host', 'path', 'task') and keys.index(k) < 3 for k in keys[:3]); t.freeze_panes = t.cell(4, max(n, 1) + 1); t.auto_filter.ref = f'A3:{get_column_letter(len(keys))}{len(data) + 3}'
        t.page_setup.orientation = 'landscape'; t.page_setup.fitToWidth, t.page_setup.fitToHeight = 1, 0; t.sheet_properties.pageSetUpPr.fitToPage = True; t.print_title_rows = '3:3'
    for name, title, head, note, cols, data in out: sheet(title, head, note, cols, data, chinese)
    def typed(o): return {k: (float(v) if '.' in v or 'E' in v else int(v)) if re.fullmatch(r'-?\.?\d+(\.\d*)?(E[+-]\d+)?', v) else v for k, v in o.items()}
    sheet('16 计算索引', '全部 VASP 计算', '一行一个计算；同 calculations/CALCULATION_INDEX.csv', {k: (v, {'E0_eV': '0.000000', 'fmax_eVA': '0.0000', 'mag_uB': P2}.get(k, P0), '') for k, v in INDEX.items()}, [typed(o) for o in index], lambda v: {'True': '是', 'False': '否'}.get(v, v))
    W.properties.creator = 'data/make_tables.py'; W.properties.title = 'C60 endohedral metal networks: data'
    W.save(f'{HERE}/C60_data.xlsx')
    fixed_time(f'{HERE}/C60_data.xlsx')


if __name__ == '__main__':
    S = relaxations(); B = binding(S); check_binding(B, S); G = gaps(); T = transport(); V = vibrations(S); F = sources(S, V); N = overview(G, T, V, S, B, F)
    data = [B, S, N, G, arrangements(), couplings(), T, kappa(), V, predicted_bands(), predicted_linking(B), predicted_couplings(), pending(), cage_weights(), metals()]
    out = [(*t, d) for t, d in zip(TABLES, data)]
    for name, _, _, _, cols, d in out: write_csv(name, d, cols); print(f'{name:32s}{len(d):4d} rows')
    with open(f'{HERE}/COLUMNS.md', 'w') as fh:
        fh.write('# 各表的列\n\n由 `make_tables.py` 写出。CSV 用英文列名，Excel 用中文表头，一一对应。空白 = 没有算或不适用。\n')
        for name, sheet, title, note, cols, d in out:
            fh.write(f'\n## {name}.csv（Excel：{sheet}）\n\n{title}。{note}。\n\n| 列 | 中文 | 说明 |\n|---|---|---|\n' + ''.join(f'| `{k}` | {v[0]} | {v[2]} |\n' for k, v in cols.items()))
    workbook(out); print(f'{len(CHECKED)} values compared with the older tables, {len(BAD)} differ'); print('\n'.join(BAD))
    if BAD: sys.exit(1)
