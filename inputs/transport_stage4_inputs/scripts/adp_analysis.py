#!/usr/bin/env python3
"""Acoustic deformation potential (ADP) mobility and relaxation time for a 2D sheet.

usage:
    python3 adp_analysis.py <adp_strain/<system>> <stage1 <system>/3_dense_dos_boltztrap>
                            [--T 300 400 500 600 700] [--ref core|vacmax|vacmean] [--masses ME_X ME_Y MH_X MH_Y]

Reads, from every strain folder (eps_0, x_*, y_*) of the first argument, `2_static/` OUTCAR
(energy, core potentials), EIGENVAL (band edges) and LOCPOT or LOCPOT_planar_average.csv (vacuum
level); `.gz` files are read directly. From the second argument it reads the dense-mesh EIGENVAL,
POSCAR and KPOINTS of the unstrained system (effective masses).

  C2D  = (1/S0) d2E/de2                        2D elastic constant (N/m), quadratic fit
  E1   = d(E_edge - E_ref)/de                  deformation potential (eV), linear fit
  m*   = hbar^2 / (d2E/dk2)                    finite differences on the dense mesh (override: --masses)
  mu   = e hbar^3 C2D / (kB T m* m_d E1^2)     Takagi / Bardeen-Shockley 2D formula, m_d = sqrt(mx my)
  tau  = mu m* / e

Band edges are taken by band index (band N/2 = top valence band, N/2 + 1 = bottom conduction band,
N = NELECT, ISPIN = 1), not by occupation: near-zero-gap systems have fractional occupations.

Energy reference E_ref (--ref):
  core    (default) mean electrostatic potential at the C cores ("average (electrostatic) potential
          at core" in OUTCAR). Use this for sheets with an out-of-plane dipole, e.g. metal-filled
          networks with off-centre metals: there the two vacuum levels differ and their difference
          changes with strain, which makes a vacuum-referenced E1 depend on the side chosen.
  vacmax  maximum of the planar-averaged potential (non-polar sheets only)
  vacmean mean of the two vacuum plateaus

Writes adp_<system>.json (read by combine_btp2_adp.py) with R^2 of every fit and warnings.
Assumes rectangular cells: a along x, b along y, vacuum along z.
"""
import argparse, glob, gzip, json, os, re
import numpy as np

E, HBAR, KB, ME = 1.602176634e-19, 1.054571817e-34, 1.380649e-23, 9.1093837015e-31
HB2_ME = 7.619964   # hbar^2 / m_e in eV A^2


def find(d, name):
    for p in (os.path.join(d, name), os.path.join(d, name + '.gz')):
        if os.path.exists(p):
            return p
    return None


def text(path):
    return (gzip.open(path, 'rt', errors='replace') if path.endswith('.gz') else open(path)).read()


def read_poscar(path):
    L = text(path).split('\n')
    lat = np.array([[float(x) for x in L[i].split()[:3]] for i in (2, 3, 4)]) * float(L[1])
    n = [int(x) for x in L[6].split()]
    i = 7 + (L[7].strip()[0] in 'sS')
    F = np.array([[float(x) for x in L[i + 1 + j].split()[:3]] for j in range(sum(n))])
    return lat, L[5].split(), n, F


def read_eigenval(path):
    L = text(path).split('\n')
    nel, nk, nb = (int(float(x)) for x in L[5].split()[:3])
    assert int(L[0].split()[3]) == 1, 'ISPIN = 1 expected'
    k, e, i = [], [], 6
    for _ in range(nk):
        while not L[i].strip():
            i += 1
        k.append([float(x) for x in L[i].split()[:3]]); i += 1
        e.append([float(L[i + j].split()[1]) for j in range(nb)]); i += nb
    return nel, np.array(k), np.array(e)


def band_edges(path):
    nel, k, e = read_eigenval(path)
    nocc = int(round(nel / 2))
    return e[:, nocc - 1].max(), e[:, nocc].min()


def planar_average(d):
    csvp = find(d, 'LOCPOT_planar_average.csv')
    if csvp:
        P = np.loadtxt(csvp, delimiter=',', skiprows=1)
        return P[:, 1], P[:, 2]
    p = find(d, 'LOCPOT')
    if p is None:
        raise SystemExit(f'{d}: neither LOCPOT nor LOCPOT_planar_average.csv found')
    txt = text(p).split('\n')
    lat = np.array([[float(x) for x in txt[i].split()[:3]] for i in (2, 3, 4)]) * float(txt[1])
    n = [int(x) for x in txt[6].split()]
    i = 8 + sum(n) + 1
    while not txt[i].strip():
        i += 1
    ng = [int(x) for x in txt[i].split()]
    vals, i = [], i + 1
    need = ng[0] * ng[1] * ng[2]
    while len(vals) < need:
        vals += [float(x) for x in txt[i].split()]; i += 1
    v = np.array(vals[:need]).reshape(ng[2], ng[1], ng[0]).mean(axis=(1, 2))
    return np.arange(ng[2]) / ng[2] * lat[2, 2], v


