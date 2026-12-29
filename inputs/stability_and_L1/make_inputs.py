#!/usr/bin/env python3
"""The structures that were not finished on 2026-12-27: everything missing for the structural stability and the level-1 transport
(BoltzTraP2 + deformation potentials).  One folder per structure, the same steps and settings everywhere.  Run from anywhere:
    python3 inputs/stability_and_L1/make_inputs.py                 writes the task folders next to this script
    python3 inputs/stability_and_L1/make_inputs.py --zip FOLDER    also packs those still to be run: FOLDER/C60_remaining_26_structures_2026-12-29.zip
    python3 inputs/stability_and_L1/make_inputs.py --fix FOLDER    only what changed on 2026-12-29, for the package that is already on the
                                                                   cluster: FOLDER/C60_large_cells_fix_2026-12-29.zip

  1_relax      ions, a and b                               stability: energy, structure
  2_scf        charge density                              L1
  3_dense      dense k mesh for BoltzTraP2, PBE gap        L1
  4_vibration  finite displacements of the metal atoms     stability: does the metal sit in a minimum?
  5_hse_gap    HSE06 gap (cells up to 122 atoms)           L1
  6_strain     +-1 % along x and y, written by strain.py   L1: relaxation times
Numbers 08 to 19 keep the meaning they had in the earlier packages; 23 to 41 are new.  06, 07 and 20 to 22 answer other questions
(another order of the metal atoms, spin states of Na@qHP); they go to inputs/later_checks and are not packed.
Cells with more than 200 atoms run on one node and test themselves first (driver.sh explains why).
"""
import csv, os, shutil, sys, zipfile
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(f'{HERE}/../..'); INP, CALC = f'{ROOT}/inputs', f'{ROOT}/calculations'
sys.dont_write_bytecode = True; sys.path.insert(0, HERE)
import strain as ST                                                                    # INCAR texts and the strain series
PACKAGE, FIX = 'C60_remaining_26_structures_2026-12-29', 'C60_large_cells_fix_2026-12-29'; LATER = f'{INP}/later_checks'
R3A, R3B, R4, R5, R7, R10 = (f'{CALC}/{r}/calculations' for r in ('round3a_2026-11-23', 'round3b_2026-12-04', 'round4_2026-12-14', 'round5_2026-12-18', 'round7_2026-12-25', 'round10_2026-12-29'))
S7 = f'{INP}/transport_stage7_filling_inputs'
NORMAL = 'ALGO = Normal             ! driver.sh takes another minimiser where this one fails\n'
STATIC = 'IBRION = -1\nNSW = 0\n'
RELAX = NORMAL + """NELM = 300
NELMIN = 6
ISMEAR = 0
SIGMA = 0.05
EDIFF = 1E-5
IBRION = 2
POTIM = 0.3
NSW = 300
EDIFFG = -0.02
ISIF = 3
LATTICE_CONSTRAINTS = .TRUE. .TRUE. .FALSE.  ! relax a, b only; c = 25 A
LCHARG = .FALSE.
LWAVE = .TRUE.            ! first orbitals of the later steps
"""
SPIN = NORMAL + 'NELM = 300\nISMEAR = 0\nSIGMA = 0.05\nEDIFF = 1E-6\n' + STATIC + 'LCHARG = .FALSE.\nLWAVE = .FALSE.\nLORBIT = 11\n'
SCF = NORMAL + 'NELM = 300\nISMEAR = 0\nSIGMA = 0.02\nEDIFF = 1E-6\n' + STATIC + 'LORBIT = 11\nLCHARG = .TRUE.\nLWAVE = .FALSE.\n'
DENSE = NORMAL + 'NELM = 300\nICHARG = 11               ! CHGCAR from 2_scf\nISMEAR = -5\nNEDOS = 4001\nEDIFF = 1E-6\n' + STATIC + 'NBANDS = %d\nLORBIT = 11\nLCHARG = .FALSE.\nLWAVE = .FALSE.\n'
VIBRATION = NORMAL + """NELM = 300
ISMEAR = 0
SIGMA = 0.05
EDIFF = 1E-7
IBRION = 5                ! finite differences, metal atoms only (cages frozen)
NFREE = 2
POTIM = 0.02
NSW = 1
LCHARG = .FALSE.
LWAVE = .FALSE.
"""
HSE = """ALGO = All
TIME = 0.4
NELM = 100
LHFCALC = .TRUE.
HFSCREEN = 0.2
AEXX = 0.25
VDW_A1 = 0.383            ! D3(BJ) parameters for HSE06 (VASP has no defaults for hybrids)
VDW_A2 = 5.685
VDW_S8 = 2.310
PRECFOCK = Fast
ISMEAR = 0
SIGMA = 0.02
EDIFF = 1E-6
""" + STATIC + 'LCHARG = .FALSE.\nLWAVE = .TRUE.            ! a second try goes on from here\n'
FINISHED = (8, 31, 39, 40)          # round 10: the folders stay as a record of the inputs, but they are not packed any more
SLURM = """#!/bin/bash
#SBATCH -J %s
#SBATCH -N %s
#SBATCH --ntasks-per-node=%s
#SBATCH --cpus-per-task=1
#SBATCH --mem=%s
#SBATCH --time=4-00:00:00
#SBATCH -p hfacexclu08
#SBATCH --exclude=node909
#SBATCH -o %%j.out
#SBATCH -e %%j.err
# steps: steps.txt; what happens in them, modules and the path of VASP: ../driver.sh.  Finished steps are skipped: submit again after a time limit
cd "$SLURM_SUBMIT_DIR" && . ../driver.sh && main
"""
NODES, ONE_NODE = ('2', '32', '120G'), ('1', '64', '180G')
# cell: relaxation (also vibration, HSE06), SCF, dense mesh, NBANDS of the dense mesh
CELL = {'qHP': ((4, 3), (8, 6), (16, 9), 336), 'qHP 2x1': ((2, 3), (4, 6), (8, 9), 672), 'qHP 1x2': ((4, 2), (8, 3), (16, 5), 672),
        'qTP2': ((4, 4), (8, 8), (16, 16), 208), 'qTP2 c(2x2)': ((4, 4), (6, 6), (12, 12), 336), 'qTP2 2x2': ((2, 2), (4, 4), (8, 8), 672)}
