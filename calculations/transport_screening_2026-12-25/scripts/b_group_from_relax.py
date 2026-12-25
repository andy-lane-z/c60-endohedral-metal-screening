#!/usr/bin/env python3
"""Gap and ordering energy of the three Ba 50 % arrangements from the ionic steps already in the OUTCARs.

All three relaxations use the same settings (ISMEAR = 0, SIGMA = 0.05). The 2x1 mesh (2x3x1) is exactly the
folded 4x3x1 mesh of the ordered cell, so zigzag - ordered compares directly; 1x2 (4x2x1) is not equivalent.
usage: python3 calculations/transport_screening_2026-12-25/scripts/b_group_from_relax.py
"""
import csv, gzip, os
import numpy as np
OUT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); CALC = os.path.dirname(OUT)
E = 'round7_2026-12-25/calculations/electronic/'
RUNS = {'ordered chains (round 5 cell)': ('round5_2026-12-18/calculations/filling_50pct/Ba_qHP_50pct/1_relax', 2, '4x3x1'),
        'zigzag chains (2x1)': (E + 'B_Ba_qHP_50pct_2x1_zigzag_chains/1_relax', 1, '2x3x1 (= folded 4x3x1)'),
        'double rows (1x2)': (E + 'B_Ba_qHP_50pct_1x2_double_rows/1_relax', 1, '4x2x1 (not equivalent)')}


def steps(path):
    L = gzip.open(path, 'rt').read().split('\n'); out, cur, i = [], {}, 0
    while i < len(L):
        s = L[i]
        if 'NELECT =' in s: nel = round(float(s.split()[2]))
        if s.startswith(' E-fermi'): cur = {'e': []}
        elif s.startswith(' k-point') and i + 1 < len(L) and 'band No' in L[i + 1]:
            i += 2; b = []
            while L[i].strip(): b.append(float(L[i].split()[1])); i += 1
            cur['e'].append(b)
        elif 'TOTAL-FORCE' in s:
            i += 2; F = []
            while '----' not in L[i]: F.append([float(x) for x in L[i].split()[3:6]]); i += 1
            cur['fmax'] = np.linalg.norm(F, axis=1).max()
        elif 'free  energy   TOTEN' in s: cur['F'] = float(s.split()[4])
        elif 'energy  without entropy' in s: cur['E0'] = float(s.split('=')[-1])
        elif 'LOOP+' in s: out.append(cur); cur = dict(cur)
        i += 1
    return nel // 2, out


rows, ref = [], None
for name, (d, mult, mesh) in RUNS.items():
    n, st = steps(f'{CALC}/{d}/OUTCAR.gz'); s = st[-1]; e = np.array(s['e'])
    E0, F = s['E0'] * mult, s['F'] * mult; ref = ref or (E0, F)
    rows.append(dict(arrangement=name, k_mesh=mesh, ionic_steps=len(st), Fmax_eVA=f"{s['fmax']:.4f}", PBE_gap_eV=f'{e[:, n].min() - e[:, n - 1].max():.4f}',
        E0_eV_per_240C2Ba=f'{E0:.5f}', dE0_vs_ordered_meV_per_Ba=f'{(E0 - ref[0]) * 500:.1f}', dF_vs_ordered_meV_per_Ba=f'{(F - ref[1]) * 500:.1f}',
        last_step_dE0_meV=f"{(st[-1]['E0'] - st[-2]['E0']) * mult * 1e3:.2f}"))
with open(f'{OUT}/data/ba50_arrangements_preliminary.csv', 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator='\n'); w.writeheader(); w.writerows(rows)
for r in rows: print(r)
