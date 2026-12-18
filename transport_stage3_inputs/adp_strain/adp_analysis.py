#!/usr/bin/env python3
"""Acoustic deformation potential (ADP) mobility and relaxation time for a 2D sheet.

usage:
    python3 adp_analysis.py <adp_strain/<system>> <stage1 <system>/3_dense_dos_boltztrap> [--T 300 400 500 600 700]

Reads, from every strain folder (eps_0, x_*, y_*) of the first argument, `2_static/OUTCAR`
(energy), `2_static/EIGENVAL` (band edges) and `2_static/LOCPOT` (vacuum level), and from the
second argument the dense-mesh `EIGENVAL` and `POSCAR` of the unstrained system (effective masses).

  C2D  = (1/S0) d2E/de2                        2D elastic constant (N/m), from a quadratic fit
  E1   = d(E_edge - E_vac)/de                  deformation potential (eV), linear fit
  m*   = hbar^2 / (d2E/dk2)                    finite differences on the dense k mesh (a few % low
                                               curvature on coarse meshes; override with --masses)
  mu   = e hbar^3 C2D / (kB T m* m_d E1^2)     Takagi/Bardeen-Shockley 2D formula, m_d = sqrt(mx my)
  tau  = mu m* / e

Writes adp_<system>.json (used by combine_btp2_adp.py) and prints a table.
Assumes the rectangular cells used here (a along x, b along y, vacuum along z).
"""
import argparse, glob, json, os, re
import numpy as np

E, HBAR, KB, ME = 1.602176634e-19, 1.054571817e-34, 1.380649e-23, 9.1093837015e-31
HB2_ME = 7.619964   # hbar^2 / m_e in eV A^2


def read_lattice(path):
    L = open(path).read().split('\n')
    return np.array([[float(x) for x in L[i].split()[:3]] for i in (2, 3, 4)]) * float(L[1])


def read_eigenval(path):
    L = open(path).read().split('\n')
    nel, nk, nb = (int(float(x)) for x in L[5].split()[:3])
    ispin = int(L[0].split()[3])
    assert ispin == 1, 'ISPIN = 1 expected'
    k, e, o, i = [], [], [], 6
    for _ in range(nk):
        while not L[i].strip():
            i += 1
        k.append([float(x) for x in L[i].split()[:3]]); i += 1
        rows = [L[i + j].split() for j in range(nb)]; i += nb
        e.append([float(r[1]) for r in rows]); o.append([float(r[2]) for r in rows])
    return np.array(k), np.array(e), np.array(o)


def band_edges(path):
    k, e, o = read_eigenval(path)
    occ = o > 0.5
    return e[occ].max(), e[~occ].min()


def vacuum_level(path):
    txt = open(path).read().split('\n')
    n = [int(x) for x in txt[6].split()]
    i = 8 + sum(n) + 1                       # 'Direct' line, positions, blank line
    while not txt[i].strip():
        i += 1
    ng = [int(x) for x in txt[i].split()]
    vals, i = [], i + 1
    need = ng[0] * ng[1] * ng[2]
    while len(vals) < need:
        vals += [float(x) for x in txt[i].split()]; i += 1
    v = np.array(vals[:need]).reshape(ng[2], ng[1], ng[0]).mean(axis=(1, 2))
    return v.max()                            # vacuum plateau of the planar average (non-polar sheet)


def energy(path):
    return float(re.findall(r'energy\(sigma->0\) =\s*(-?\d+\.\d+)', open(path).read())[-1])


def masses(dense_dir):
    lat = read_lattice(os.path.join(dense_dir, 'POSCAR'))
    rec = 2 * np.pi * np.linalg.inv(lat).T
    k, e, o = read_eigenval(os.path.join(dense_dir, 'EIGENVAL'))
    # VASP reduces the mesh by time reversal even with ISYM = 0 (k and -k are equivalent), so map
    # both k and -k to each stored point. No other symmetry is assumed: the structures are P1.
    kfile = os.path.join(dense_dir, 'KPOINTS')
    if os.path.exists(kfile):
        kl = [l.split() for l in open(kfile).read().split('\n') if l.strip()]
        n1, n2 = int(kl[3][0]), int(kl[3][1])
    else:
        n1 = len(np.unique(np.round(np.abs(k[:, 0]) % 1, 6))) * 2; n2 = len(np.unique(np.round(np.abs(k[:, 1]) % 1, 6))) * 2
    f2 = lambda v: tuple(np.round(np.round(np.asarray(v, float), 5) % 1.0, 5) % 1.0)
    key = {}
    for i, kk in enumerate(k):
        key.setdefault(f2(kk[:2]), i); key.setdefault(f2(-kk[:2]), i)
    occ = o > 0.5
    out = {}
    for carrier in ('electron', 'hole'):
        if carrier == 'hole':
            ik, ib = np.unravel_index(np.where(occ, e, -np.inf).argmax(), e.shape)
        else:
            ik, ib = np.unravel_index(np.where(~occ, e, np.inf).argmin(), e.shape)
        res = {}
        for d, (step, nn) in {'x': (np.array([1.0 / n1, 0]), n1), 'y': (np.array([0, 1.0 / n2]), n2)}.items():
            kp = key[f2(k[ik, :2] + step)]; km = key[f2(k[ik, :2] - step)]
            dk = np.linalg.norm(rec[0 if d == 'x' else 1]) / nn                     # 1/A
            curv = (e[kp, ib] + e[km, ib] - 2 * e[ik, ib]) / dk ** 2               # eV A^2
            res[d] = abs(HB2_ME / curv) if curv != 0 else float('inf')
        res['k_edge'] = k[ik].tolist(); res['band'] = int(ib) + 1
        out[carrier] = res
    return out