POT = {**{m: m for m in ('Li', 'Na')}, **{m: m + '_sv' for m in ('K', 'Rb', 'Cs', 'Ca', 'Sr', 'Ba', 'Sc', 'Y')}}
ONE = 'ISPIN = 1                 ! the filled networks relaxed to 0 uB\n'


# ------------------------------------------------------------------ structures
def read(p):
    L = open(p).read().split('\n'); lat = np.array([[float(x) for x in l.split()] for l in L[2:5]]) * float(L[1])
    n = [int(x) for x in L[6].split()]; i = 8 if L[7].strip()[0] in 'Dd' else 9; assert L[i - 1].strip()[0] in 'Dd', p
    F = np.array([[float(x) for x in l.split()[:3]] for l in L[i:i + sum(n)]]); el = L[5].split(); assert el[0] == 'C' and len(el) == 2, p
    return lat, F[:n[0]], F[n[0]:], el[1]


def distances(lat, A, B): d = A[:, None] - B[None]; return np.linalg.norm((d - np.round(d)) @ lat, axis=2)


def check(name, lat, C, M):
    """every carbon cage closed and linked as before (94 bonds per cage), no metal atom too close to the wall"""
    r = distances(lat, C, C); assert ((r < 1.75) & (r > .1)).sum() // 2 == 94 * len(C) // 60 and r[r > .1].min() > 1.34, name
    near = distances(lat, M, C).min(1); assert near.min() > 2.1 and near.max() < 3.6, (name, near)


