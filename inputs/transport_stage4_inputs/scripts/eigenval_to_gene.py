#!/usr/bin/env python3
"""Convert a VASP dense-mesh EIGENVAL (+ POSCAR) into BoltzTraP2's GENE format, for when vasprun.xml
is not available.

usage: python3 eigenval_to_gene.py <dir with EIGENVAL(.gz) and POSCAR> <output dir> [--name sys]
Writes <name>.structure (bohr) and <name>.energy (Ry), and prints NELECT for run_btp2.py --nelect.
E_F written to the file: middle of the gap if there is one, otherwise the level that holds NELECT
electrons with the EIGENVAL k-point weights. ISPIN = 1 only.
"""
import argparse, gzip, os
import numpy as np

BOHR, RY = 0.529177210903, 13.605693122994
ap = argparse.ArgumentParser(); ap.add_argument('src'); ap.add_argument('out'); ap.add_argument('--name', default='sys')
a = ap.parse_args()
p = os.path.join(a.src, 'EIGENVAL'); p = p if os.path.exists(p) else p + '.gz'
L = (gzip.open(p, 'rt') if p.endswith('.gz') else open(p)).read().split('\n')
nel, nk, nb = (int(float(x)) for x in L[5].split()[:3])
assert int(L[0].split()[3]) == 1, 'ISPIN = 1 only'
k, w, e, i = [], [], [], 6
for _ in range(nk):
    while not L[i].strip():
        i += 1
    f = L[i].split(); k.append([float(x) for x in f[:3]]); w.append(float(f[3])); i += 1
    e.append([float(L[i + j].split()[1]) for j in range(nb)]); i += nb
k, w, e = np.array(k), np.array(w) / np.sum(w), np.array(e)
nocc = int(round(nel / 2))
vbm, cbm = e[:, nocc - 1].max(), e[:, nocc].min()
if cbm > vbm:
    ef = 0.5 * (vbm + cbm)
else:                                   # metal: bisection on 2 * sum_k w_k * n(E < E_F) = NELECT
    lo, hi = e.min(), e.max()
    for _ in range(80):
        mid = 0.5 * (lo + hi)
        n = 2 * np.sum(w[:, None] * (e < mid))
        lo, hi = (mid, hi) if n < nel else (lo, mid)
    ef = 0.5 * (lo + hi)
P = open(os.path.join(a.src, 'POSCAR')).read().split('\n')
lat = np.array([[float(x) for x in P[j].split()[:3]] for j in (2, 3, 4)]) * float(P[1])
el, cnt = P[5].split(), [int(x) for x in P[6].split()]
j0 = 7 + (P[7].strip()[0] in 'sS')
F = np.array([[float(x) for x in P[j0 + 1 + j].split()[:3]] for j in range(sum(cnt))])
X = F @ lat
os.makedirs(a.out, exist_ok=True)
with open(os.path.join(a.out, f'{a.name}.structure'), 'w') as fh:
    fh.write(f'{a.name}\n' + ''.join(' '.join(f'{v / BOHR:.10f}' for v in row) + '\n' for row in lat))
    fh.write(f'{len(X)}\n')
    for s, x in zip([s for s, c in zip(el, cnt) for _ in range(c)], X):
        fh.write(f'{s} ' + ' '.join(f'{v / BOHR:.10f}' for v in x) + '\n')
with open(os.path.join(a.out, f'{a.name}.energy'), 'w') as fh:
    fh.write(f'{a.name}\n{nk} 1 {ef / RY:.10f}\n')
    for kk, ee in zip(k, e):
        fh.write(f'{kk[0]:.10f} {kk[1]:.10f} {kk[2]:.10f} {nb}\n' + ''.join(f'{x / RY:.10f}\n' for x in ee))
print(f'{a.name}: NELECT {nel}, {nk} k points, {nb} bands, PBE gap {cbm - vbm:.4f} eV, E_F written {ef:.4f} eV')
