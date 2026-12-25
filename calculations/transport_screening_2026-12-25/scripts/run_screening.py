#!/usr/bin/env python3
"""Power-factor screening of the ten gapped networks, with two treatments of the HSE06 correction.

  rigid : conduction bands shifted by a scissor = gap(HSE) - gap(PBE), both on the SAME (HSE) k points
  hsek  : every band shifted by [E_HSE - E_PBE](k), Fourier-interpolated from the coarse HSE mesh

usage (repository root, needs BoltzTraP2):
    python3 calculations/transport_screening_2026-12-25/scripts/run_screening.py [--work DIR] [--jobs 4]
Writes data/scissors.csv, data/power_factor_summary.csv, data/zt_vs_kappaL.csv and btp2/btp2_<system>_rigid.csv.gz
(all systems; metal-filled qTP2 also _hsek; read by figures/make_figures.py for Figs 8 and 10).
"""
import argparse, csv, gzip, itertools, os, shutil, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.dirname(HERE)
CALC = os.path.dirname(OUT); TOOLS = os.path.join(os.path.dirname(CALC), 'inputs/transport_stage4_inputs/scripts')
RY = 13.605693122994; TEFF = 7e-10; NMAX = 1e14; TAU = 1e-14
R4 = 'round4_2026-12-14/calculations/transport_stage1/'; R5 = 'round5_2026-12-18/calculations/'
R6 = 'round6_2026-12-21/calculations/hse_gap/'; R7 = 'round7_2026-12-25/calculations/electronic/A_qTP2_%s_full_filling/'
DD = '/3_dense_dos_boltztrap'
# name: (dense PBE folder, HSE folder, filling of the calculated cell, scissor used on 2026-12-21)
SYS = {'qHP_pristine': (R4 + 'qHP_pristine' + DD, R6 + 'qHP_pristine', 0.0, .5695),
       'qTP2_pristine': (R4 + 'qTP2_pristine' + DD, R4 + 'qTP2_pristine/5_hse_gap_optional', 0.0, .559)}
for m, s in zip(('Ca', 'Sr', 'Ba'), (.2879, .2461, .2017)):
    SYS[f'{m}_qHP'] = (R4 + f'{m}_qHP' + DD, R5 + f'transport_stage2/hse_gap/{m}_qHP', 1.0, s)
for m, s in zip(('Ca', 'Ba'), (.3144, .2825)):
    SYS[f'{m}_qHP_50pct'] = (R5 + f'filling_50pct/{m}_qHP_50pct' + DD, R6 + f'{m}_qHP_50pct', 0.5, s)
for m in ('Ca', 'Sr', 'Ba'):
    SYS[f'{m}_qTP2'] = ((R7 % m) + DD[1:], (R7 % m) + '4_hse_gap', 1.0, None)
net = lambda s: 'qTP2' if 'qTP2' in s else 'qHP'
MESH = {'qHP': (4, 3), 'qTP2': (4, 4)}          # HSE meshes
EFULL = {'qHP': 4, 'qTP2': 2}                   # electrons donated per cell at 100 % filling


def eigenval(folder):
    p = os.path.join(CALC, folder, 'EIGENVAL'); p = p if os.path.exists(p) else p + '.gz'
    L = (gzip.open(p, 'rt') if p.endswith('.gz') else open(p)).read().split('\n')
    nel, nk, nb = (int(float(x)) for x in L[5].split()[:3]); i, k, e = 6, [], []
    for _ in range(nk):
        while not L[i].strip(): i += 1
        k.append([float(x) for x in L[i].split()[:3]]); i += 1
        e.append([float(L[i + j].split()[1]) for j in range(nb)]); i += nb
    return nel, np.array(k), np.array(e)


def gap(n, k, e):
    v, c = e[:, n - 1], e[:, n]; iv, ic = v.argmax(), c.argmin()
    f = lambda q: '(%.3f,%.3f)' % tuple(np.abs(q[:2]))
    return c[ic] - v[iv], f(k[iv]), f(k[ic])


