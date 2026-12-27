#!/usr/bin/env python3
"""Level-1 transport of the networks without a gap (alkali metals), at the electron count they have as filled.

usage (repository root, needs BoltzTraP2, about 1 min):
    python3 calculations/transport_screening_2026-12-25/scripts/run_metals.py [--work DIR]
PBE bands of the dense mesh without spin polarisation, relaxation time 1e-14 s, thickness 7 A.  A metal has no band edges,
so there is neither an HSE06 correction nor a deformation potential.  Besides the values as filled, the best power factor is
given for a carrier density changed by at most 1e14 cm^-2, the window used for the semiconductors.
Writes data/metals_as_filled.csv and btp2/btp2_<system>_metal.csv.gz.  Add new networks (Li, K, Rb@qHP; Na, K, Rb, Cs@qTP2)
to SYS when their dense meshes are in the repository; a network with a magnetic moment needs one run per spin.
"""
import argparse, csv, gzip, os, shutil, subprocess, sys
import numpy as np
import run_screening as RS

SYS = {m + '_qHP': RS.R4 + m + '_qHP' + RS.DD for m in ('Na', 'Cs')}


def transport(name, work):
    nel, k, e = RS.eigenval(SYS[name]); assert RS.gap(nel // 2, k, e)[0] < 0, name
    g, out = f'{work}/metal_{name}', f'{work}/btp2_{name}_metal.csv'
    subprocess.run([sys.executable, f'{RS.TOOLS}/eigenval_to_gene.py', f'{RS.CALC}/{SYS[name]}', g, '--name', name], check=True, stdout=subprocess.DEVNULL)
    r = subprocess.run([sys.executable, f'{RS.TOOLS}/run_btp2.py', g, '--name', name, '--nelect', str(nel), '--mult', '20', '--murange', '1.5', '--nmu', '1201', '--window', '2.0', '--npts', '8000', '--out', out],
                       capture_output=True, text=True, env=dict(os.environ, OMP_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1'))
    if r.returncode: raise RuntimeError(f'{name}: {r.stderr[-800:]}')
    rows = list(csv.DictReader(open(out))); return {c: np.array([float(x[c]) for x in rows]) for c in rows[0]}


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--work', default='tmp/metals'); a = ap.parse_args(); os.makedirs(a.work, exist_ok=True); out = []
    for s in SYS:
        d = transport(s, a.work)
        for T in (300., 500., 700.):
            i = d['T'] == T; v = {k: x[i] for k, x in d.items()}; o = np.argsort(v['dn_e_per_cell']); at = lambda key: float(np.interp(0, v['dn_e_per_cell'][o], v[key][o])); ok = np.abs(v['n2D_cm2']) <= RS.NMAX
            for c in ('xx', 'yy'):
                P = f'PF_teff_{c}_per_tau'; j = np.where(ok)[0][v[P][ok].argmax()]
                out.append(dict(system=s, T_K=T, direction=c, S_uVK=at(f'S_{c}_uVK'), PF_uW_cmK2=at(P) * RS.TAU * 1e4, kappa_e_W_mK=at(f'kappa_e_sheet_{c}_per_tau') / RS.TEFF * RS.TAU,
                                best_PF_uW_cmK2=v[P][j] * RS.TAU * 1e4, best_S_uVK=v[f'S_{c}_uVK'][j], best_change_n2D_cm2=v['n2D_cm2'][j], best_change_e_per_cage=v['dn_e_per_cell'][j] / (2 if 'qHP' in s else 1)))
        with open(f'{a.work}/btp2_{s}_metal.csv', 'rb') as fi, gzip.GzipFile(f'{RS.OUT}/btp2/btp2_{s}_metal.csv.gz', 'wb', mtime=0) as fo: shutil.copyfileobj(fi, fo)
    RS.write(f'{RS.OUT}/data/metals_as_filled.csv', out); print('done:', len(out), 'rows')
