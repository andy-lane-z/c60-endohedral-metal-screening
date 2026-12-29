#!/usr/bin/env python3
"""Transport with relaxation times from deformation-potential theory (DPT, acoustic phonons) instead of a constant tau.

1. fits      C2D and E1 from the strain series (9 points per system), for four energy references
2. tau       Takagi formula, tau = hbar^3 C2D / (kB T m_d E1^2), and the same theory without the parabolic-band
             assumption, 1/tau_a(E) = 2 pi kB T E1_a^2 g(E) / (hbar C2D_a), g = DOS per spin, area and energy
             (identical to Takagi for one parabolic valley, g = m_d / 2 pi hbar^2)
3. all q     a carrier moving along a is scattered by phonons travelling in every direction, not only along a, so E1_a^2/C2D_a
             is replaced by  2 <Qa^2/Q^2 [E_LA(th)^2/C_LA(th) + E_TA(th)^2/C66]>  (average over the scattering vectors q of an
             elliptical valley; Q = q in the coordinates where the valley is a circle), with
             E_LA = E1x cos^2 + E1y sin^2,  E_TA = (E1y - E1x) sin cos.  It equals E1^2/C2D for an isotropic sheet; for a
             circular valley it is (5 E1x^2 + 2 E1x E1y + E1y^2)/8C for LA (compare Lang et al., PRB 94, 235306) plus
             (E1x - E1y)^2/8C66 for TA.  E1_eff is the E1 that gives this rate in the usual formula.  The shear term of the
             band edge is neglected (zero with a mirror plane).  C12 and C66: metal-free sheets, PBEsol, Peng, Nano Lett. 2023
             (arXiv 2212.11293, table II).
4. transport BoltzTraP2 bands with tau_a(E): S, sigma, kappa_e, PF and ZT(kappa_L).  *_own_direction: step 3 left out.

Energy reference: mean of the vacuum levels above and below the sheet.  A long-wave strain modulates the sheet dipole;
its potential is +p/2eps0 above and -p/2eps0 below and vanishes far away, so the mean is the common zero of the sheet.
Band edges are followed at fixed k and band index (the k point and band of the unstrained edge).

usage (repository root, needs BoltzTraP2; about 40 s):
    python3 calculations/transport_dpt_2026-12-25/scripts/run_dpt.py [--work DIR] [--jobs 4] [--add Sr_qTP2=FOLDER ...] [--one-percent]
FOLDER holds eps_0, x_*, y_*, each with 2_static/ (OUTCAR and EIGENVAL, plain or .gz; POSCAR).  Names as in
run_screening.py.  Once new series are in the repository, move them from --add to SERIES below.
--one-percent uses only the points 0 and +-1 % (all that inputs/stability_and_L1 calculates) and compares the power factors at
300 K with data/dpt_summary.csv; it writes data/check_one_percent.csv and leaves the other tables as they are.
"""
import argparse, csv, glob, gzip, itertools, os, re, sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.dirname(HERE); CALC = os.path.dirname(OUT)
sys.path.insert(0, f'{CALC}/transport_screening_2026-12-25/scripts')
import run_screening as RS                                                               # noqa: E402

E, HBAR, KB, ME = 1.602176634e-19, 1.054571817e-34, 1.380649e-23, 9.1093837015e-31
HB2_ME = 7.619964                                                                        # hbar^2/m_e, eV A^2
SERIES = {'qHP_pristine': 'round5_2026-12-18/calculations/transport_stage2/adp_strain/qHP_pristine',
          'qTP2_pristine': 'round5_2026-12-18/calculations/transport_stage2/adp_strain/qTP2_pristine',
          'Ca_qHP': 'round6_2026-12-21/calculations/adp_strain/Ca_qHP',
          'Ba_qHP': 'round6_2026-12-21/calculations/adp_strain/Ba_qHP',
          'Sr_qTP2': 'round8_2026-12-26/calculations/dpt/Sr_qTP2',
          'Ca_qTP2': 'round8_2026-12-26/calculations/dpt/Ca_qTP2',
          'Ba_qHP_50pct': 'round10_2026-12-29/calculations/08_Ba_qHP_50pct/6_strain',
          'Ba_qTP2': 'round10_2026-12-29/calculations/31_Ba_qTP2_100pct/6_strain'}