def reference(d, mode):
    if mode == 'core':
        t = text(find(d, 'OUTCAR'))
        blk = t[t.rfind('average (electrostatic) potential at core'):][:40000]
        blk = blk.split('\n \n')[0]
        v = [float(x) for _, x in re.findall(r'\s+(\d+)\s+(-?\d+\.\d+)', blk)]
        lat, el, n, F = read_poscar(find(d, 'POSCAR'))
        assert el[0] == 'C' and len(v) >= n[0], 'core potentials not found in OUTCAR'
        return float(np.mean(v[:n[0]]))
    z, v = planar_average(d)
    if mode == 'vacmax':
        return float(v.max())
    lat, el, n, F = read_poscar(find(d, 'POSCAR'))
    zs = F[:, 2] * lat[2, 2]
    above, below = (z > zs.max() + 4), (z < zs.min() - 4)
    return float(0.5 * (v[above].mean() + v[below].mean()))


def energy(d):
    return float(re.findall(r'energy\(sigma->0\) =\s*(-?\d+\.\d+)', text(find(d, 'OUTCAR')))[-1])


def masses(dense_dir):
    lat, *_ = read_poscar(find(dense_dir, 'POSCAR'))
    rec = 2 * np.pi * np.linalg.inv(lat).T
    nel, k, e = read_eigenval(find(dense_dir, 'EIGENVAL'))
    nocc = int(round(nel / 2))
    # VASP reduces the mesh by time reversal even with ISYM = 0, so map k and -k to each stored point.
    # No other symmetry is assumed: the structures are P1.
    kfile = find(dense_dir, 'KPOINTS')
    kl = [l.split() for l in text(kfile).split('\n') if l.strip()]
    n1, n2 = int(kl[3][0]), int(kl[3][1])
    f2 = lambda v: tuple(np.round(np.round(np.asarray(v, float), 5) % 1.0, 5) % 1.0)
    key = {}
    for i, kk in enumerate(k):
        key.setdefault(f2(kk[:2]), i); key.setdefault(f2(-kk[:2]), i)
    out = {}
    for carrier, ib in (('hole', nocc - 1), ('electron', nocc)):
        ik = int(np.argmax(e[:, ib]) if carrier == 'hole' else np.argmin(e[:, ib]))
        res = {}
        for d, step, nn in (('x', np.array([1.0 / n1, 0]), n1), ('y', np.array([0, 1.0 / n2]), n2)):
            kp, km = key[f2(k[ik, :2] + step)], key[f2(k[ik, :2] - step)]
            dk = np.linalg.norm(rec[0 if d == 'x' else 1]) / nn
            curv = (e[kp, ib] + e[km, ib] - 2 * e[ik, ib]) / dk ** 2
            res[d] = abs(HB2_ME / curv) if curv != 0 else float('inf')
        res['k_edge'] = k[ik].tolist(); res['band'] = ib + 1
        out[carrier] = res
    return out


def linfit(x, y, deg):
    p = np.polyfit(x, y, deg); r = np.asarray(y) - np.polyval(p, x)
    ss = ((np.asarray(y) - np.mean(y)) ** 2).sum()
    return p, (1 - (r ** 2).sum() / ss) if ss > 0 else 1.0


ap = argparse.ArgumentParser()
ap.add_argument('adp_dir'); ap.add_argument('dense_dir')
ap.add_argument('--T', type=float, nargs='+', default=[300, 400, 500, 600, 700])
ap.add_argument('--ref', choices=['core', 'vacmax', 'vacmean'], default='core')
ap.add_argument('--masses', type=float, nargs=4, metavar=('ME_X', 'ME_Y', 'MH_X', 'MH_Y'))
a = ap.parse_args()
name = os.path.basename(os.path.normpath(a.adp_dir))

