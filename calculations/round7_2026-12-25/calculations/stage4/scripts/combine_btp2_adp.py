#!/usr/bin/env python3
"""Combine BoltzTraP2 (per tau) with ADP relaxation times into absolute transport.

usage:
    python3 combine_btp2_adp.py <btp2_<system>.csv> <adp_<host>.json> [--out abs_<system>.csv] [--teff 7.0]

For every row of the BoltzTraP2 table, tau is taken from the ADP result at the same temperature,
for electrons when the row is n type (extra electrons > 0) and for holes otherwise, separately for
x and y. For a metal-filled network, pass the ADP file of its pristine host: this is the rigid-band
approximation (same bands and scattering as the host, only the Fermi level moves).

Output columns: sheet conductance (S), sheet power factor (W K^-2), electronic sheet thermal
conductance (W K^-1), and per-volume values with thickness t_eff (S/m, uW cm^-1 K^-2, W m^-1 K^-1).
"""
import argparse, csv, json, os

ap = argparse.ArgumentParser()
ap.add_argument('btp2_csv'); ap.add_argument('adp_json', nargs='?', default=None)
ap.add_argument('--tau', type=float, default=None,
                help='constant relaxation time (s) for all carriers and directions, instead of the ADP file')
ap.add_argument('--out', default=None); ap.add_argument('--teff', type=float, default=7.0)
ap.add_argument('--nmax', type=float, default=1e14, help='summary only: largest |n2D| (cm^-2) considered')
a = ap.parse_args()
if (a.adp_json is None) == (a.tau is None):
    raise SystemExit('give either an ADP json file or --tau')
adp = json.load(open(a.adp_json)) if a.adp_json else None
rows = list(csv.DictReader(open(a.btp2_csv)))
teff = a.teff * 1e-10
base = os.path.basename(a.btp2_csv)
stem = base[5:] if base.startswith('btp2_') else base
if a.tau:
    stem = stem.replace('.csv', f'_tau{a.tau:.0e}.csv')
out = a.out or os.path.join(os.path.dirname(a.btp2_csv), 'abs_' + stem)
assert os.path.abspath(out) != os.path.abspath(a.btp2_csv), 'output would overwrite the input'


def tau(direction, carrier, T):
    if a.tau:
        return a.tau
    t = adp['directions'][direction]['tau_s'][carrier]
    key = str(int(round(T)))
    if key not in t:
        raise SystemExit(f'temperature {key} K not in {a.adp_json}; rerun adp_analysis.py with --T {key}')
    return t[key]


res = []
for r in rows:
    T = float(r['T']); carrier = 'electron' if float(r['dn_e_per_cell']) > 0 else 'hole'
    o = dict(T=T, mu_minus_EF_eV=float(r['mu_minus_EF_eV']), mu_minus_midgap_eV=float(r.get('mu_minus_midgap_eV', 'nan')), n2D_cm2=float(r['n2D_cm2']), carrier=carrier,
             S_xx_uVK=float(r['S_xx_uVK']), S_yy_uVK=float(r['S_yy_uVK']))
    for d in ('xx', 'yy'):
        tt = tau(d[0], carrier, T)
        sig = float(r[f'sigma_sheet_{d}_per_tau']) * tt
        pf = float(r[f'PF_sheet_{d}_per_tau']) * tt
        ke = float(r[f'kappa_e_sheet_{d}_per_tau']) * tt
        o.update({f'tau_{d}_s': tt, f'sigma_sheet_{d}_S': sig, f'PF_sheet_{d}_W_K2': pf, f'kappa_e_sheet_{d}_W_K': ke,
                  f'sigma_{d}_S_per_m': sig / teff, f'PF_{d}_uW_cm_K2': pf / teff * 1e4,
                  f'kappa_e_{d}_W_mK': ke / teff})
    res.append(o)
with open(out, 'w', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=list(res[0])); w.writeheader(); w.writerows(res)
print(f'{a.btp2_csv} + ' + (f'constant tau = {a.tau:.1e} s' if a.tau else a.adp_json) + f' (t_eff = {a.teff} A)')
print(f'best PF with |n2D| <= {a.nmax:.0e} cm^-2; mu measured from midgap')
print(f'{"T":>5} {"type":>4} {"dir":>3} {"mu-mid":>7} {"n2D(cm-2)":>10} {"S(uV/K)":>8} {"sigma(S/m)":>10} {"PF(uW/cmK2)":>11}')
for T in sorted({o['T'] for o in res}):
    for typ in ('electron', 'hole'):
        for d in ('xx', 'yy'):
            sel = [o for o in res if o['T'] == T and o['carrier'] == typ and abs(o['n2D_cm2']) <= a.nmax]
            if not sel:
                continue
            b = max(sel, key=lambda o: o[f'PF_{d}_uW_cm_K2'])
            print(f'{T:5.0f} {typ[0]:>4} {d:>3} {b["mu_minus_midgap_eV"]:7.3f} {b["n2D_cm2"]:10.2e} '
                  f'{b["S_" + d + "_uVK"]:8.1f} {b["sigma_" + d + "_S_per_m"]:10.3g} {b["PF_" + d + "_uW_cm_K2"]:11.3g}')
print('written', out)
