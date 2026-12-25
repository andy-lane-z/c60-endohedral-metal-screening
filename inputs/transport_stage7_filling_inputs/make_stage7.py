#!/usr/bin/env python3
"""Partly filled networks as structures of their own: 25, 50 and 75 % of the cages hold a metal.  Run from anywhere:
    python3 inputs/transport_stage7_filling_inputs/make_stage7.py
  qHP   Ca, Ba at 25 and 75 %: 2x1 cell, 4 cages (50 and 100 % were calculated in rounds 3a and 5)
  qTP2  Sr, Ca at 25 and 75 %: 2x2 cell, 4 cages; at 50 %: c(2x2) cell with 2 cages, filled and empty cages alternating
        (Y of the one-cage cell, where the band edges of full qTP2 lie, folds to (1/2,1/2): only even meshes contain it)
Steps: 1_relax (ions, a, b) -> 2_scf -> 3_dense_dos_boltztrap; 50 % also 4_hse_gap (too expensive for 240 C).
ALGO = Normal (density mixing) diverged in all 2x1 cells at 25/75 %; ALGO = All, TIME = 0.2 converged in the 50 % cells
of the same size (round 7, B group), so it is used for every self-consistent step here.
"""
import os, shutil
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(f'{HERE}/../..'); CALC = f'{ROOT}/calculations'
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
KPAR = 1
NCORE = 8
"""
ALL = 'ALGO = All                ! direct minimisation: density mixing diverged at 25 and 75 %\nTIME = 0.2\n'
STATIC = 'IBRION = -1\nNSW = 0\nLWAVE = .FALSE.\n'
RELAX = ALL + """NELM = 200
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
LWAVE = .FALSE.
"""
SCF = ALL + 'NELM = 200\nISMEAR = 0\nSIGMA = 0.02\nEDIFF = 1E-6\nLORBIT = 11               ! charge per atom, summed per cage later\nLCHARG = .TRUE.\n' + STATIC
DENSE = 'ALGO = Normal\nNELM = 300\nICHARG = 11               ! CHGCAR from 2_scf\nISMEAR = -5\nNEDOS = 4001\nEDIFF = 1E-6\nLORBIT = 11\nNBANDS = %d\nLCHARG = .FALSE.\n' + STATIC
HSE = """ALGO = All
TIME = 0.4
NELM = 300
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
LCHARG = .FALSE.
""" + STATIC
SLURM = """#!/bin/bash
#SBATCH -J fill_%(name)s
#SBATCH -N 2
#SBATCH --ntasks-per-node=32
#SBATCH --cpus-per-task=1
#SBATCH --mem=120G
#SBATCH --time=4-00:00:00
#SBATCH -p hfacexclu08
#SBATCH --exclude=node909
#SBATCH -o %%j.out
#SBATCH -e %%j.err
# finished steps are skipped, so a stopped job is simply submitted again
set -uo pipefail
cd "$SLURM_SUBMIT_DIR"; date; scontrol show hostnames "$SLURM_JOB_NODELIST"
module purge
module load compiler/intel/2021.3.0
module load mpi/intelmpi/2021.3.0
export MKL_DEBUG_CPU_TYPE=5 MKL_CBWR=AVX2
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
VASP=/public/home/xinyuez2025/vasp6.4.3/vasp.6.4.3/bin/vasp_std
[ -s POTCAR ] || { echo "POTCAR missing: build it from POTCAR_SPEC in this folder"; exit 1; }
relaxed() { grep -q "reached required accuracy" "$1/OUTCAR" 2>/dev/null && grep -q "General timing" "$1/OUTCAR"; }
scf_ok() { grep -q "aborting loop because EDIFF is reached" "$1/OUTCAR" 2>/dev/null && grep -q "General timing" "$1/OUTCAR"; }
blown_up() {   # past electronic step 25 with an energy far outside the physical range (%(e0)d eV expected)
  awk -v e0=%(e0)d '$1 ~ /:$/ && $2 ~ /^[0-9]+$/ {n = $2; e = $3} END {exit !(n > 25 && (e > 0 || e < 3 * e0))}' "$1/OSZICAR" 2>/dev/null; }