def supercell(lat, C, M, S, keep):
    """cell S @ lat; all carbon atoms, metal only in the cages (integer translations) listed in keep"""
    S = np.array(S); m = round(abs(np.linalg.det(S))); inv = np.linalg.inv(S); T = []
    for i in range(-2, 3):
        for j in range(-2, 3):
            f = (np.array([i, j, 0]) @ inv) % 1; f[np.isclose(f, 1)] = 0
            if not any(np.allclose(f, g) for g, _ in T): T.append((f, (i, j)))
    T = sorted(T, key=lambda t: tuple(np.round(t[0], 6))); assert len(T) == m
    cage = lambda t: next(k for k, (f, _) in enumerate(T) if np.allclose((np.array([*t, 0]) @ inv - f + .5) % 1, .5))
    return S @ lat, np.vstack([(C @ inv + f) % 1 for f, _ in T]), np.vstack([(M @ inv + T[cage(t)][0]) % 1 for t in keep])


def moved(lat, C, M, distance):
    """push every metal atom straight on toward the wall until its nearest carbon atom is this far away"""
    out = []
    for m in M:
        r = distances(lat, C, m[None])[:, 0]; own = np.argsort(r)[:60]; d = C[own] - m; centre = m + (d - np.round(d)).mean(0); v = m - centre
        x = next(centre + v * s for s in np.arange(1, 3, .001) if distances(lat, C, (centre + v * s)[None]).min() <= distance); out.append(x)
    return np.array(out)


def poscar(name, lat, C, M, m, fixed=False):
    rows = [(r % 1, 'F F F' if i < len(C) else 'T T T') for i, r in enumerate(np.vstack([C, M]))]
    return f'{name}\n1.0\n' + ''.join('  %18.12f %18.12f %18.12f\n' % tuple(v) for v in lat) + f'  C  {m}\n  {len(C)}  {len(M)}\n' + ('Selective dynamics\n' if fixed else '') + \
        'Direct\n' + ''.join('  %.12f  %.12f  %.12f' % tuple(r) + (f'  {f}\n' if fixed else '\n') for r, f in rows)


# ------------------------------------------------------------------ one task
DONE = []


def task(number, name, cell, structure, steps, job=None, extra='', spin=False, source='', dense=None, points=None, files=(), where=HERE):
    """structure = (lattice, C, M, metal); extra = INCAR lines of this metal; dense = finished dense mesh (for the strained cells);
    points = folder of a strain series that was started earlier: the same five points, files unchanged, so that its results fit;
    spin: an odd number of electrons per cage on qHP, start every step after the relaxation with a moment (Li@qHP relaxed to 1.69 uB)"""
    lat, C, M, m = structure; top = f'{where}/{number:02d}_{name}'; kr, ks, kd, nb = CELL[cell]; check(name, lat, C, M); os.makedirs(top)
    large = len(C) + len(M) > 200; w = lambda f, t: ST.write(f'{top}/{f}', t)
    vib = (lambda t: t) if large else (lambda t: t.replace('KPAR = 1\nNCORE = 8\n', 'KPAR = 4\nNCORE = 4\n'))       # parallel settings of the finished vibration runs
    TEXT = {'1_relax': (RELAX, kr), '1b_spin': (SPIN, kr), '2_scf': (SCF, ks), '3_dense': (DENSE % nb, kd), '4_vibration': (VIBRATION, kr), '5_hse_gap': (HSE, kr)}
    for s in steps:
        if s == '6_strain': continue
        inc, k = TEXT[s]; common = ST.COMMON + extra
        if large: common = common.replace('KPAR = 1\nNCORE = 8\n', 'KPAR = 4\nNCORE = 4\n')                  # 64 processes on one node
        if large and s == '3_dense': inc = inc.replace('LORBIT = 11\n', '')          # would not fit into the memory of one node; the weights on the cages come from 2_scf
        if spin and s != '1_relax': assert ONE in common; common = common.replace(ONE, f'ISPIN = 2                 ! an odd number of electrons per cage: start with a moment\nMAGMOM = {len(C)}*0.05 {len(M)}*1.0\n')
        w(f'{s}/INCAR', f'SYSTEM = {name}_{s}\n' + (vib(common) if s == '4_vibration' else common) + inc)
        w(f'{s}/KPOINTS', ST.kpoints(k)); w(f'{s}/POSCAR', poscar(f'{name}: {source}', lat, C, M, m, fixed=s == '4_vibration' and '1_relax' not in steps))
    if dense:                                       # everything before the strain series was calculated in an earlier round
        K = ST.levels(dense); mesh = ST.static_mesh(kd, ks, K); ST.series(f'{top}/6_strain', name, poscar(name, lat, C, M, m), kr, mesh)
    if points:
        for p in ST.POINTS: shutil.copytree(f'{points}/{p[0]}', f'{top}/6_strain/{p[0]}')
        w('6_strain/points.txt', ''.join(p[0] + '\n' for p in ST.POINTS))
    w('steps.txt', ''.join(s + '\n' for s in steps)); w('POTCAR_SPEC', f'C\n{POT[m]}\n'); w('run.slurm', SLURM % (job or 'C60_' + name, *(ONE_NODE if large else NODES)))
    for f, t in files: w(f, t)
    if where == HERE: DONE.append((number, name, cell, len(C) + len(M), steps))