def stars(n1, n2):
    """shortest lattice vectors, one per +-R class of the n1 x n2 mesh: as many as there are k points"""
    seen, out = set(), []
    for a, b in sorted(itertools.product(range(-n1, n1 + 1), range(-n2, n2 + 1)), key=lambda r: (r[0] / n1) ** 2 + (r[1] / n2) ** 2):
        key = min((a % n1, b % n2), (-a % n1, -b % n2))
        if key not in seen: seen.add(key); out.append((a, b))
    return np.array(out)


def prepare(name, work):
    dense, hse, _, old = SYS[name]
    nel, kd, ed = eigenval(dense); _, kh, eh = eigenval(hse); n = nel // 2
    match = []
    for q in kh:
        r = np.minimum(*[np.abs((x := kd - s * q) - np.round(x)).max(axis=1) for s in (1, -1)])
        assert r.min() < 1e-4, f'{name}: HSE k point {q} not in the dense mesh'; match.append(r.argmin())
    ep = ed[match]
    gh, vh, ch = gap(n, kh, eh); gs, vs, cs = gap(n, kh, ep); gd, vd, cd = gap(n, kd, ed)
    # k-dependent correction
    R = stars(*MESH[net(name)]); nb = min(eh.shape[1], ed.shape[1]) - 4
    A = np.cos(2 * np.pi * kh[:, :2] @ R.T); assert A.shape[0] == A.shape[1]
    dE = np.cos(2 * np.pi * kd[:, :2] @ R.T) @ np.linalg.solve(A, eh[:, :nb] - ep[:, :nb])
    e2 = ed.copy(); e2[:, :nb] += dE; e2[:, nb:] += dE[:, -1:]; e2 = np.sort(e2, axis=1)
    g2, v2, c2 = gap(n, kd, e2)
    g_rigid = f'{work}/rigid_{name}'; g_hsek = f'{work}/hsek_{name}'
    subprocess.run([sys.executable, f'{TOOLS}/eigenval_to_gene.py', f'{CALC}/{dense}', g_rigid, '--name', name], check=True, stdout=subprocess.DEVNULL)
    os.makedirs(g_hsek, exist_ok=True); shutil.copy(f'{g_rigid}/{name}.structure', g_hsek)
    ef = 0.5 * (e2[:, n - 1].max() + e2[:, n].min())
    with open(f'{g_hsek}/{name}.energy', 'w') as f:
        f.write(f'{name}\n{len(kd)} 1 {ef / RY:.10f}\n')
        for k, x in zip(kd, e2):
            f.write('%.10f %.10f %.10f %d\n' % (*k, len(x)) + ''.join(f'{y / RY:.10f}\n' for y in x))
    w = lambda e, b: float(np.ptp(e[:, b]))
    return nel, gh - gs, dict(system=name, gap_HSE_mesh_eV=gh, HSE_VBM=vh, HSE_CBM=ch, gap_PBE_same_k_eV=gs, PBE_same_k_VBM=vs, PBE_same_k_CBM=cs,
        gap_PBE_dense_eV=gd, PBE_dense_VBM=vd, PBE_dense_CBM=cd, scissor_same_k_eV=gh - gs, scissor_used_2026_12_21_eV=old if old else '',
        gap_HSE_interpolated_dense_eV=g2, interp_VBM=v2, interp_CBM=c2,
        VB_width_HSE_over_PBE=w(eh, n - 1) / w(ep, n - 1), CB_width_HSE_over_PBE=w(eh, n) / w(ep, n))


