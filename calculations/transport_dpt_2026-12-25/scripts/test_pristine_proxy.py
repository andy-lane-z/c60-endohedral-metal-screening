#!/usr/bin/env python3
"""Can the metal-free network's E1 stand in for the filled one?  Compares, in qHP, the pristine bands that the metal
electrons would fill (4 per cell) with the real band edges of Ca@qHP and Ba@qHP at the same k point.  Answer: no.
    python3 calculations/transport_dpt_2026-12-25/scripts/test_pristine_proxy.py
"""
import glob, os, sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import run_dpt as R


def e1(series, k0, band, direction):
    """E1 (eV, vacuum mean) and R2 of one band at the k point nearest to +-k0"""
    z = series['eps_0']; dist = []
    for k in z['k'][:, :2]:
        dist.append(min(np.abs(d - np.round(d)).max() for d in (k - np.array(k0), k + np.array(k0))))
    ik = int(np.argmin(dist)); assert dist[ik] < 1e-3, k0
    pts = sorted((v for t, v in series.items() if t == 'eps_0' or t.startswith(direction + '_')), key=lambda p: p['eps'])
    c, r2 = R.fit(np.array([p['eps'] for p in pts]), np.array([p['e'][ik, band] - R.REFS['vacmean'](p['ref']) for p in pts]), 1)
    return f'{c[0]:+.2f} (R2 {r2:.2f})'


if __name__ == '__main__':
    names = ('qHP_pristine', 'Ca_qHP', 'Ba_qHP'); P = {s: {} for s in names}
    jobs = [(s, d) for s in names for d in sorted(glob.glob(os.path.join(R.CALC, R.SERIES[s], '*/2_static')))]
    with ProcessPoolExecutor(4) as ex:
        for s, tag, v in ex.map(R.strain_point, jobs):
            P[s][tag] = v
    n = {s: P[s]['eps_0']['n'] for s in names}              # number of filled bands; the metals fill two more
    for edge, k0, metal in (('valence', (0, 0), 'Ca_qHP'), ('valence', (.125, 0), 'Ba_qHP'), ('conduction', (0, 0), 'Ca_qHP'), ('conduction', (0, 0), 'Ba_qHP')):
        up = edge == 'conduction'
        for a in 'xy':
            print(f'{metal} {a} {edge:10s} at {k0}: metal-free network {e1(P["qHP_pristine"], k0, n["qHP_pristine"] + 1 + up, a)}   real {e1(P[metal], k0, n[metal] - 1 + up, a)}')