ap = argparse.ArgumentParser()
ap.add_argument('adp_dir'); ap.add_argument('dense_dir')
ap.add_argument('--T', type=float, nargs='+', default=[300, 400, 500, 600, 700])
ap.add_argument('--masses', type=float, nargs=4, metavar=('ME_X', 'ME_Y', 'MH_X', 'MH_Y'),
                help='override effective masses (m_e), e.g. from a band-structure fit')
a = ap.parse_args()
name = os.path.basename(os.path.normpath(a.adp_dir))

data = {}
for d in sorted(glob.glob(os.path.join(a.adp_dir, '*', '2_static'))):
    tag = os.path.basename(os.path.dirname(d))
    eps = 0.0 if tag == 'eps_0' else float(tag[2:].replace('pct', '').replace('p', '+').replace('m', '-')) / 100
    vbm, cbm = band_edges(os.path.join(d, 'EIGENVAL'))
    vac = vacuum_level(os.path.join(d, 'LOCPOT'))
    data[tag] = dict(eps=eps, E=energy(os.path.join(d, 'OUTCAR')), vbm=vbm - vac, cbm=cbm - vac,
                     lat=read_lattice(os.path.join(d, 'POSCAR')).tolist())
assert 'eps_0' in data, 'unstrained folder eps_0 missing'
lat0 = np.array(data['eps_0']['lat']); S0 = np.linalg.norm(np.cross(lat0[0], lat0[1]))   # A^2
m = masses(a.dense_dir)
if a.masses:
    m['electron'].update(x=a.masses[0], y=a.masses[1]); m['hole'].update(x=a.masses[2], y=a.masses[3])
res = dict(system=name, S0_A2=S0, masses=m, directions={})
for d in ('x', 'y'):
    pts = [v for t, v in data.items() if t == 'eps_0' or t.startswith(d + '_')]
    eps = np.array([p['eps'] for p in pts])
    if len(pts) < 3:
        continue
    a2 = np.polyfit(eps, [p['E'] for p in pts], 2)[0]
    C2D = 2 * a2 / S0 * 16.0217663                              # eV/A^2 -> N/m
    E1 = {'electron': np.polyfit(eps, [p['cbm'] for p in pts], 1)[0],
          'hole': np.polyfit(eps, [p['vbm'] for p in pts], 1)[0]}
    rd = dict(C2D_N_per_m=C2D, strains=sorted(eps.tolist()), E1_eV=E1, mobility_cm2_Vs={}, tau_s={})
    for c in ('electron', 'hole'):
        mx, my = m[c]['x'], m[c]['y']; mstar = m[c][d]; md = np.sqrt(mx * my)
        mu = [E * HBAR ** 3 * C2D / (KB * T * mstar * ME * md * ME * (E1[c] * E) ** 2) for T in a.T]   # m^2/Vs
        rd['mobility_cm2_Vs'][c] = {str(int(T)): u * 1e4 for T, u in zip(a.T, mu)}
        rd['tau_s'][c] = {str(int(T)): u * mstar * ME / E for T, u in zip(a.T, mu)}
    res['directions'][d] = rd

out = f'adp_{name}.json'
json.dump(res, open(out, 'w'), indent=1)
print(f'{name}: S0 = {S0:.2f} A^2')
for c in ('electron', 'hole'):
    print(f'  {c:8s} m*_x = {m[c]["x"]:.3f}, m*_y = {m[c]["y"]:.3f} m_e (edge at k = {np.round(m[c]["k_edge"], 3).tolist()}, band {m[c]["band"]})')
for d, rd in res['directions'].items():
    print(f'  {d}: C2D = {rd["C2D_N_per_m"]:.1f} N/m, E1(e) = {rd["E1_eV"]["electron"]:.2f} eV, E1(h) = {rd["E1_eV"]["hole"]:.2f} eV')
    T0 = str(int(a.T[0]))
    for c in ('electron', 'hole'):
        print(f'     {c:8s} mu({T0} K) = {rd["mobility_cm2_Vs"][c][T0]:.3g} cm2/Vs, tau = {rd["tau_s"][c][T0]:.3g} s')
for c in ('electron', 'hole'):
    for d in ('x', 'y'):
        if m[c][d] > 20:
            print(f'  WARNING: {c} m*_{d} = {m[c][d]:.0f} m_e: the band is nearly flat along {d}. The 2D ADP formula')
            print(f'           assumes two parabolic directions and is not valid here; treat this carrier as quasi-1D')
            print(f'           (transport along the other direction only) or use AMSET.')
print('written', out)
