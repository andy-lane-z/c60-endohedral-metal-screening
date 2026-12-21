#!/usr/bin/env python3
"""Generate partial-filling inputs for M@qHP (M = Ca, Ba): 50 % and 75 %.

usage (from the repository root): python3 inputs/transport_stage2_inputs/make_partial_filling.py

Starting structures are the relaxed fully filled networks (transport_stage1_inputs/<M>_qHP/1_scf/POSCAR,
2 cages and 2 metals per primitive cell); metals are removed to reach the target filling.
  50 %: primitive cell (2 cages), metal kept in cage A only    -> 120 C + 1 M, k 4x3x1 / 8x6x1 / 16x9x1
  75 %: 2x1 supercell (4 cages), cage B of the second copy empty -> 240 C + 3 M, k 2x3x1 / 4x6x1 / 8x9x1
The 25 % inputs (2x1, 1 metal) already exist in partial_filling_25pct/ and use the same 2x1 settings.
Each system gets 1_relax (ISIF = 3, in-plane cell only) -> 2_scf -> 3_dense_dos_boltztrap.
"""
import math, os, re
import numpy as np

R = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
S2 = f'{R}/transport_stage2_inputs'
ZV = {'C': 4, 'Ca': 10, 'Ba': 10}
POT = {'Ca': 'Ca_sv', 'Ba': 'Ba_sv'}


def readpos(p):
    L = open(p).read().split('\n')
    lat = np.array([[float(x) for x in L[i].split()] for i in (2, 3, 4)]) * float(L[1])
    n = [int(x) for x in L[6].split()]
    i = 7 + (L[7].strip()[0] in 'sS')
    F = np.array([[float(x) for x in L[i + 1 + j].split()[:3]] for j in range(sum(n))])
    return lat, n, F


def writepos(p, title, lat, el, n, F):
    s = [title, '1.0'] + ['  %18.12f %18.12f %18.12f' % tuple(v) for v in lat] + \
        ['  ' + '  '.join(el), '  ' + '  '.join(map(str, n)), 'Direct'] + ['  %.12f  %.12f  %.12f' % tuple(r) for r in F]
    open(p, 'w').write('\n'.join(s) + '\n')


def nbands(nel, extra):
    return int(math.ceil((nel / 2 + extra) / 16) * 16)


def setnb(txt, nb):
    return re.sub(r'NBANDS = \d+', f'NBANDS = {nb}', txt)


def setsys(txt, name):
    return re.sub(r'^SYSTEM = .*$', f'SYSTEM = {name}', txt, flags=re.M)


def kp(mesh):
    return f'Gamma-centred\n0\nGamma\n{mesh}\n0 0 0\n'


slurm25 = open(f'{S2}/partial_filling_25pct/Ba_qHP_25pct/2_scf/run.slurm').read()
base_slurm = re.sub(r'cp \.\./1_relax/CONTCAR POSCAR\n', '', slurm25)


def slurm(job, pre=''):
    s = re.sub(r'#SBATCH -J .*', f'#SBATCH -J {job}', base_slurm)
    return s.replace('mpirun -np', pre + 'mpirun -np') if pre else s


for M in ('Ca', 'Ba'):
    lat, n, F = readpos(f'{R}/transport_stage1_inputs/{M}_qHP/1_scf/POSCAR')
    C, Mp = F[:n[0]], F[n[0]:]
    assert len(Mp) == 2
    t1 = f'{R}/transport_stage1_inputs/{M}_qHP'
    t25 = f'{S2}/partial_filling_25pct/{M}_qHP_25pct'
    relax_prim = open(f'{R}/full_screen_inputs/{M}/2_qHP_{M}_inside_cage/INCAR').read()

    # ---------------- 50 %: primitive cell, metal in one cage
    F50 = np.vstack([C, Mp[:1]]); nel = ZV['C'] * len(C) + ZV[M]; nb = nbands(nel, 80)
    runs50 = {'1_relax': (setsys(relax_prim, f'{M}_qHP_50pct_relax'), '4 3 1', ''),
              '2_scf': (setsys(open(f'{t1}/1_scf/INCAR').read(), f'{M}_qHP_50pct_scf'), '8 6 1',
                        'cp ../1_relax/CONTCAR POSCAR\n'),
              '3_dense_dos_boltztrap': (setnb(setsys(open(f'{t1}/3_dense_dos_boltztrap/INCAR').read(), f'{M}_qHP_50pct_dense'), nb),
                                        '16 9 1', 'cp ../1_relax/CONTCAR POSCAR\ncp ../2_scf/CHGCAR .\n')}
    # ---------------- 75 %: 2x1 supercell, 3 metals in 4 cages
    lat2 = lat.copy(); lat2[0] *= 2
    C2 = np.vstack([C * [0.5, 1, 1], C * [0.5, 1, 1] + [0.5, 0, 0]])
    M2 = np.vstack([Mp * [0.5, 1, 1], Mp[:1] * [0.5, 1, 1] + [0.5, 0, 0]])
    F75 = np.vstack([C2, M2]); nel75 = ZV['C'] * len(C2) + 3 * ZV[M]; nb75 = nbands(nel75, 160)
    runs75 = {'1_relax': (setsys(open(f'{t25}/1_relax/INCAR').read(), f'{M}_qHP_75pct_relax'), '2 3 1', ''),
              '2_scf': (setsys(open(f'{t25}/2_scf/INCAR').read(), f'{M}_qHP_75pct_scf'), '4 6 1',
                        'cp ../1_relax/CONTCAR POSCAR\n'),
              '3_dense_dos_boltztrap': (setnb(setsys(open(f'{t25}/3_dense_dos_boltztrap/INCAR').read(), f'{M}_qHP_75pct_dense'), nb75),
                                        '8 9 1', 'cp ../1_relax/CONTCAR POSCAR\ncp ../2_scf/CHGCAR .\n')}
    for pct, (lt, FF, nm, runs, nelx, nbx) in {
            50: (lat, F50, 1, runs50, nel, nb), 75: (lat2, F75, 3, runs75, nel75, nb75)}.items():
        nC = len(FF) - nm
        for r, (inc, k, pre) in runs.items():
            d = f'{S2}/partial_filling_{pct}pct/{M}_qHP_{pct}pct/{r}'
            os.makedirs(d, exist_ok=True)
            cells = '2 cages (primitive cell)' if pct == 50 else '4 cages (2x1 supercell)'
            writepos(f'{d}/POSCAR', f'{M}_qHP {pct}% filling: {nm} {M} in {cells}', lt, ['C', M], [nC, nm], FF)
            open(f'{d}/INCAR', 'w').write(inc)
            open(f'{d}/KPOINTS', 'w').write(kp(k))
            open(f'{d}/POTCAR_SPEC', 'w').write(f'C\n{POT[M]}\n')
            open(f'{d}/run.slurm', 'w').write(slurm(f'{M}{pct}_{r[:5]}', pre))
        X = FF @ lt
        inv = np.linalg.inv(lt)
        mic = lambda v: (lambda f: (f - np.round(f)) @ lt)(v @ inv)
        near = [np.sort(np.linalg.norm(mic(X[:nC] - X[nC + j]), axis=1))[0] for j in range(nm)]
        mm = min(np.linalg.norm(mic(X[nC + i] - X[nC + j])) for i in range(nm) for j in range(nm) if i != j) if nm > 1 else float('nan')
        print(f'{M} {pct}%: {nC} C + {nm} {M}, NELECT {nelx}, NBANDS {nbx}, metal-nearest-C '
              + ', '.join(f'{x:.2f}' for x in near) + f' A, min metal-metal {mm:.2f} A')