LATE = {('Ca_qHP', 'y_p1.0pct'): 'round7_2026-12-25/calculations/stage4/Ca_qHP_adp_strain_y_p1.0pct_static'}
REFS = {'vacmean': lambda r: 0.5 * (r['up'] + r['lo']), 'core': lambda r: r['core'], 'upper': lambda r: r['up'], 'lower': lambda r: r['lo']}
C12_C66 = {'qHP': (22.5, 60.6), 'qTP2': (22.9, 53.4)}                                    # N/m
TEMPS = (300., 500., 700.); KL = (1, 3, 5, 10, 30, 100)


def strain_point(job):
    name, d = job; tag = d.split('/')[-2]; d = f'{CALC}/{LATE[name, tag]}' if (name, tag) in LATE else d
    o = d + '/OUTCAR'; t = (open(o, errors='replace') if os.path.exists(o) else gzip.open(o + '.gz', 'rt', errors='replace')).read()
    assert 'General timing' in t and 'EDIFF is reached' in t, d
    nel, k, e = RS.eigenval(d); L = open(d + '/POSCAR').read().split('\n'); nc = int(L[6].split()[0]); assert L[5].split()[0] == 'C'
    lat = np.array([[float(x) for x in L[i].split()] for i in (2, 3, 4)]) * float(L[1])
    blk = t[t.rfind('average (electrostatic) potential at core'):][:40000].split('\n \n')[0]
    core = [float(x) for _, x in re.findall(r'\s+(\d+)\s+(-?\d+\.\d+)', blk)][:nc]
    up, lo = (float(x) for x in re.findall(r'vacuum level on the upper side and lower side of the slab\s+(\S+)\s+(\S+)', t)[-1])
    eps = 0. if tag == 'eps_0' else float(tag[2:].replace('pct', '').replace('p', '+').replace('m', '-')) / 100
    return name, tag, dict(eps=eps, E=float(re.findall(r'energy\(sigma->0\) =\s*(-?\d+\.\d+)', t)[-1]), ref=dict(core=np.mean(core), up=up, lo=lo),
                           n=nel // 2, k=k, e=e, S0=np.linalg.norm(np.cross(lat[0], lat[1])))


def fit(x, y, deg):
    p = np.polyfit(x, y, deg); r = y - np.polyval(p, x); return p, 1 - (r ** 2).sum() / ((y - y.mean()) ** 2).sum()


def masses(name):
    """finite differences on the dense PBE mesh; k and -k are the same stored point"""
    folder = f'{CALC}/{RS.SYS[name][0]}'; nel, k, e = RS.eigenval(folder); n = nel // 2
    L = open(folder + '/POSCAR').read().split('\n'); lat = np.array([[float(x) for x in L[i].split()] for i in (2, 3, 4)]) * float(L[1])
    nk = [int(x) for x in [l.split() for l in open(folder + '/KPOINTS').read().split('\n') if l.strip()][3][:2]]; rec = 2 * np.pi * np.linalg.inv(lat).T
    f = lambda q: tuple(np.round(np.round(q, 5) % 1.0, 5) % 1.0); key = {}
    for i, q in enumerate(k): key.setdefault(f(q[:2]), i); key.setdefault(f(-q[:2]), i)
    out = {}
    for c, ib, ik in (('n', n, e[:, n].argmin()), ('p', n - 1, e[:, n - 1].argmax())):
        for a in (0, 1):
            s = np.eye(2)[a] / nk[a]; dk = np.linalg.norm(rec[a]) / nk[a]
            out[c, 'xy'[a]] = abs(HB2_ME / ((e[key[f(k[ik, :2] + s)], ib] + e[key[f(k[ik, :2] - s)], ib] - 2 * e[ik, ib]) / dk ** 2))
    return out


def e1_all_directions(E, C, m, a, c12, c66, TA=True):
    """effective |E1| along a (0 or 1) for phonons of every direction; E, C, m = values along x and y"""
    t = np.linspace(0, 2 * np.pi, 3601)[:-1]; q = np.array([np.sqrt(m[0]) * np.cos(t), np.sqrt(m[1]) * np.sin(t)]); c2, s2 = q ** 2 / (q ** 2).sum(0)
    la = (E[0] * c2 + E[1] * s2) ** 2 / (C[0] * c2 ** 2 + C[1] * s2 ** 2 + 2 * (c12 + 2 * c66) * c2 * s2); ta = (E[0] - E[1]) ** 2 * c2 * s2 / c66 if TA else 0.
    return np.sqrt((2 * (np.cos(t), np.sin(t))[a] ** 2 * (la + ta)).mean() * C[a])


def deformation(name, D):
    z = D['eps_0']; n = z['n']; edge = {'n': (z['e'][:, n].argmin(), n), 'p': (z['e'][:, n - 1].argmax(), n - 1)}; m = masses(name); rows = []
    for a in 'xy':
        P = sorted([v for t, v in D.items() if t == 'eps_0' or t.startswith(a + '_')], key=lambda p: p['eps']); x = np.array([p['eps'] for p in P])
        q, R2 = fit(x, np.array([p['E'] for p in P]), 2); C2D = 2 * q[0] / z['S0'] * 16.0217663
        for c in 'np':
            ik, ib = edge[c]; r = dict(system=name, direction=a, carrier=c, n_strain=len(P), C2D_N_per_m=C2D, C2D_R2=R2,
                                       edge_k='(%.3f,%.3f)' % tuple(np.abs(z['k'][ik, :2])))
            for ref, g in REFS.items():
                p1, r2 = fit(x, np.array([p['e'][ik, ib] - g(p['ref']) for p in P]), 1); r[f'E1_{ref}_eV'], r[f'R2_{ref}'] = p1[0], r2
            md = np.sqrt(m[c, 'x'] * m[c, 'y']); r.update(m_x=m[c, 'x'], m_y=m[c, 'y'], m_d=md)
            r['tau_Takagi_300K_s'] = HBAR ** 3 * C2D / (KB * 300 * md * ME * (r['E1_vacmean_eV'] * E) ** 2)
            r['tau_Takagi_core_ref_300K_s'] = HBAR ** 3 * C2D / (KB * 300 * md * ME * (r['E1_core_eV'] * E) ** 2)
            r['note'] = '; '.join(filter(None, ['E1 fit R2 < 0.9' if r['R2_vacmean'] < .9 else '', 'flat band: Takagi formula not valid' if max(m[c, 'x'], m[c, 'y']) > 20 else '', 'PBE metallic (HSE 0.14 eV); only 0 and +-1% strain: tentative' if name == 'Ba_qTP2' else '']))
            rows.append(r)
    par = {(r['direction'], r['carrier']): r for r in rows}; cs = C12_C66['qTP2' if 'qTP2' in name else 'qHP']
    for r in rows:
        x, y = par['x', r['carrier']], par['y', r['carrier']]; g = lambda k: (x[k], y[k]); v = (g('E1_vacmean_eV'), g('C2D_N_per_m')); m = (r['m_x'], r['m_y']); a = 'xy'.index(r['direction'])
        r['E1_eff_LA_eV'] = e1_all_directions(*v, m, a, *cs, TA=False); r['E1_eff_eV'] = e1_all_directions(*v, m, a, *cs)
        r['E1_eff_C66_minus30pct_eV'] = e1_all_directions(*v, m, a, cs[0], 0.7 * cs[1]); r['E1_eff_circular_eV'] = e1_all_directions(*v, (1., 1.), a, *cs)
    return rows


def bands(folder, nel, scissor):
    """same interpolation as run_btp2.py (window 2 eV, multiplier 20)"""
    from BoltzTraP2 import dft, fite, sphere, units
    d = dft.DFTData(folder); d.nelect = nel; ef = d.fermi; d.bandana(emin=ef - 2 * units.eV, emax=ef + 2 * units.eV)
    ik = sphere.calc_reciprocal_iksubset(d.atoms, d.magmom, d.kpoints); d.kpoints = d.kpoints[ik]; d.ebands = np.sort(d.ebands[:, ik], axis=0)
    n = int(round(d.nelect / d.dosweight)); d.ebands[n:] += scissor * units.eV
    mid = 0.5 * (d.ebands[n - 1].max() + d.ebands[n].min()); mult = 20
    while True:
        eq = sphere.get_equivalences(d.atoms, d.magmom, mult * len(d.kpoints))
        try: co = fite.fitde3D(d, eq); break
        except ValueError: mult *= 2; assert mult <= 160
    eb, vv, _ = fite.getBTPbands(eq, co, d.get_lattvec())
    return d, eb, vv, mid


def transport(job):
    name, mode, folder, nel, sc, D, e1 = job
    from BoltzTraP2 import bandlib as BL, units
    d, eb, vv, mid = bands(folder, nel, sc); eps, dos, vvdos, _ = BL.BTPDOS(eb, vv, npts=8000)
    cell = np.array(d.atoms.get_cell()); area = np.linalg.norm(np.cross(cell[0], cell[1])); c_m = np.linalg.norm(cell[2]) * 1e-10
    hartree = 27.211386245988 * E; g = dos / hartree / (area * 1e-20)                      # 1/(J m^2), per spin
    par = {(r['direction'], r['carrier']): r for r in D}; side = np.where(eps > mid, 'n', 'p'); mur = mid + np.linspace(-1.2, 1.2, 1201) * units.eV
    rows = []; tau_edge = {}
    for T in TEMPS:
        tau = np.zeros((2, len(eps))); Tr = np.array([T])
        for a, c in itertools.product((0, 1), 'np'):
            r = par['xy'[a], c]; ok = (side == c) & (g > 0)
            tau[a, ok] = HBAR * r['C2D_N_per_m'] / (2 * np.pi * KB * T * (r[e1] * E) ** 2 * g[ok])
        w = vvdos.copy()
        for i, j in itertools.product(range(3), repeat=2):
            w[i, j] = vvdos[i, j] * (tau[i] if i == j and i < 2 else 0.)
        w[2, 2] = vvdos[2, 2] * 1e-14                                                      # z: only keeps the tensors invertible
        N, L0, L1, L2, _ = BL.fermiintegrals(eps, dos, w, mur=mur, Tr=Tr, dosweight=d.dosweight)
        N0, l0, l1, l2, _ = BL.fermiintegrals(eps, dos, vvdos, mur=mur, Tr=Tr, dosweight=d.dosweight)
        s, S, ke, _ = BL.calc_Onsager_coefficients(L0, L1, L2, mur, Tr, d.get_volume()); s0, *_ = BL.calc_Onsager_coefficients(l0, l1, l2, mur, Tr, d.get_volume())
        for i in range(len(mur)):
            dn = -(N[0, i] + d.nelect)
            for a in (0, 1):
                sg = s[0, i, a, a] * c_m / RS.TEFF
                rows.append(dict(T_K=T, dn_e_per_cell=dn, n2D_cm2=dn / area * 1e16, direction='xy'[a], S_uVK=S[0, i, a, a] * 1e6, sigma_S_per_m=sg,
                                 PF_uW_cmK2=S[0, i, a, a] ** 2 * sg * 1e4, kappa_e_W_mK=ke[0, i, a, a] * c_m / RS.TEFF, tau_eff_s=s[0, i, a, a] / s0[0, i, a, a] if s0[0, i, a, a] > 0 else 0.))
    return name, mode, e1, rows


def write(path, rows, z=False):
    f = lambda v: f'{v:.4g}' if isinstance(v, (float, np.floating)) else v
    fh = gzip.GzipFile(path, 'wb', mtime=0) if z else open(path, 'wb')
    L = [','.join(rows[0])] + [','.join(str(f(v)).replace(',', ' ') if k != 'edge_k' else '"%s"' % v for k, v in r.items()) for r in rows]
    fh.write(('\n'.join(L) + '\n').encode()); fh.close()


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--work', default='tmp/dpt'); ap.add_argument('--jobs', type=int, default=4)
    ap.add_argument('--add', nargs='*', default=[]); ap.add_argument('--one-percent', action='store_true')
    a = ap.parse_args(); a.out = f'{a.work}/one_percent' if a.one_percent else f'{OUT}/data'
    SERIES.update({s: os.path.abspath(d) for s, d in (x.split('=') for x in a.add)}); os.makedirs(a.out, exist_ok=True)
    os.environ.update(OMP_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1'); os.makedirs(a.work, exist_ok=True)
    with ProcessPoolExecutor(a.jobs) as ex:
        pts = {s: {} for s in SERIES}
        for s, t, v in ex.map(strain_point, [(s, d) for s, r in SERIES.items() for d in sorted(glob.glob(os.path.join(CALC, r, '*/2_static')))
                                              if not (a.one_percent and '0.5pct' in d)]): pts[s][t] = v
        DEF = {s: deformation(s, D) for s, D in pts.items()}; write(f'{a.out}/deformation_potentials.csv', sum(DEF.values(), []))
        jobs = []
        for s in SERIES:
            nel, sc, _ = RS.prepare(s, a.work)
            jobs += [(s, m, f'{a.work}/{m}_{s}', nel, sc if m == 'rigid' else 0., DEF[s], e1) for e1 in ('E1_eff_eV', 'E1_vacmean_eV') for m in ('rigid', 'hsek')]
        res = list(ex.map(transport, jobs))
    out = []; best = lambda R, T, c, a: max((r for r in R if r['T_K'] == T and r['direction'] == a and abs(r['n2D_cm2']) <= RS.NMAX and (r['dn_e_per_cell'] > 0) == (c == 'n') and (r['S_uVK'] < 0) == (c == 'n')),
                                           key=lambda r: r['PF_uW_cmK2'], default=dict(PF_uW_cmK2=0.))
    own = {(s, m): R for s, m, e1, R in res if e1 == 'E1_vacmean_eV'}
    for s, mode, R in [(s, m, R) for s, m, e1, R in res if e1 == 'E1_eff_eV']:
        if mode == 'rigid': write(f'{a.out}/dpt_{s}_rigid.csv.gz', R, True)
        for T, c, a_ in itertools.product(TEMPS, 'np', 'xy'):
            q = [r for r in R if r['T_K'] == T and r['direction'] == a_ and abs(r['n2D_cm2']) <= RS.NMAX and (r['dn_e_per_cell'] > 0) == (c == 'n') and (r['S_uVK'] < 0) == (c == 'n')]
            if not q: continue
            b = max(q, key=lambda r: r['PF_uW_cmK2']); d = next(r for r in DEF[s] if (r['direction'], r['carrier']) == (a_, c))
            o = dict(system=s, filling_pct=100 * RS.SYS[s][2], hse_treatment=mode, T_K=T, carrier=c, direction=a_, E1_eV=d['E1_vacmean_eV'], E1_R2=d['R2_vacmean'], E1_eff_eV=d['E1_eff_eV'], tau_Takagi_s=d['tau_Takagi_300K_s'] * 300 / T * (d['E1_vacmean_eV'] / d['E1_eff_eV']) ** 2,
                     tau_eff_at_PFmax_s=b['tau_eff_s'], PF_uW_cmK2=b['PF_uW_cmK2'], PF_own_direction_uW_cmK2=best(own[s, mode], T, c, a_)['PF_uW_cmK2'], S_uVK=b['S_uVK'], n2D_cm2=b['n2D_cm2'], kappa_e_W_mK=b['kappa_e_W_mK'])
            for kl in KL: o[f'ZT_kappaL_{kl}'] = max((r['PF_uW_cmK2'] * 1e-4 * T / (r['kappa_e_W_mK'] + kl) for r in q))
            out.append(o)
    write(f'{a.out}/dpt_summary.csv', out); print('done:', len(out), 'rows')
    if a.one_percent:
        k = lambda r: (r['system'], r['hse_treatment'], float(r['T_K']), r['carrier'], r['direction']); new = {k(r): r for r in out}; cmp = []
        for r in csv.DictReader(open(f'{OUT}/data/dpt_summary.csv')):
            if float(r['T_K']) == 300 and k(r) in new:
                p, q = float(r['PF_uW_cmK2']), new[k(r)]['PF_uW_cmK2']; cmp.append(dict(system=r['system'], hse_treatment=r['hse_treatment'], T_K=300, carrier=r['carrier'], direction=r['direction'], PF_all_points_uW_cmK2=p, PF_one_percent_points_uW_cmK2=q, change_pct=100 * (q / p - 1)))
        write(f'{OUT}/data/check_one_percent.csv', cmp); print(len(cmp), 'values compared, largest change %.0f %%' % max(abs(r['change_pct']) for r in cmp))
