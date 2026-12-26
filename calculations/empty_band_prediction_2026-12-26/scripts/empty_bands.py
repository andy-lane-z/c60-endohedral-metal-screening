#!/usr/bin/env python3
"""Do the empty bands of the metal-free network tell what a filled network does?  No new VASP calculation.
    python3 calculations/empty_band_prediction_2026-12-26/scripts/empty_bands.py            (about 10 s)

1. band_overlap.csv    PBE bands of every filled network against those of the empty network on the same k path.  The bands
                       that take the electrons of the metal are aligned by their mean energy; rms = what is left after that.
2. band_edges.csv      band edges, effective masses and deformation potentials.  'expected' = read from the strain series of
                       the EMPTY network for the edges on both sides of its next gap (2 electrons per cage added);
                       'calculated' = strain series of the filled network itself.
3. added_electrons.csv energy of 0 to 2 added electrons per cage in the empty bands of both networks, from the vacuum level.
4. hse_check.csv       the same comparison of the bands with HSE06, on the coarse HSE meshes.
5. band_pairs.csv      space group (spglib, 0.05 A) and splitting of the two lowest empty bands of qHP on the zone boundary: they stick
                       together as long as a glide plane makes the two cages of the cell equivalent, so 1 electron per cage is a metal.
6. half_filling.csv    half of the cages filled: the filled cage gets a site energy lower by D, E = (a+b)/2 -+ sqrt(((a-b)/2)^2 + (D/2)^2)
                       with the bands a, b of the empty network.  qHP: D fitted to the DFT bands.  qTP2 (checkerboard, not calculated
                       yet): largest gap that this model allows for the same D.
7. neutral_metals.csv  Be and Mg: the narrow s level of the metal stays filled, the band of the network above it stays empty.
"""
import csv, glob, gzip, os, re, sys
import numpy as np
from scipy.optimize import minimize_scalar

HERE = os.path.dirname(os.path.abspath(__file__)); OUT = f'{os.path.dirname(HERE)}/data'; C = os.path.dirname(os.path.dirname(HERE))
sys.path[:0] = [f'{C}/{d}/scripts' for d in ('transport_dpt_2026-12-25', 'transport_screening_2026-12-25', 'polymerisation_rigid_band_2026-12-25')]
import rigid_band as RB, run_dpt as D, run_screening as RS                               # noqa: E402

T1 = 'round4_2026-12-14/calculations/transport_stage1'; R7 = 'round7_2026-12-25/calculations'
CAGES = {'qHP': 2, 'qTP2': 1}; EMPTY = {n: f'{T1}/{n}_pristine/2_bands' for n in CAGES}
PATHS = {('qHP', m, 100): f'{T1}/{m}_qHP/2_bands' for m in ('Na', 'Cs', 'Ca', 'Sr', 'Ba')} | {('qTP2', m, 100): f'{R7}/electronic/A_qTP2_{m}_full_filling/2_bands' for m in ('Ca', 'Sr', 'Ba')} | {
    ('qHP', 'Ca', 50): f'{R7}/stage4/Ca_qHP_50pct_bands', ('qHP', 'Ba', 50): 'round6_2026-12-21/calculations/bands/Ba_qHP_50pct'}
VAL = {'Na': 1, 'Cs': 1, 'Ca': 2, 'Sr': 2, 'Ba': 2}; rms = lambda x: float(np.sqrt(np.mean(np.square(x))))


def path_bands(d):
    """k points, energies, number of filled bands; a path may start with weighted points of the regular mesh"""
    nel, k, e = RS.eigenval(d); return k, e, nel // 2