FILLING = ['1_relax', '2_scf', '3_dense', '4_vibration', '5_hse_gap', '6_strain']; LARGE = [s for s in FILLING if s != '5_hse_gap']
METAL = ['2_scf', '3_dense', '4_vibration']         # half-filled bands: no gap, so neither HSE06 nor deformation potentials


def partly_filled():
    old = lambda name: read(f'{S7}/{name}/1_relax/POSCAR')
    r7 = 'last structure of round 7'; full = 'metal atoms removed from the relaxed full network'
    task(6, 'Ba_qHP_50pct_zigzag', 'qHP 2x1', read(f'{R7}/electronic/B_Ba_qHP_50pct_2x1_zigzag_chains/1_relax/CONTCAR'), ['1_relax', '2_scf', '3_dense'], 'Ba50_2x1', source=r7, where=LATER)
    task(7, 'Ba_qHP_50pct_double_rows', 'qHP 1x2', read(f'{R7}/electronic/B_Ba_qHP_50pct_1x2_double_rows/1_relax/CONTCAR'), ['1_relax', '2_scf', '3_dense'], 'Ba50_1x2', source=r7, where=LATER)
    for n, m, pct in ((9, 'Sr', 50), (10, 'Ca', 50), (11, 'Sr', 25), (12, 'Sr', 75), (13, 'Ca', 25), (14, 'Ca', 75)):
        task(n, f'{m}_qTP2_{pct}pct', 'qTP2 c(2x2)' if pct == 50 else 'qTP2 2x2', old(f'{m}_qTP2_{pct}pct'), FILLING if pct == 50 else LARGE, f'fill_{m}_qTP2_{pct}pct', source=full)
    for n, m, pct in ((15, 'Ca', 25), (16, 'Ca', 75), (17, 'Ba', 25), (18, 'Ba', 75)):
        s = read(f'{R10}/17_Ba_qHP_25pct/1_relax/run_3/POSCAR') if n == 17 else old(f'{m}_qHP_{pct}pct')        # 17: calculated twice in round 10, -2148.571 eV and Fmax 0.031 eV/A both times
        task(n, f'{m}_qHP_{pct}pct', 'qHP 2x1', s, LARGE, f'fill_{m}_qHP_{pct}pct', source='last structure of round 10 with right forces' if n == 17 else full)
    lat, C, M, m = read(f'{R4}/transport_stage1/Sr_qHP/1_scf/POSCAR')
    task(19, 'Sr_qHP_50pct', 'qHP', (lat, C, M[:1], m), FILLING, 'Sr50_qHP', source=full)
    two = np.diag([2, 1, 1]); half = np.array([.5, 1, 1]); C2 = np.vstack([C * half, C * half + [.5, 0, 0]]); M2 = np.vstack([M * half, M * half + [.5, 0, 0]])
    for n, pct, k in ((23, 25, 1), (24, 75, 3)):    # the same cages as in the Ca and Ba cells
        task(n, f'Sr_qHP_{pct}pct', 'qHP 2x1', (two @ lat, C2, M2[:k], m), LARGE, f'fill_Sr_qHP_{pct}pct', source=full)
    lat0 = read_empty(f'{R4}/transport_stage1/qTP2_pristine/1_scf/POSCAR'); lat, C, M, m = read(f'{R7}/electronic/A_qTP2_Ba_full_filling/1_scf/POSCAR')
    for n, pct, S, keep in ((25, 25, np.diag([2, 2, 1]), [(0, 0)]), (26, 50, [[1, 1, 0], [-1, 1, 0], [0, 0, 1]], [(0, 0)]), (27, 75, np.diag([2, 2, 1]), [(0, 0), (1, 0), (0, 1)])):
        start = supercell(lat0 + (lat - lat0) * pct / 100, C, M, S, keep)      # start lattice between metal-free and full, as for Sr and Ca
        task(n, f'Ba_qTP2_{pct}pct', 'qTP2 c(2x2)' if pct == 50 else 'qTP2 2x2', (*start, m), FILLING if pct == 50 else LARGE, f'fill_Ba_qTP2_{pct}pct', source=full)


