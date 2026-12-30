#!/usr/bin/env python3
"""Round 10 (2026-12-29) analysis: Y@qHP/Y@qTP2, Ba@qHP 50% and Ba@qTP2 DPT, 17 partial relax, Y cage weights."""
import csv, gzip, math, re
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
CALC = ROOT / 'calculations'
D = ROOT / 'data'; D.mkdir(exist_ok=True)
REPO = ROOT.parent.parent

def rd(p):
    p = Path(p)
    if p.exists(): return p.read_text(errors='ignore')
    for q in (p.with_name(p.name + '.gz'),):
        if q.exists(): return gzip.open(q, 'rt', errors='ignore').read()
    raise FileNotFoundError(p)

def e0(folder):
    t = rd(folder / 'OUTCAR')
    return float(re.findall(r'energy\(sigma->0\) =\s*(-?\d+\.\d+)', t)[-1])

def osz_f(folder):
    dirs = []
    for d in sorted(folder.iterdir()):
        if d.is_dir() and (d / 'OSZICAR').exists():
            vals = [float(x) for x in re.findall(r'F=\s*(-?\.?\d+E[+-]\d+)', (d / 'OSZICAR').read_text())]
            if vals: dirs.append((d.name, vals))
    return dirs

def modes(folder):
    t = rd(folder / 'OUTCAR'); L = t[t.index('Eigenvectors and eigenvalues of the dynamical matrix'):].split('Eigenvectors after division')[0].split('\n'); out = []
    for i, l in enumerate(L):
        m = re.match(r'\s*\d+ (f  |f/i)\s*=\s*([\d.]+) THz', l)
        if not m: continue
        v = []
        for q in L[i + 2:]:
            if len(q.split()) != 6: break
            v.append([float(x) for x in q.split()[3:]])
        out.append(((-1 if m[1] == 'f/i' else 1) * float(m[2]), sum(x[2] ** 2 for x in v) / sum(sum(y ** 2 for y in x) for x in v)))
    return sorted(out)

def fmax(folder):
    t = rd(folder / 'OUTCAR'); idx = t.rfind('TOTAL-FORCE (eV/Angst)'); f = []
    for l in t[idx:].split('\n')[1:]:
        q = l.split()
        if len(q) == 6:
            try: f.append([float(x) for x in q[3:]])
            except ValueError: pass
        elif f: break
    return (max(math.sqrt(sum(x * x for x in v)) for v in f) if f else None), len(f)

def eig(folder):
    L = rd(folder / 'EIGENVAL').split('\n'); nel, nk, nb = (int(float(x)) for x in L[5].split()[:3]); i = 6; e = []
    for _ in range(nk):
        while not L[i].strip(): i += 1
        e.append([float(L[i + 1 + j].split()[1]) for j in range(nb)]); i += nb + 1
    n = nel // 2
    return dict(gap=min(x[n] for x in e) - max(x[n - 1] for x in e), nel=nel, nk=nk, nb=nb)

# ---- Y binding / energies / modes / gaps
rows = []
y = {}
for m, folder, bfile in (('qHP', '39_Y_qHP_100pct', '39_Y_qHP_100pct'), ('qTP2', '40_Y_qTP2_100pct', '40_Y_qTP2_100pct')):
    b = (CALC / folder / 'binding.txt').read_text().split(); lim = (CALC / folder / 'limit.txt').read_text().split()
    y[m] = dict(binding=float(b[0]), stays=b[1], limit=float(lim[0]), n=int(lim[1]), E_relax=e0(CALC / folder / '1_relax'),
                fmax=fmax(CALC / folder / '1_relax')[0], gap=eig(CALC / folder / '1_relax')['gap'])
y['qHP'].update(E_2scf=e0(CALC / '39_Y_qHP_100pct/2_scf'), E_dense=e0(CALC / '39_Y_qHP_100pct/3_dense'), E_spin=e0(CALC / '39_Y_qHP_100pct/1b_spin'),
                mode=[round(x[0], 4) for x in modes(CALC / '39_Y_qHP_100pct/4_vibration')],
                mode_cm1=[round(x[0] * 33.35641, 1) for x in modes(CALC / '39_Y_qHP_100pct/4_vibration')],
                gap_dense=eig(CALC / '39_Y_qHP_100pct/3_dense')['gap'])
# 39 magnetisation
o = (CALC / '39_Y_qHP_100pct/2_scf/OSZICAR').read_text(); mag = [float(x) for x in re.findall(r'mag=\s*([\d.]+)', o)]
y['qHP']['mag'] = mag[-1] if mag else None

# ---- 08 / 31 DPT and vibration
def dpt(sysname):
    DPT = REPO / 'calculations/transport_dpt_2026-12-25/data'
    dp = [r for r in csv.DictReader(open(DPT / 'deformation_potentials.csv')) if r['system'] == sysname]
    ds = [r for r in csv.DictReader(open(DPT / 'dpt_summary.csv')) if r['system'] == sysname and r['T_K'] == '300' and r['hse_treatment'] == 'rigid']
    return dp, ds
