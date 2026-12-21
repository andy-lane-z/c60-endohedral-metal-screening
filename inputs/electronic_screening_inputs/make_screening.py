#!/usr/bin/env python3
"""Generate the electronic-screening input package (step 1 before any kappa_L work).

Part A  Ca/Sr/Ba@qTP2, 100 % filling: SCF -> band path -> dense DOS (BoltzTraP2) -> HSE06 gap
        (about 8 h on one node for 61 atoms; --no-hse leaves the HSE step out).
Part B  is screened with PBE gaps only: HSE on 242-atom cells would take days.
Part B  Ba@qHP, 50 % filling, the two other cage arrangements that fit in 2x1 / 1x2 cells
        (the primitive 50 % cell can only hold the ordered one): relax -> SCF -> DOS.
        The ordered arrangement is the round-5 primitive cell; the supercell k meshes are
        exactly its meshes folded (4x3x1 -> 2x3x1 or 4x2x1), so energies compare directly.

Run from the repository root:  python3 inputs/electronic_screening_inputs/make_screening.py
"""
import os, re, sys, shutil, itertools
WITH_HSE = '--no-hse' not in sys.argv
import numpy as np

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
OUT = os.path.join(ROOT, 'inputs', 'electronic_screening_inputs')
R3A = os.path.join(ROOT, 'calculations', 'round3a_2026-11-23', 'calculations')
VASP = '/public/home/xinyuez2025/vasp6.4.3/vasp.6.4.3/bin/vasp_std'

COMMON = """PREC = Accurate
ENCUT = 520
GGA = PE
IVDW = 12                 ! DFT-D3(BJ), same Hamiltonian as every earlier run
LASPH = .TRUE.
LREAL = .FALSE.
ADDGRID = .TRUE.
ISYM = 0
ISPIN = 1                 ! Ca/Sr/Ba networks relaxed to 0 uB
LDIPOL = .TRUE.
IDIPOL = 3
DIPOL = 0.5 0.5 0.5
LORBIT = 11
"""
HSE = """LHFCALC = .TRUE.
HFSCREEN = 0.2
AEXX = 0.25
VDW_A1 = 0.383            ! D3(BJ) parameters for HSE06 (VASP has no defaults for hybrids)
VDW_A2 = 5.685
VDW_S8 = 2.310
PRECFOCK = Fast
ALGO = All
TIME = 0.4
"""

def kp(n1, n2):
    return f"Gamma-centred\n0\nGamma\n{n1} {n2} 1\n0 0 0\n"

KPATH = """G-X-U-Y-G
40
Line-mode
Reciprocal
0.0 0.0 0.0  ! G
0.5 0.0 0.0  ! X

0.5 0.0 0.0  ! X
0.5 0.5 0.0  ! U

0.5 0.5 0.0  ! U
0.0 0.5 0.0  ! Y

0.0 0.5 0.0  ! Y
0.0 0.0 0.0  ! G
"""

def slurm(name, body):
    return f"""#!/bin/bash
#SBATCH -J {name}
#SBATCH -N 1
#SBATCH --ntasks-per-node=64
#SBATCH -p hfacexclu08
#SBATCH -o %j.out
#SBATCH -e %j.err
set -e
module purge
module load compiler/intel/2021.3.0
module load mpi/intelmpi/2021.3.0
export MKL_DEBUG_CPU_TYPE=5
export MKL_CBWR=AVX2
VASP={VASP}
[ -f POTCAR ] || {{ echo "POTCAR missing: build it from POTCAR_SPEC in this folder"; exit 1; }}
run() {{ ( cd "$1" && cp ../POTCAR . && mpirun -np 64 $VASP > vasp.log 2>&1 ); }}
{body}"""

# ---------------------------------------------------------------- POSCAR helpers
def read_poscar(p):
    L = open(p).read().split('\n')
    s = float(L[1]); lat = np.array([[float(x) for x in L[i].split()] for i in (2, 3, 4)]) * s
    el = L[5].split(); n = [int(x) for x in L[6].split()]
    i0 = 8 if L[7].strip()[0] in 'Dd' else 9
    fr = np.array([[float(x) for x in L[i].split()[:3]] for i in range(i0, i0 + sum(n))])
    return lat, el, n, fr

def write_poscar(p, title, lat, el, n, fr):
    with open(p, 'w') as f:
        f.write(title + '\n   1.0\n')
        for v in lat: f.write('  %20.14f %20.14f %20.14f\n' % tuple(v))
        f.write('  ' + '  '.join(el) + '\n  ' + '  '.join(map(str, n)) + '\nDirect\n')
        for r in fr: f.write('  %.12f  %.12f  %.12f\n' % tuple(r % 1.0))

