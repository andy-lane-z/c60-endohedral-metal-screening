#!/usr/bin/env python3
"""BoltzTraP2 transport (constant relaxation time) for the 2D C60 networks.

usage:
    python3 run_btp2.py <dir containing vasprun.xml> [--name qHP_pristine] [--out btp2_qHP_pristine.csv]

Run it on the `3_dense_dos_boltztrap` folder of each system (dense k mesh, ISYM = 0).
Outputs a CSV with, for every temperature and chemical potential:
  mu - E_F (eV), extra electrons per cell (+ = n type), sheet carrier density (cm^-2),
  Seebeck S_xx, S_yy (uV/K), sheet conductance / tau (S s^-1), sheet power factor / tau
  (W K^-2 s^-1), electronic sheet thermal conductance / tau (W K^-1 s^-1),
  and the same per volume using an effective thickness (default 7 A, about one C60 diameter).
and prints, for each temperature, the maximum n-type and p-type power factor.

2D units: BoltzTraP2 divides by the full cell volume, which includes the vacuum. Multiplying by
the cell length c turns this into sheet quantities, which do not depend on the vacuum. Dividing a
sheet quantity by t_eff gives a 3D-like value; state t_eff whenever you quote one.
All quantities are per relaxation time tau (constant-tau approximation). With tau = 1e-14 s,
multiply the "/tau" columns by 1e-14.
"""
import argparse
import csv

import numpy as np
from BoltzTraP2 import bandlib as BL
from BoltzTraP2 import dft, fite, sphere, units

ap = argparse.ArgumentParser()
ap.add_argument('directory')
ap.add_argument('--name', default=None)
ap.add_argument('--out', default=None)
ap.add_argument('--window', type=float, default=1.5, help='bands kept within E_F +- window (eV)')
ap.add_argument('--mult', type=int, default=5, help='interpolation k points / DFT k points')
ap.add_argument('--murange', type=float, default=0.6, help='mu scanned over E_F +- murange (eV)')
ap.add_argument('--nmu', type=int, default=241)
ap.add_argument('--npts', type=int, default=4000, help='energy bins for the transport DOS')
ap.add_argument('--temps', type=float, nargs='+', default=[300, 400, 500, 600, 700])
ap.add_argument('--teff', type=float, default=7.0, help='effective sheet thickness (A) for 3D-like values')
ap.add_argument('--nelect', type=float, default=None,
                help='number of valence electrons (needed for GENE-format input, which does not store it)')
ap.add_argument('--scissor', type=float, default=0.0,
                help='shift conduction bands up by this many eV (e.g. HSE gap - PBE gap); semiconductors only')
ap.add_argument('--nmax', type=float, default=1e14, help='summary only: largest |n2D| (cm^-2) considered')
a = ap.parse_args()
name = a.name or a.directory.rstrip('/').split('/')[-2 if a.directory.rstrip('/').endswith('boltztrap') else -1]
out = a.out or f'btp2_{name}.csv'

data = dft.DFTData(a.directory)
if a.nelect is not None:
    data.nelect = a.nelect
ef = data.fermi
data.bandana(emin=ef - a.window * units.eV, emax=ef + a.window * units.eV)
# The dense runs use ISYM = 0 (full k mesh, k and -k both present). The fit needs symmetry-
# irreducible k points, otherwise its equations are degenerate; keep one point per star.
nk_full = len(data.kpoints)
ik = sphere.calc_reciprocal_iksubset(data.atoms, data.magmom, data.kpoints)
data.kpoints = data.kpoints[ik]
data.ebands = data.ebands[:, ik]
if getattr(data, 'mommat', None) is not None:
    data.mommat = data.mommat[ik]
print(f'k points: {nk_full} in file, {len(ik)} irreducible')
# band edges of the (possibly doped) system: E_F from vasprun with ISMEAR = -5 sits at the VBM, so also
# report mu relative to the middle of the gap around E_F (if there is one)
nocc = int(round(data.nelect / data.dosweight))
if a.scissor:
    # bands are stored in energy order at every k point, so rows >= nocc are the conduction bands
    order = np.argsort(data.ebands, axis=0)
    eb_sorted = np.take_along_axis(data.ebands, order, axis=0)
    gap0 = (eb_sorted[nocc].min() - eb_sorted[nocc - 1].max()) / units.eV
    eb_sorted[nocc:] += a.scissor * units.eV
    data.ebands = eb_sorted
    print(f'scissor: conduction bands shifted by {a.scissor:+.4f} eV (gap {gap0:.4f} -> {gap0 + a.scissor:.4f} eV)')