def read_empty(p):
    L = open(p).read().split('\n'); return np.array([[float(x) for x in l.split()] for l in L[2:5]]) * float(L[1])


def finished_structures():
    r5 = f'{R5}/filling_50pct'; r = 'relaxed in round 5'
    task(28, 'Ca_qHP_50pct', 'qHP', read(f'{r5}/Ca_qHP_50pct/1_relax/CONTCAR'), ['4_vibration', '6_strain'], source=r, dense=f'{r5}/Ca_qHP_50pct/3_dense_dos_boltztrap')
    task(8, 'Ba_qHP_50pct', 'qHP', read(f'{r5}/Ba_qHP_50pct/1_relax/CONTCAR'), ['4_vibration', '6_strain'], 'dpt_Ba_qHP_50pct', source=r, points=f'{INP}/transport_stage6_dpt_inputs/Ba_qHP_50pct')
    task(30, 'Sr_qHP_100pct', 'qHP', read(f'{R4}/transport_stage1/Sr_qHP/1_scf/POSCAR'), ['6_strain'], dense=f'{R4}/transport_stage1/Sr_qHP/3_dense_dos_boltztrap')
    task(31, 'Ba_qTP2_100pct', 'qTP2', read(f'{R7}/electronic/A_qTP2_Ba_full_filling/1_scf/POSCAR'), ['6_strain'], dense=f'{R7}/electronic/A_qTP2_Ba_full_filling/3_dense_dos_boltztrap')
    index = {r['path']: r for r in csv.DictReader(open(f'{CALC}/CALCULATION_INDEX.csv'))}
    for n, m, net in ((32, 'Li', 'qHP'), (33, 'K', 'qHP'), (34, 'Rb', 'qHP'), (35, 'Na', 'qTP2'), (36, 'K', 'qTP2'), (37, 'Rb', 'qTP2'), (38, 'Cs', 'qTP2')):
        p = [q for q, r in index.items() if r['metal'] == m and r['host'] == net and r['task'] == 'structure relaxation' and r['filling_pct'] == '100' and r['status'] == 'ok']
        p = min(p, key=lambda q: float(index[q]['E0_eV'])); assert net == 'qHP' or abs(float(index[p]['mag_uB'])) < .001     # qTP2: the moment is gone after one ionic step
        task(n, f'{m}_{net}_100pct', net, read(f'{CALC}/{p}/CONTCAR'), METAL, spin=net == 'qHP', source='relaxed in ' + p.split('_')[0])