def overlap(net, metal, pct):
    k0, e0, n0 = path_bands(EMPTY[net]); k, e, n = path_bands(PATHS[net, metal, pct]); assert np.allclose(k, k0, atol=1e-4), (net, metal, pct)
    taken = VAL[metal] * CAGES[net] * pct // 100 // 2; core = n - n0 - taken               # core = filled shells of the metal
    f, g = e[:, n0 + core:n0 + core + taken], e0[:, n0:n0 + taken]; s = f.mean() - g.mean(); nx = slice(n0 + taken, n0 + taken + 3)
    lo, hi = e[:, n - 1].max(), e[:, n].min(); lo0, hi0 = e0[:, n0 + taken - 1].max(), e0[:, n0 + taken].min()
    return dict(network=net, metal=metal, filling_pct=pct, electrons_per_cell=2 * taken, bands_that_take_them=taken, width_empty_eV=np.ptp(g), width_filled_eV=np.ptp(f), rms_taken_eV=rms(f - g - s),
                rms_next3_eV=rms(e[:, nx.start + core:nx.stop + core] - e0[:, nx] - s), shift_of_valence_bands_eV=float((e[:, n0 + core - 4:n0 + core] - s - e0[:, n0 - 4:n0]).mean()),
                gap_expected_eV=hi0 - lo0, gap_calculated_eV=hi - lo, alignment_eV=s)


def mass(name, q, ib):
    """effective masses (x, y) at k point q of band ib on the dense PBE mesh; the sign tells minimum (+) or maximum (-)"""
    folder = f'{C}/{RS.SYS[name][0]}'; _, k, e = RS.eigenval(folder); L = open(folder + '/POSCAR').read().split('\n'); lat = np.array([[float(x) for x in L[i].split()] for i in (2, 3, 4)]) * float(L[1])
    nk = [int(x) for x in [l.split() for l in open(folder + '/KPOINTS').read().split('\n') if l.strip()][3][:2]]; rec = 2 * np.pi * np.linalg.inv(lat).T
    f = lambda p: tuple(np.round(np.round(p, 5) % 1.0, 5) % 1.0); key = {}
    for i, p in enumerate(k): key.setdefault(f(p[:2]), i); key.setdefault(f(-p[:2]), i)
    i0 = key[f(q[:2])]; out = []
    for a in (0, 1):
        s = np.eye(2)[a] / nk[a]; dk = np.linalg.norm(rec[a]) / nk[a]; out.append(D.HB2_ME / ((e[key[f(q[:2] + s)], ib] + e[key[f(q[:2] - s)], ib] - 2 * e[i0, ib]) / dk ** 2))
    return out


def edges(name, pts, up):
    """both edges of the gap above `up` added bands: position, mass, deformation potentials (reference: mean vacuum level)"""
    z = pts['eps_0']; n = z['n'] + up; vac = lambda p: 0.5 * (p['ref']['up'] + p['ref']['lo']); net = 'qTP2' if 'qTP2' in name else 'qHP'; rows = []
    ser = {a: sorted([v for t, v in pts.items() if t == 'eps_0' or t.startswith(a + '_')], key=lambda p: p['eps']) for a in 'xy'}
    c2d = [2 * D.fit(np.array([p['eps'] for p in ser[a]]), np.array([p['E'] for p in ser[a]]), 2)[0][0] / z['S0'] * 16.0217663 for a in 'xy']
    for car, ib, ik in (('n', n, z['e'][:, n].argmin()), ('p', n - 1, z['e'][:, n - 1].argmax())):
        F = [D.fit(np.array([p['eps'] for p in ser[a]]), np.array([p['e'][ik, ib] - vac(p) for p in ser[a]]), 1) for a in 'xy']; E1 = [f[0][0] for f in F]; m = mass(name, z['k'][ik], ib)
        eff = [D.e1_all_directions(E1, c2d, np.abs(m), a, *D.C12_C66[net]) for a in (0, 1)]
        rows.append(dict(network=net, metal='none' if 'pristine' in name else name.split('_')[0], electrons_per_cage=2 * up // CAGES[net], source={0: 'calculated'}.get(up, 'expected'), carrier=car, edge_eV_from_vacuum=z['e'][ik, ib] - vac(z),
                         k_x=abs(z['k'][ik, 0]), k_y=abs(z['k'][ik, 1]), m_x=m[0], m_y=m[1], E1_x_eV=E1[0], E1_y_eV=E1[1], R2_x=F[0][1], R2_y=F[1][1], E1_eff_x_eV=eff[0], E1_eff_y_eV=eff[1]))
    return rows


def cell(p):
    L = open(p).read().split('\n'); lat = np.array([[float(x) for x in l.split()] for l in L[2:5]]) * float(L[1]); n = [int(x) for x in L[6].split()]; i = 8 if L[7].strip()[0] in 'DdCc' else 9
    return lat, np.array([[float(x) for x in l.split()[:3]] for l in L[i:i + sum(n)]]), np.repeat(range(1, len(n) + 1), n)