def btp2(name, mode, nel, sc, work):
    out = f'{work}/btp2_{name}_{mode}.csv'
    env = dict(os.environ, OMP_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1')
    r = subprocess.run([sys.executable, f'{TOOLS}/run_btp2.py', f'{work}/{mode}_{name}', '--name', name, '--nelect', str(nel), '--scissor',
        f'{sc if mode == "rigid" else 0:.4f}', '--mult', '20', '--murange', '1.5', '--nmu', '601', '--window', '2.0', '--npts', '8000', '--out', out],
        capture_output=True, text=True, env=env)
    if r.returncode: raise RuntimeError(f'{name} {mode}: {r.stderr[-800:]}')
    rows = list(csv.DictReader(open(out)))
    return {k: np.array([float(x[k]) for x in rows]) for k in rows[0]}


def select(d, name, T, typ, c, reachable):
    """rows of the wanted carrier type whose Seebeck sign agrees with it (excludes the bipolar region)"""
    n, S = d['dn_e_per_cell'], d[f'S_{c}_uVK']; fill = SYS[name][2] + n / EFULL[net(name)]
    ok = (d['T'] == T) & (np.abs(d['n2D_cm2']) <= NMAX) & (((n > 0) & (S < 0)) if typ == 'n' else ((n < 0) & (S > 0)))
    return (ok & (fill >= 0) & (fill <= 1) if reachable else ok), fill


def write(path, rows):
    f4 = lambda v: f'{v:.4g}' if isinstance(v, (float, np.floating)) else v
    with open(path, 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]), lineterminator='\n'); w.writeheader(); w.writerows({k: f4(v) for k, v in r.items()} for r in rows)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--work', default='tmp/screening'); ap.add_argument('--jobs', type=int, default=4); a = ap.parse_args()
    os.makedirs(a.work, exist_ok=True)
    prep = {s: prepare(s, a.work) for s in SYS}
    write(f'{OUT}/data/scissors.csv', [p[2] for p in prep.values()])
    todo = [(s, m) for s in SYS for m in ('rigid', 'hsek')]
    with ThreadPoolExecutor(a.jobs) as ex:
        res = dict(zip(todo, ex.map(lambda t: btp2(*t, prep[t[0]][0], prep[t[0]][1], a.work), todo)))
    pf, zt = [], []
    for (s, mode), d in res.items():
        for T, typ, c in itertools.product((300., 500., 700.), 'np', ('xx', 'yy')):
            ok, fill = select(d, s, T, typ, c, False)
            if not ok.any(): continue
            i = np.where(ok)[0][d[f'PF_teff_{c}_per_tau'][ok].argmax()]
            P = d[f'PF_teff_{c}_per_tau'][i]
            pf.append(dict(system=s, hse_treatment=mode, T_K=T, carrier=typ, direction=c, PF_over_tau_W_mK2s=P, PF_uW_cmK2_tau1e_14=P * TAU * 1e4,
                S_uVK=d[f'S_{c}_uVK'][i], n2D_cm2=d['n2D_cm2'][i], dn_e_per_cell=d['dn_e_per_cell'][i], filling_needed_pct=fill[i] * 100,
                reachable_by_filling='yes' if -1e-9 <= fill[i] <= 1 + 1e-9 else 'no'))
            ok, fill = select(d, s, T, typ, c, True)
            if not ok.any(): continue
            p = d[f'PF_teff_{c}_per_tau'][ok] * TAU; ke = d[f'kappa_e_sheet_{c}_per_tau'][ok] / TEFF * TAU
            row = dict(system=s, hse_treatment=mode, T_K=T, carrier=typ, direction=c, PFmax_uW_cmK2=p.max() * 1e4, kappa_e_at_PFmax_W_mK=ke[p.argmax()])
            for kl in (1, 3, 5, 10, 30, 100): row[f'ZT_kappaL_{kl}'] = (p * T / (ke + kl)).max()
            zt.append(row)
    write(f'{OUT}/data/power_factor_summary.csv', pf); write(f'{OUT}/data/zt_vs_kappaL.csv', zt)
    for s in SYS:
        for m in ('rigid', 'hsek') if s in ('Ca_qTP2', 'Sr_qTP2', 'Ba_qTP2') else ('rigid',):
            with open(f'{a.work}/btp2_{s}_{m}.csv', 'rb') as fi, gzip.GzipFile(f'{OUT}/btp2/btp2_{s}_{m}.csv.gz', 'wb', mtime=0) as fo: shutil.copyfileobj(fi, fo)
    print('done:', len(pf), 'power-factor rows')