eb = np.sort(data.ebands, axis=0)
vbm, cbm = eb[nocc - 1].max(), eb[nocc].min()
gap = (cbm - vbm) / units.eV
mid = 0.5 * (vbm + cbm) if gap > 0 else ef
print(f'band edges around E_F: gap = {gap:.4f} eV' + ('' if gap > 0 else ' (no gap: midgap column = E_F)'))
# In a 2D cell many star functions point along the vacuum axis, so the default multiplier can
# leave too few in-plane functions; increase it until the fit is well determined.
mult = a.mult
while True:
    equiv = sphere.get_equivalences(data.atoms, data.magmom, mult * len(data.kpoints))
    try:
        coeffs = fite.fitde3D(data, equiv)
        break
    except ValueError:
        if mult >= 80:
            raise
        mult *= 2
        print(f'fit underdetermined, retrying with mult = {mult}')
print(f'interpolation: mult = {mult}, {len(equiv)} star functions')
eband, vvband, cband = fite.getBTPbands(equiv, coeffs, data.get_lattvec())
epsilon, dos, vvdos, cdos = BL.BTPDOS(eband, vvband, npts=a.npts)

Tr = np.array(a.temps, dtype=float)
mur = ef + np.linspace(-a.murange, a.murange, a.nmu) * units.eV
N, L0, L1, L2, Lm11 = BL.fermiintegrals(epsilon, dos, vvdos, mur=mur, Tr=Tr, dosweight=data.dosweight)
sigma, seebeck, kappa, hall = BL.calc_Onsager_coefficients(L0, L1, L2, mur, Tr, data.get_volume())

cell = np.array(data.atoms.get_cell())                 # Angstrom
c_m = np.linalg.norm(cell[2]) * 1e-10                  # vacuum direction (third lattice vector)
area_cm2 = np.linalg.norm(np.cross(cell[0], cell[1])) * 1e-16
teff_m = a.teff * 1e-10

rows, best = [], []
for iT, T in enumerate(Tr):
    for imu, mu in enumerate(mur):
        dn = -(N[iT, imu] + data.nelect)              # extra electrons per cell (+ = n type)
        S = seebeck[iT, imu]                          # V/K, 3x3
        sig_sheet = sigma[iT, imu] * c_m              # S s^-1 (per tau)
        pf_sheet = np.array([S[i, i] ** 2 * sig_sheet[i, i] for i in range(2)])
        ke_sheet = kappa[iT, imu] * c_m
        rows.append(dict(T=T, mu_minus_EF_eV=(mu - ef) / units.eV, mu_minus_midgap_eV=(mu - mid) / units.eV, dn_e_per_cell=dn, n2D_cm2=dn / area_cm2,
                         S_xx_uVK=S[0, 0] * 1e6, S_yy_uVK=S[1, 1] * 1e6,
                         sigma_sheet_xx_per_tau=sig_sheet[0, 0], sigma_sheet_yy_per_tau=sig_sheet[1, 1],
                         PF_sheet_xx_per_tau=pf_sheet[0], PF_sheet_yy_per_tau=pf_sheet[1],
                         kappa_e_sheet_xx_per_tau=ke_sheet[0, 0], kappa_e_sheet_yy_per_tau=ke_sheet[1, 1],
                         sigma_teff_xx_per_tau=sig_sheet[0, 0] / teff_m, PF_teff_xx_per_tau=pf_sheet[0] / teff_m,
                         PF_teff_yy_per_tau=pf_sheet[1] / teff_m))
with open(out, 'w', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0]))
    w.writeheader(); w.writerows(rows)

print(f'{name}: E_F = {ef / units.eV:.4f} eV, bands kept = {len(data.ebands)}, cell c = {c_m * 1e10:.2f} A, '
      f'area = {area_cm2 * 1e16:.2f} A^2, t_eff = {a.teff} A')
print(f'best power factor with |n2D| <= {a.nmax:.0e} cm^-2 (full table in the CSV); mu measured from midgap')
print(f'{"T(K)":>5} {"type":>4} {"mu-mid(eV)":>10} {"n2D(cm-2)":>10} {"S_xx(uV/K)":>10} {"PF_xx/tau (W K-2 m-1 s-1, t_eff)":>32}')
for T in Tr:
    sub = [r for r in rows if r['T'] == T and abs(r['n2D_cm2']) <= a.nmax]
    for typ, sel in (('n', [r for r in sub if r['dn_e_per_cell'] > 0]), ('p', [r for r in sub if r['dn_e_per_cell'] < 0])):
        if sel:
            r = max(sel, key=lambda x: x['PF_teff_xx_per_tau'])
            print(f'{T:5.0f} {typ:>4} {r["mu_minus_midgap_eV"]:10.3f} {r["n2D_cm2"]:10.2e} {r["S_xx_uVK"]:10.1f} '
                  f'{r["PF_teff_xx_per_tau"]:32.3e}')
print('written', out)