def pairs(metal, pct, folder, poscar):
    import spglib
    k, e, n = path_bands(folder); n0 = path_bands(EMPTY['qHP'])[2]; b = n - VAL.get(metal, 0) * CAGES['qHP'] * pct // 100 // 2; d = e[:, b + 1] - e[:, b]; x, y = np.isclose(k[:, 0], 0.5), np.isclose(k[:, 1], 0.5); assert b - n0 in (0, 4, 8)
    g = spglib.get_symmetry_dataset(cell(f'{C}/{poscar}/POSCAR'), symprec=0.05); return dict(network='qHP', metal=metal, filling_pct=pct, space_group=g.international, number=g.number, largest_splitting_on_XU_eV=d[x].max(), largest_splitting_on_UY_eV=d[y].max())


def half_filling():
    k0, e0, n0 = path_bands(EMPTY['qHP']); a, b = e0[:, n0], e0[:, n0 + 1]; up = lambda a, b, D: np.sqrt(((a - b) / 2) ** 2 + D * D / 4); gap = lambda a, b, D: ((a + b) / 2 + up(a, b, D)).min() - ((a + b) / 2 - up(a, b, D)).max(); rows = []
    n, k, e = RS.eigenval(RS.SYS['qTP2_pristine'][0]); n //= 2; m = [int(x) for x in [l.split() for l in open(f'{C}/{RS.SYS["qTP2_pristine"][0]}/KPOINTS').read().split('\n') if l.strip()][3][:2]]; g = np.full(m, np.nan)
    for q, x in zip(k, e[:, n]):
        for s in (1, -1): g[tuple(np.round(s * q[:2] * m).astype(int) % m)] = x
    for metal in ('Ca', 'Ba'):
        _, e, n = path_bands(PATHS['qHP', metal, 50]); d = np.r_[e[:, n - 1], e[:, n]]; r = lambda D: (lambda x: rms(x - x.mean()))(np.r_[(a + b) / 2 - up(a, b, D), (a + b) / 2 + up(a, b, D)] - d); D = minimize_scalar(r, bounds=(0, 1), method='bounded').x
        rows.append(dict(network='qHP', metal=metal, D_eV=D, rms_eV=r(D), rms_with_D_0_eV=r(0), gap_model_eV=gap(a, b, D), gap_DFT_PBE_eV=e[:, n].min() - e[:, n - 1].max()))
        rows.append(dict(network='qTP2', metal=metal, D_eV=D, rms_eV='', rms_with_D_0_eV='', gap_model_eV=gap(g, np.roll(g, (m[0] // 2, m[1] // 2), (0, 1)), D), gap_DFT_PBE_eV='pending'))
    return rows


def neutral(net, metal, outcar):
    """last eigenvalues in the OUTCAR of a relaxation"""
    t = gzip.open(f'{C}/{outcar}/OUTCAR.gz', 'rt', errors='replace').read(); n = int(float(re.findall(r'NELECT =\s*([\d.]+)', t)[-1])) // 2; E = [[float(l.split()[1]) for l in b.split('\n')[2:] if re.match(r'\s+\d+\s+-?\d+\.\d+\s+\d\.\d+', l)] for b in re.split(r'\n k-point\s+\d+ :', t[t.rfind('E-fermi'):])[1:]]
    e = np.array([x[:n + 3] for x in E]); up = CAGES[net]; k0, e0, n0 = path_bands(EMPTY[net]); w = lambda x: float(np.ptp(x)); return dict(network=net, metal=metal, highest_filled_bands=up, width_of_filled_eV=w(e[:, n - up:n]), width_of_first_empty_eV=w(e[:, n]), width_of_first_empty_in_empty_network_eV=w(e0[:, n0]), gap_between_them_eV=e[:, n].min() - e[:, n - 1].max())


def write(name, rows):
    f = lambda v: f'{v + 0.0:.4g}' if isinstance(v, (float, np.floating)) else v
    os.makedirs(OUT, exist_ok=True)
    with open(f'{OUT}/{name}.csv', 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]), lineterminator='\n'); w.writeheader(); w.writerows([{k: f(v) for k, v in r.items()} for r in rows])
    print(f'\n{name}'); print(*rows[0], sep=','); [print(*map(f, r.values()), sep=',') for r in rows]


if __name__ == '__main__':
    write('band_overlap', [overlap(*k) for k in PATHS])

    P = {s: {} for s in D.SERIES}
    for s, r in D.SERIES.items():
        for d in sorted(glob.glob(f'{C}/{r}/*/2_static')): _, t, v = D.strain_point((s, d)); P[s][t] = v
    rows = []
    for net, up in (('qHP', 2), ('qTP2', 1)):
        rows += edges(f'{net}_pristine', P[f'{net}_pristine'], 0) + edges(f'{net}_pristine', P[f'{net}_pristine'], up)
        for m in ('Ca', 'Sr', 'Ba'):
            if f'{m}_{net}' in P: rows += [r | {'electrons_per_cage': 2} for r in edges(f'{m}_{net}', P[f'{m}_{net}'], 0)]
    write('band_edges', rows)

    E = {}
    for net, cages in CAGES.items():
        d = f'{RB.T}/{net}_pristine'; vac = np.mean([float(x) for x in re.findall(r'vacuum level on the upper side and lower side of the slab\s+(\S+)\s+(\S+)', RB.rd(f'{d}/1_scf/OUTCAR.gz'))[-1]])
        nel, w, e = RB.bands(f'{d}/3_dense_dos_boltztrap'); E[net] = [0.] + [RB.band_energy(e[:, nel // 2:] - vac, w, q * cages) / cages for q in np.arange(1, 41) / 20]
    write('added_electrons', [dict(electrons_per_cage=i / 20, qHP_eV_per_cage=E['qHP'][i], qTP2_eV_per_cage=E['qTP2'][i], qHP_minus_qTP2_eV=E['qHP'][i] - E['qTP2'][i]) for i in range(41)])

    rows = []
    for net, up in (('qHP', 2), ('qTP2', 1)):
        n0, k0, e0 = RS.eigenval(RS.SYS[f'{net}_pristine'][1]); n0 //= 2
        for m in ('Ca', 'Sr', 'Ba'):
            n, k, e = RS.eigenval(RS.SYS[f'{m}_{net}'][1]); n //= 2; core = n - n0 - up; ix = [int(np.argmin([min(np.abs((q - s * p) - np.round(q - s * p)).max() for s in (1, -1)) for p in k])) for q in k0]
            a, b = e[ix][:, n0 + core:n0 + core + up], e0[:, n0:n0 + up]
            rows.append(dict(network=net, metal=m, k_points=len(k0), rms_taken_HSE_eV=rms(a - b - a.mean() + b.mean()), next_gap_of_empty_network_HSE_eV=e0[:, n0 + up].min() - e0[:, n0 + up - 1].max(), gap_calculated_HSE_eV=e[:, n].min() - e[:, n - 1].max()))
    write('hse_check', rows)
    F5 = 'round5_2026-12-18/calculations/filling_50pct'
    write('band_pairs', [pairs('none', 0, EMPTY['qHP'], f'{T1}/qHP_pristine/1_scf')] + [pairs(m, p, PATHS['qHP', m, p], f'{T1}/{m}_qHP/1_scf' if p == 100 else f'{F5}/{m}_qHP_50pct/2_scf') for m, p in (('Na', 100), ('Cs', 100), ('Ca', 100), ('Sr', 100), ('Ba', 100), ('Ca', 50), ('Ba', 50))])
    write('half_filling', half_filling())
    write('neutral_metals', [neutral('qHP', 'Be', 'round3a_2026-11-23/calculations/Be/2_qHP_Be_inside_cage'), neutral('qTP2', 'Be', 'round3a_2026-11-23/calculations/Be/2_qTP2_Be_inside_cage'),
                             neutral('qHP', 'Mg', 'round2_2026-11-19/calculations/13_qHP_network_Mg_inside_cage_restart_nonmagnetic'), neutral('qTP2', 'Mg', 'pilot_2026-11-18/calculations/07_qTP2_network_Mg_inside_cage')])