def undecided():
    """Sc and Y on qHP (never decided), Y on qTP2: does the metal stay?  Start: relaxed Ca network, metal closer to the wall"""
    S = {(r['metal'], r['host']): r for r in csv.DictReader(open(f'{ROOT}/data/02_structures.csv')) if r['lowest'] == 'yes'}; e = lambda *k: float(S[k]['E0_eV'])
    for n, m, net, near in ((39, 'Y', 'qHP', 2.33), (40, 'Y', 'qTP2', 2.33), (41, 'Sc', 'qHP', 2.18)):         # nearest carbon as in M@C60 and Sc@qTP2
        lat, C, M, _ = read(f'{R3A}/Ca/2_{net}_Ca_inside_cage/CONTCAR'); M = moved(lat, C, M, near); limit = e('none', net) + len(M) * e(m, 'bulk metal') / 2
        steps = ['1_relax'] + (['1b_spin'] if net == 'qHP' else []) + METAL
        task(n, f'{m}_{net}_100pct', net, (lat, C, M, m), steps, extra='LMAXMIX = 4               ! d electrons\n', spin=net == 'qHP', source='relaxed Ca network, metal moved to %.2f A from the wall' % near,
             files=[('limit.txt', '%.6f %d\n' % (limit, len(M)))])


os.makedirs(LATER, exist_ok=True)
for top in (HERE, LATER):
    for d in sorted(os.listdir(top)):
        if d[:2].isdigit() and os.path.isdir(f'{top}/{d}'): shutil.rmtree(f'{top}/{d}')
partly_filled(); finished_structures(); undecided()
for i, s in enumerate(('antiparallel', 'nonmagnetic', 'parallel')):                    # unchanged, with a job script of their own
    shutil.copytree(f'{INP}/transport_stage8_check_inputs/Na_qHP_{s}', f'{LATER}/{20 + i}_Na_qHP_spin_{s}')
assert len(DONE) == 30, len(DONE); print(len(DONE), 'task folders written to', HERE)
if '--list' in sys.argv:
    for n, name, cell, atoms, steps in sorted(DONE): print(f'{n:02d} {name:28s}{cell:13s}{atoms:4d} atoms  ' + ' '.join(steps))


def pack(option, name, place):
    """zip file with everything in this folder; place(first part of the path) = where it goes in the zip, None = leave it out"""
    if option not in sys.argv: return
    out = os.path.abspath(sys.argv[sys.argv.index(option) + 1]); target = f'{out}/{name}.zip'; os.makedirs(out, exist_ok=True)
    with zipfile.ZipFile(target, 'w', zipfile.ZIP_DEFLATED) as z:
        for d, _, fs in sorted(os.walk(HERE)):
            for f in sorted(fs):
                p = os.path.relpath(f'{d}/{f}', HERE); first = p.split(os.sep)[0]
                if first in ('make_inputs.py', '__pycache__', 'results', 'bad_nodes.txt') or place(first) is None: continue
                z.write(f'{d}/{f}', place(first) + p)
    print(target, os.path.getsize(target) // 1024, 'kB')


big = [f'{n:02d}_{name}' for n, name, _, atoms, _ in DONE if atoms > 200]; assert len(big) == 12
pack('--zip', PACKAGE, lambda top: None if top == '0_update.sh' or top[:2].isdigit() and int(top[:2]) in FINISHED else PACKAGE + '/')
pack('--fix', FIX, lambda top: 'new_large_cells/' if top in big else None if top[:2].isdigit() or top in ('strain.py', 'cage_weights.py') else '')      # to be unpacked in the folder of the package; the two scripts did not change