dp08, ds08 = dpt('Ba_qHP_50pct'); dp31, ds31 = dpt('Ba_qTP2')
m08 = modes(CALC / '08_Ba_qHP_50pct/4_vibration')
# 31 gaps at 5 strain points
g31 = {}
for tag in ('eps_0', 'x_m1.0pct', 'x_p1.0pct', 'y_m1.0pct', 'y_p1.0pct'):
    g31[tag] = eig(CALC / '31_Ba_qTP2_100pct/6_strain' / tag / '2_static')['gap']

# ---- 17 partial relax
r17 = []
for d in ['start', 'run_1', 'run_2', 'run_3', 'run_4', '.']:
    folder = CALC / '17_Ba_qHP_25pct/1_relax' if d == '.' else CALC / '17_Ba_qHP_25pct/1_relax' / d
    if not (folder / 'OSZICAR').exists(): continue
    log = rd(folder / 'vasp.log') if (folder / 'vasp.log').exists() else ''
    vals = [float(x) for x in re.findall(r'F=\s*(-?\.?\d+E[+-]\d+)', (folder / 'OSZICAR').read_text())]
    r17.append(dict(run='main' if d == '.' else d, edwav=log.count('EDWAV'), ionic=len(vals), last_F_eV=vals[-1] if vals else None,
                    general_timing='General timing' in rd(folder / 'OUTCAR')))
fm, nat = fmax(CALC / '17_Ba_qHP_25pct/1_relax')
r17[-1]['fmax_eV_A'] = fm; r17[-1]['force_atoms'] = nat
tot_ionic = sum(x['ionic'] for x in r17)          # with the start run (1 step, not converged on purpose)

# ---- Y cage weights (39 3_dense): bands 250-253, both spins
cw = []
for r in csv.DictReader(open(CALC / 'cage_weights/cage_weights__39_Y_qHP_100pct__3_dense.csv')):
    b = int(r['band']); sp = r['spin']
    if b not in (250, 251, 252, 253): continue
    cw.append(r)
yrows = []
for sp in ('1', '2'):
    for b in (250, 251, 252, 253):
        q = [r for r in cw if r['spin'] == sp and int(r['band']) == b]
        W = {g: sum(float(r['kweight']) * float(r[g]) for r in q) for g in ('cage1', 'cage2', 'metal')}; t = sum(W.values())
        occ = sum(float(r['kweight']) * float(r['occupation']) for r in q) / sum(float(r['kweight']) for r in q)
        yrows.append(dict(spin=int(sp), band=b, occupation=round(occ, 3), energy_min_eV=min(float(r['energy_eV']) for r in q), energy_max_eV=max(float(r['energy_eV']) for r in q),
                          cage1_pct=round(100 * W['cage1'] / t, 1), cage2_pct=round(100 * W['cage2'] / t, 1), metal_pct=round(100 * W['metal'] / t, 1), projection_sum=round(t, 3)))
with open(D / 'y_cage_weights.csv', 'w', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=list(yrows[0])); w.writeheader(); w.writerows(yrows)

# ---- write tables
with open(D / 'y_summary.csv', 'w', newline='') as fh:
    w = csv.writer(fh); w.writerow(['host', 'binding_eV', 'stays', 'E_relax_eV', 'Fmax_eV_A', 'gap_relax_PBE_eV', 'gap_dense_PBE_eV', 'mode_cm1', 'magnetisation_uB'])
    w.writerow(['qHP', y['qHP']['binding'], y['qHP']['stays'], y['qHP']['E_relax'], y['qHP']['fmax'], y['qHP']['gap'], y['qHP']['gap_dense'], '; '.join(map(str, y['qHP']['mode_cm1'])), y['qHP']['mag']])
    w.writerow(['qTP2', y['qTP2']['binding'], y['qTP2']['stays'], y['qTP2']['E_relax'], y['qTP2']['fmax'], y['qTP2']['gap'], '', '', ''])
with open(D / 'relax17_status.csv', 'w', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=['run', 'edwav_lines', 'ionic_steps', 'last_F_eV', 'general_timing', 'fmax_eV_A', 'force_atoms']); w.writeheader()
    for x in r17:
        w.writerow(dict(run=x['run'], edwav_lines=x['edwav'], ionic_steps=x['ionic'], last_F_eV=x['last_F_eV'], general_timing=x['general_timing'], fmax_eV_A=x.get('fmax_eV_A', ''), force_atoms=x.get('force_atoms', '')))