run() {        # stops VASP when the electronic steps diverge, instead of using up the time limit
  rm -f "$1/OSZICAR"
  ( cd "$1" && cp "$SLURM_SUBMIT_DIR/POTCAR" . && exec mpirun -np "$SLURM_NTASKS" $VASP > vasp.log 2>&1 ) & local pid=$!
  while kill -0 $pid 2>/dev/null; do
    sleep "${POLL:-30}"
    if blown_up "$1"; then echo "$1: electronic steps diverge, stopped"; kill $pid; wait $pid 2>/dev/null; rm -f "$1/POTCAR"; return 2; fi
  done
  wait $pid; rm -f "$1/POTCAR"; }

R=1_relax
for try in 1 2 3 4 5; do                       # round 7: ALGO = All can stop late in a relaxation (EDWAV); a restart continues
  relaxed $R && break
  [ $try = 5 ] && { echo "relaxation not finished after 4 runs: stop, send the results"; exit 1; }
  if [ -s $R/OUTCAR ]; then
    k=$(ls -d $R/run_* 2>/dev/null | wc -l); mkdir $R/run_$((k + 1)); steps=$(grep -c "F=" $R/OSZICAR 2>/dev/null)
    for f in OUTCAR OSZICAR vasp.log POSCAR; do [ -e $R/$f ] && mv $R/$f $R/run_$((k + 1))/; done
    if [ "${steps:-0}" -gt 0 ] && [ -s $R/CONTCAR ]; then cp $R/CONTCAR $R/POSCAR; else cp $R/run_$((k + 1))/POSCAR $R/POSCAR; fi
  fi
  echo "1_relax, run $try"; run $R
  relaxed $R || [ "$(grep -c "F=" $R/OSZICAR 2>/dev/null)" -gt 0 ] || { echo "not even one ionic step finished: stop, send the results"; exit 1; }
done
echo "relaxed: $(tail -1 $R/OSZICAR)"
S=2_scf
if ! scf_ok $S || { [ ! -s $S/CHGCAR ] && ! scf_ok 3_dense_dos_boltztrap; }; then
  cp $R/CONTCAR $S/POSCAR; run $S; scf_ok $S || { echo "2_scf not converged: stop, send the results"; exit 1; }
fi
grep "energy  without" $S/OUTCAR | tail -1
D=3_dense_dos_boltztrap
if ! scf_ok $D; then cp $R/CONTCAR $D/POSCAR; cp $S/CHGCAR $D/; run $D; rm -f $D/CHGCAR; scf_ok $D || { echo "3_dense not converged"; exit 1; }; fi
rm -f $S/CHGCAR $S/CHG
if [ -d 4_hse_gap ] && ! scf_ok 4_hse_gap; then
  cp $R/CONTCAR 4_hse_gap/POSCAR; [ -s $R/WAVECAR ] && cp $R/WAVECAR 4_hse_gap/
  run 4_hse_gap; rm -f 4_hse_gap/WAVECAR; scf_ok 4_hse_gap || { echo "4_hse_gap not converged"; exit 1; }