def cc_bonds(lat, fr, cut=1.75):
    d = fr[:, None, :] - fr[None, :, :]; d -= np.round(d)
    r = np.linalg.norm(d @ lat, axis=2)
    return int(((r < cut) & (r > 0.1)).sum() // 2)

def wfile(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, 'w').write(text)

# ---------------------------------------------------------------- Part A: qTP2 metals
def part_a():
    for M in ('Ca', 'Sr', 'Ba'):
        top = os.path.join(OUT, f'A_qTP2_{M}_full_filling')
        lat, el, n, fr = read_poscar(os.path.join(R3A, M, f'2_qTP2_{M}_inside_cage', 'CONTCAR'))
        assert el == ['C', M] and n == [60, 1], (el, n)
        assert cc_bonds(lat, fr[:60]) == 94
        steps = {
            '1_scf': (COMMON + "ALGO = Normal\nNELM = 300\nISMEAR = 0\nSIGMA = 0.02\nEDIFF = 1E-6\n"
                      "IBRION = -1\nNSW = 0\nLCHARG = .TRUE.\nLAECHG = .TRUE.   ! AECCAR0/2 for Bader\n" +
                      ("LWAVE = .TRUE.    ! WAVECAR seeds 4_hse_gap, deleted afterwards\n" if WITH_HSE else "LWAVE = .FALSE.\n") + "NCORE = 4\nKPAR = 4\n", kp(8, 8)),
            '2_bands': (COMMON + "ALGO = Normal\nNELM = 300\nICHARG = 11        ! CHGCAR from 1_scf\nISMEAR = 0\n"
                        "SIGMA = 0.02\nEDIFF = 1E-6\nIBRION = -1\nNSW = 0\nNBANDS = 208\nLCHARG = .FALSE.\n"
                        "LWAVE = .FALSE.\nNCORE = 4\nKPAR = 4\n", KPATH),
            '3_dense_dos_boltztrap': (COMMON + "ALGO = Normal\nNELM = 300\nICHARG = 11        ! CHGCAR from 1_scf; vasprun.xml feeds BoltzTraP2\n"
                                      "ISMEAR = -5\nNEDOS = 4001\nEDIFF = 1E-6\nIBRION = -1\nNSW = 0\nNBANDS = 208\n"
                                      "LCHARG = .FALSE.\nLWAVE = .FALSE.\nNCORE = 4\nKPAR = 4\n", kp(16, 16)),
            '4_hse_gap': (COMMON + HSE + "ISTART = 1          ! PBE WAVECAR from 1_scf\nNELM = 300\nISMEAR = 0\nSIGMA = 0.02\n"
                          "EDIFF = 1E-6\nIBRION = -1\nNSW = 0\nLCHARG = .FALSE.\nLWAVE = .FALSE.\nNCORE = 4\nKPAR = 4\n", kp(4, 4)),
        }
        if not WITH_HSE: steps.pop('4_hse_gap')
        for s, (inc, k) in steps.items():
            d = os.path.join(top, s)
            wfile(os.path.join(d, 'INCAR'), f"SYSTEM = {M}_qTP2_100pct_{s}\n" + inc)
            wfile(os.path.join(d, 'KPOINTS'), k)
            write_poscar(os.path.join(d, 'POSCAR'), f'{M}@qTP2 100% (round3a CONTCAR)', lat, el, n, fr)
        wfile(os.path.join(top, 'POTCAR_SPEC'), f'C\n{M}_sv\n')
        wfile(os.path.join(top, 'run.slurm'), slurm(f'{M}qTP2_scr', """run 1_scf
cp 1_scf/CHGCAR 2_bands/;  run 2_bands
cp 1_scf/CHGCAR 3_dense_dos_boltztrap/;  run 3_dense_dos_boltztrap
""" + ("""cp 1_scf/WAVECAR 4_hse_gap/;  run 4_hse_gap
rm -f 1_scf/WAVECAR 4_hse_gap/WAVECAR
""" if WITH_HSE else "") + """rm -f 2_bands/CHGCAR 3_dense_dos_boltztrap/CHGCAR
"""))

# ---------------------------------------------------------------- Part B: Ba 50 % arrangements
def part_b():
    lat, el, n, fr = read_poscar(os.path.join(R3A, 'Ba', '2_qHP_Ba_inside_cage', 'CONTCAR'))
    assert el == ['C', 'Ba'] and n == [120, 2]
    C, Ba = fr[:120], fr[120:]
    # assign C to cages (nearest Ba under minimum image: each Ba sits in its own cage)
    d = C[:, None, :] - Ba[None, :, :]; d -= np.round(d)
    cage = np.argmin(np.linalg.norm(d @ lat, axis=2), axis=1)
    assert (np.bincount(cage) == 60).all()
    # Cage lattice is centred rectangular: cage 0 at (0,0), cage 1 at (1/2,1/2); six neighbours each
    # (+-a at 9.18 A, four diagonals at 9.22 A).  The C framework has x and y mirrors (checked to
    # 0.008 A), so within 2x1 and 1x2 cells there are exactly two arrangements besides the ordered one:
    #   ordered (round 5):   filled chains along a        -> 2 of 6 neighbours filled
    #   2x1 cages (0,0)+(1/2,1/2): filled zigzag chains along b -> 2 of 6 filled, different topology
    #   1x2 cages (0,0)+(1/2,1/2): filled double rows (bands) along a -> 4 of 6 filled (clustered)
    def supercell(axis, keep):
        S = np.eye(3); S[axis, axis] = 2; slat = S @ lat
        def sc(f, t): g = f.copy(); g[:, axis] = (g[:, axis] + t) / 2; return g
        SC = np.vstack([sc(C, 0), sc(C, 1)])
        assert cc_bonds(slat, SC) == 2 * cc_bonds(lat, C) == 376
        site = {(k, t): sc(Ba[[k]], t) for k in (0, 1) for t in (0, 1)}
        return slat, SC, np.vstack([site[x] for x in keep])
    configs = {
        'B_Ba_qHP_50pct_2x1_zigzag_chains': (0, [(0, 0), (1, 0)],
            'cages (0,0)+(1/2,1/2) filled, next cell along a empty: filled zigzag chains along b (2 of 6 neighbours filled)'),
        'B_Ba_qHP_50pct_1x2_double_rows': (1, [(0, 0), (1, 0)],
            'cages (0,0)+(1/2,1/2) filled, next cell along b empty: filled double rows along a (4 of 6 neighbours filled)'),
    }
    for name, (axis, keep, desc) in configs.items():
        top = os.path.join(OUT, name)
        slat, SC, BaS = supercell(axis, keep)
        frs = np.vstack([SC, BaS])
        kr, ks, kd = ((2, 3), (4, 6), (8, 9)) if axis == 0 else ((4, 2), (8, 3), (16, 5))
        relax = (COMMON.replace('LORBIT = 11\n', '') +
                 "ALGO = All               ! direct minimisation: the 2x1 Ba 75 % supercell diverged with density mixing\n"
                 "TIME = 0.2\nNELM = 200\nNELMIN = 6\nISMEAR = 0\nSIGMA = 0.05\nEDIFF = 1E-5\n"
                 "IBRION = 2\nPOTIM = 0.3\nNSW = 300\nEDIFFG = -0.02\nISIF = 3\n"
                 "LATTICE_CONSTRAINTS = .TRUE. .TRUE. .FALSE.  ! relax a,b only; c = 25 A\n"
                 "LCHARG = .FALSE.\nLWAVE = .FALSE.\nKPAR = 2\nNCORE = 8\n")
        scf = (COMMON + "ALGO = All\nTIME = 0.2\nNELM = 200\nISMEAR = 0\nSIGMA = 0.02\nEDIFF = 1E-6\n"
               "IBRION = -1\nNSW = 0\nLCHARG = .TRUE.\nLWAVE = .FALSE.\nKPAR = 2\nNCORE = 8\n")
        dos = (COMMON + "ALGO = Normal\nNELM = 300\nICHARG = 11        ! CHGCAR from 2_scf\nISMEAR = -5\nNEDOS = 4001\n"
               "EDIFF = 1E-6\nIBRION = -1\nNSW = 0\nNBANDS = 672\nLCHARG = .FALSE.\nLWAVE = .FALSE.\nKPAR = 2\nNCORE = 8\n")
        for s, inc, k in (('1_relax', relax, kp(*kr)), ('2_scf', scf, kp(*ks)), ('3_dos', dos, kp(*kd))):
            dd = os.path.join(top, s)
            wfile(os.path.join(dd, 'INCAR'), f'SYSTEM = {name}_{s}\n' + inc)
            wfile(os.path.join(dd, 'KPOINTS'), k)
        write_poscar(os.path.join(top, '1_relax', 'POSCAR'), f'Ba@qHP 50% {name[15:18]}: {desc}',
                     slat, ['C', 'Ba'], [240, 2], frs)
        wfile(os.path.join(top, 'POTCAR_SPEC'), 'C\nBa_sv\n')
        wfile(os.path.join(top, 'run.slurm'), slurm('Ba50_' + name[15:18], """run 1_relax
grep -q "reached required accuracy" 1_relax/OUTCAR || { echo "1_relax not converged: resubmit after cp 1_relax/CONTCAR 1_relax/POSCAR"; exit 1; }
cp 1_relax/CONTCAR 2_scf/POSCAR;  cp 1_relax/CONTCAR 3_dos/POSCAR
run 2_scf
cp 2_scf/CHGCAR 3_dos/;  run 3_dos
rm -f 3_dos/CHGCAR
"""))

if __name__ == '__main__':
    for d in os.listdir(OUT) if os.path.isdir(OUT) else []:
        if d.startswith(('A_', 'B_')): shutil.rmtree(os.path.join(OUT, d))
    part_a(); part_b()
    print('written to', OUT)