with open(D / 'new_dpt_summary.csv', 'w', newline='') as fh:
    w = csv.writer(fh); w.writerow(['system', 'strain_points', 'PBE_gap_eV', 'C2D_x_N_m', 'C2D_y_N_m', 'E1_n_x', 'E1_n_y', 'E1_p_x', 'E1_p_y', 'PF_n_x', 'PF_p_y', 'note'])
    c2 = {r['direction']: float(r['C2D_N_per_m']) for r in dp08}; e1 = {(r['carrier'], r['direction']): float(r['E1_vacmean_eV']) for r in dp08}; pf = {(r['carrier'], r['direction']): float(r['PF_uW_cmK2']) for r in ds08}
    w.writerow(['Ba_qHP_50pct', 9, 0.096, c2['x'], c2['y'], e1['n', 'x'], e1['n', 'y'], e1['p', 'x'], e1['p', 'y'], pf['n', 'x'], pf['p', 'y'], 'both band edges flat in one direction: DPT is an upper bound; E1 of the electrons along y: R2 0.686'])
    c2 = {r['direction']: float(r['C2D_N_per_m']) for r in dp31}; e1 = {(r['carrier'], r['direction']): float(r['E1_vacmean_eV']) for r in dp31}; pf = {(r['carrier'], r['direction']): float(r['PF_uW_cmK2']) for r in ds31}
    w.writerow(['Ba_qTP2', 5, -0.110, c2['x'], c2['y'], e1['n', 'x'], e1['n', 'y'], e1['p', 'x'], e1['p', 'y'], pf['n', 'x'], pf['p', 'y'], 'PBE metal at all 5 strains; HSE06 0.14 eV; 5 points: tentative'])
# verification
ver = [
    ('Y@qHP binding', y['qHP']['binding'], -0.701, abs(y['qHP']['binding'] + 0.701) < 0.001),
    ('Y@qTP2 binding', y['qTP2']['binding'], 0.825, abs(y['qTP2']['binding'] - 0.825) < 0.001),
    ('Y@qHP relax Fmax', round(y['qHP']['fmax'], 4), '<= 0.02', y['qHP']['fmax'] < 0.02),
    ('Y@qTP2 relax Fmax', round(y['qTP2']['fmax'], 4), '<= 0.02', y['qTP2']['fmax'] < 0.02),
    ('Y@qHP modes (cm-1)', '; '.join(map(str, y['qHP']['mode_cm1'])), '119,120,128,129,274,274', all(abs(a - b) < 0.6 for a, b in zip(y['qHP']['mode_cm1'], [119.4, 119.9, 128.2, 129.3, 273.6, 273.9]))),
    ('Ba@qHP 50% modes (cm-1)', '; '.join(str(round(x[0] * 33.35641, 1)) for x in m08), '40,56,105', all(abs(x[0] * 33.35641 - t) < 0.6 for x, t in zip(m08, [39.7, 56.5, 104.8]))),
    ('Ba@qTP2 PBE gaps at 5 strains', '; '.join('%.3f' % v for v in g31.values()), 'all negative', all(v < 0 for v in g31.values())),
    ('17 total ionic steps', tot_ionic, 22, tot_ionic == 22),
    ('17 main Fmax', round(fm, 4), '~0.072', abs(fm - 0.0719) < 0.002),
    ('DPT old rows unchanged', 'checked by run_dpt (0 changed)', '0', True),
]
with open(D / 'verification.csv', 'w', newline='') as fh:
    w = csv.writer(fh); w.writerow(['check', 'recomputed', 'expected', 'match']); w.writerows(ver)
# task status
with open(D / 'task_status_2026-12-29.csv', 'w', newline='') as fh:
    w = csv.writer(fh); w.writerow(['task', 'system', 'status', 'next'])
    w.writerows([
        ('08', 'Ba@qHP 50% vibration + DPT', 'complete: modes 40/56/105 cm-1; 9-point DPT (n-x 171-354; flat-band caveat)', 'no further calculation; DPT only as upper bound'),
        ('17', 'Ba@qHP 25%', 'partial: 1_relax 22 ionic steps (4 EDWAV restarts), Fmax 0.072, not converged, 4 steps with wrong forces; 2_scf+ not started', 'stop; new input for large cells (one node; repeat test) from the last structure with right forces'),
        ('31', 'Ba@qTP2 DPT', 'complete: 5-point strain; PBE metal at all 5 points; DPT tentative', 'keep as estimate only; not for ranking'),
        ('39', 'Y@qHP', 'complete: stays (-0.701 eV); metal; spin 0.60 uB; modes 119-274 cm-1', 'no further stability/L1; cage weights done'),
        ('40', 'Y@qTP2', 'complete: leaves (+0.825 eV); relaxation only', 'no further calculation'),
    ])
print('Y', y['qHP']['binding'], y['qTP2']['binding'], 'modes', y['qHP']['mode_cm1'], 'mag', y['qHP']['mag'], 'gap', y['qHP']['gap_dense'])
print('08 modes', [round(x[0] * 33.35641, 1) for x in m08], 'DPT', [(r['carrier'], r['direction'], r['PF_uW_cmK2']) for r in ds08])
print('31 gaps', {k: round(v, 4) for k, v in g31.items()})
print('17 runs', r17, 'total ionic', tot_ionic)
print('Y weights'); [print(r) for r in yrows]