fi
rm -f $R/WAVECAR; date; echo "all steps finished"
"""


def read(p):
    L = open(p).read().split('\n'); lat = np.array([[float(x) for x in l.split()] for l in L[2:5]]) * float(L[1])
    n = [int(x) for x in L[6].split()]; i = 8 if L[7].strip()[0] in 'Dd' else 9
    return lat, L[5].split(), n, np.array([[float(x) for x in l.split()[:3]] for l in L[i:i + sum(n)]])


def bonds(lat, F, cut=1.75):
    d = F[:, None] - F[None]; d -= np.round(d); r = np.linalg.norm(d @ lat, axis=2); return int(((r < cut) & (r > .1)).sum() // 2)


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


def wfile(p, t):
    os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'w').write(t)


JOBS = {}
for m in ('Ba', 'Ca'):
    for pct, k in ((25, 1), (75, 3)):        # start structures of rounds 5 and 6 (bond counts were checked there)
        lat, el, n, F = read(f'{CALC}/round6_2026-12-21/calculations/partial_filling_rerun/{pct}pct/{m}_qHP_{pct}pct/1_relax/POSCAR')
        assert el == ['C', m] and n == [240, k]
        JOBS[f'{m}_qHP_{pct}pct'] = (m, lat, F, k, f'{k} {m} in 4 cages (2x1 cell)', ((2, 3), (4, 6), (8, 9)))
lat0 = read(f'{CALC}/round4_2026-12-14/calculations/transport_stage1/qTP2_pristine/1_scf/POSCAR')[0]
for m in ('Sr', 'Ca'):
    lat1, el, n, F = read(f'{CALC}/round7_2026-12-25/calculations/electronic/A_qTP2_{m}_full_filling/1_scf/POSCAR'); assert el == ['C', m] and n == [60, 1]
    for pct, S, keep, km in ((25, np.diag([2, 2, 1]), [(0, 0)], ((2, 2), (4, 4), (8, 8))), (50, [[1, 1, 0], [-1, 1, 0], [0, 0, 1]], [(0, 0)], ((4, 4), (6, 6), (12, 12))),
                         (75, np.diag([2, 2, 1]), [(0, 0), (1, 0), (0, 1)], ((2, 2), (4, 4), (8, 8)))):
        lat = lat0 + (lat1 - lat0) * pct / 100            # start lattice between metal-free and full; relaxed in 1_relax
        L, C, M = supercell(lat, F[:60], F[60:], S, keep)
        JOBS[f'{m}_qTP2_{pct}pct'] = (m, L, np.vstack([C, M]), len(keep), f'{len(keep)} {m} in {len(C) // 60} cages', km)

for d in os.listdir(HERE):
    if os.path.isdir(f'{HERE}/{d}'): shutil.rmtree(f'{HERE}/{d}')
for name, (m, lat, F, k, what, meshes) in JOBS.items():
    nC = len(F) - k; assert bonds(lat, F[:nC]) == 94 * nC // 60, name
    pos = f'{name}: {what}\n1.0\n' + ''.join('  %18.12f %18.12f %18.12f\n' % tuple(v) for v in lat) + f'  C  {m}\n  {nC}  {k}\nDirect\n' + ''.join('  %.12f  %.12f  %.12f\n' % tuple(r % 1) for r in F)
    steps = [('1_relax', RELAX, meshes[0]), ('2_scf', SCF, meshes[1]), ('3_dense_dos_boltztrap', DENSE % (672 if nC == 240 else 336), meshes[2])]
    if nC == 120:                             # the relaxation has the HSE mesh: its orbitals start 4_hse_gap
        steps[0] = ('1_relax', RELAX.replace('LWAVE = .FALSE.', 'LWAVE = .TRUE.'), meshes[0]); steps.append(('4_hse_gap', HSE, meshes[0]))
    for s, inc, km in steps:
        wfile(f'{HERE}/{name}/{s}/INCAR', f'SYSTEM = {name}_{s}\n' + COMMON + inc); wfile(f'{HERE}/{name}/{s}/POSCAR', pos)
        wfile(f'{HERE}/{name}/{s}/KPOINTS', 'Gamma-centred\n0\nGamma\n%d %d 1\n0 0 0\n' % km)
    wfile(f'{HERE}/{name}/POTCAR_SPEC', f'C\n{m}_sv\n')
    wfile(f'{HERE}/{name}/run.slurm', SLURM % dict(name=name, e0=-round(8.97 * nC)))
print(len(JOBS), 'structures written to', HERE)