data, skipped = {}, []
for d in sorted(glob.glob(os.path.join(a.adp_dir, '*', '2_static'))):
    tag = os.path.basename(os.path.dirname(d))
    if not (find(d, 'OUTCAR') and find(d, 'EIGENVAL')):
        skipped.append(tag); continue
    eps = 0.0 if tag == 'eps_0' else float(tag[2:].replace('pct', '').replace('p', '+').replace('m', '-')) / 100
    vbm, cbm = band_edges(find(d, 'EIGENVAL')); ref = reference(d, a.ref)
    lat, *_ = read_poscar(find(d, 'POSCAR'))
    data[tag] = dict(eps=eps, E=energy(d), vbm=vbm - ref, cbm=cbm - ref, gap=cbm - vbm, lat=lat.tolist())
assert 'eps_0' in data, 'unstrained folder eps_0 missing'
lat0 = np.array(data['eps_0']['lat']); S0 = np.linalg.norm(np.cross(lat0[0], lat0[1]))
m = masses(a.dense_dir)
if a.masses:
    m['electron'].update(x=a.masses[0], y=a.masses[1]); m['hole'].update(x=a.masses[2], y=a.masses[3])
res = dict(system=name, reference=a.ref, S0_A2=S0, masses=m, skipped_points=skipped, directions={}, warnings=[])
for d in ('x', 'y'):
    pts = sorted([v for t, v in data.items() if t == 'eps_0' or t.startswith(d + '_')], key=lambda p: p['eps'])
    if len(pts) < 3:
        res['warnings'].append(f'{d}: only {len(pts)} strain points, no fit'); continue
    eps = np.array([p['eps'] for p in pts])
    pE, R2E = linfit(eps, [p['E'] for p in pts], 2)
    C2D = 2 * pE[0] / S0 * 16.0217663
    rd = dict(C2D_N_per_m=C2D, C2D_R2=R2E, strains=eps.tolist(), E1_eV={}, E1_R2={}, mobility_cm2_Vs={}, tau_s={})
    for c, key_ in (('electron', 'cbm'), ('hole', 'vbm')):
        p1, R2 = linfit(eps, [p[key_] for p in pts], 1)
        rd['E1_eV'][c], rd['E1_R2'][c] = p1[0], R2
        mx, my = m[c]['x'], m[c]['y']; mstar = m[c][d]; md = np.sqrt(mx * my)
        mu = [E * HBAR ** 3 * C2D / (KB * T * mstar * ME * md * ME * (p1[0] * E) ** 2) for T in a.T]
        rd['mobility_cm2_Vs'][c] = {str(int(T)): u * 1e4 for T, u in zip(a.T, mu)}
        rd['tau_s'][c] = {str(int(T)): u * mstar * ME / E for T, u in zip(a.T, mu)}
        if R2 < 0.9:
            res['warnings'].append(f'{d} {c}: E1 fit R2 = {R2:.2f} < 0.9, do not use this mobility')
        if abs(p1[0]) < 0.5:
            res['warnings'].append(f'{d} {c}: |E1| = {abs(p1[0]):.2f} eV is small; acoustic scattering is weak and '
                                   f'the ADP mobility is an upper bound (other scattering will dominate)')
        if m[c][d] > 20 or m[c]['x' if d == 'y' else 'y'] > 20:
            res['warnings'].append(f'{d} {c}: flat band (m* > 20 m_e); the 2D formula is not valid')
    if len(pts) < 5:
        res['warnings'].append(f'{d}: {len(pts)} of 5 strain points')
    res['directions'][d] = rd

out = f'adp_{name}.json'
json.dump(res, open(out, 'w'), indent=1)
print(f'{name}: S0 = {S0:.2f} A^2, reference = {a.ref}, gap at eps_0 = {data["eps_0"]["gap"]:.4f} eV'
      + (f', missing strain points: {skipped}' if skipped else ''))
for c in ('electron', 'hole'):
    print(f'  {c:8s} m*_x = {m[c]["x"]:.3f}, m*_y = {m[c]["y"]:.3f} m_e (band {m[c]["band"]}, edge at k = {np.round(m[c]["k_edge"], 3).tolist()})')
T0 = str(int(a.T[0]))
for d, rd in res['directions'].items():
    print(f'  {d} ({len(rd["strains"])} pts): C2D = {rd["C2D_N_per_m"]:.1f} N/m (R2 {rd["C2D_R2"]:.3f})')
    for c in ('electron', 'hole'):
        print(f'     {c:8s} E1 = {rd["E1_eV"][c]:+.2f} eV (R2 {rd["E1_R2"][c]:.3f})  mu({T0} K) = '
              f'{rd["mobility_cm2_Vs"][c][T0]:.3g} cm2/Vs  tau = {rd["tau_s"][c][T0]:.3g} s')
for w in res['warnings']:
    print('  WARNING:', w)
print('written', out)
