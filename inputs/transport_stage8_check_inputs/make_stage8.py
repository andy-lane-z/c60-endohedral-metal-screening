#!/usr/bin/env python3
"""Two check calculations the paper needs.  Run from anywhere:
    python3 inputs/transport_stage8_check_inputs/make_stage8.py
A. Sr_qHP_50pct: Sr in every second cage, recipe and settings of Ca and Ba at 50 % (rounds 5 to 7).  The cell filled as
   in J. Phys. Chem. C 2026, 130, 7900 (SIESTA, single-zeta basis), where this network is a metal.
   1_relax -> 2_scf -> 3_bands -> 4_dense_dos_boltztrap -> 5_hse_gap (starts from the orbitals of 1_relax, same mesh)
B. Na_qHP_antiparallel, _nonmagnetic, _parallel: is Na@qHP, half filled and a metal in PBE, an insulator with one
   localised spin per cage?  Three states at the relaxed PBE geometry, atoms sorted by cage (C 1-60 = cage A).
   HSE06 needs orbitals that already have the wanted spins: *_start keeps the density of free atoms with +-0.25 uB per
   carbon atom (ICHARG = 12), run.slurm checks the moment of both cages and only then starts the HSE06 step.
   Mesh 3x2x1: with the PBE bands the energy of the half-filled pair is 1.2 meV per cell from the 8x6x1 value
   (2x2x1: -27.5 meV) at a third of the cost of 4x3x1.
A step that does not converge is repeated once with INCAR.second (another ALGO, nothing else differs).
"""
import os, shutil
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(f'{HERE}/../..'); INP = f'{ROOT}/inputs'
COMMON = """PREC = Accurate
ENCUT = 520
GGA = PE
IVDW = 12                 ! DFT-D3(BJ), same Hamiltonian as every earlier run
LASPH = .TRUE.
LREAL = .FALSE.
ADDGRID = .TRUE.
ISYM = 0
LDIPOL = .TRUE.
IDIPOL = 3
DIPOL = 0.5 0.5 0.5
KPAR = 1
NCORE = 8
LORBIT = 11
"""
NORMAL, ALL02 = 'ALGO = Normal\n', 'ALGO = All\nTIME = 0.2\n'          # ALL02 converged where density mixing diverged (round 7)
ALL04, DAMPED = 'ALGO = All\nTIME = 0.4\n', 'ALGO = Damped\nTIME = 0.4\n'  # hybrid functional: gapped states | metals (VASP wiki, IALGO)
STATIC = 'IBRION = -1\nNSW = 0\n'
RELAX = """NELM = 300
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
LWAVE = .TRUE.            ! first orbitals of 5_hse_gap
"""
SCF = 'NELM = 300\nISMEAR = 0\nSIGMA = 0.02\nEDIFF = 1E-6\n' + STATIC
FIXED = 'ICHARG = 11               ! CHGCAR from 2_scf\nNBANDS = 336\nLCHARG = .FALSE.\nLWAVE = .FALSE.\n'
HSE = """LHFCALC = .TRUE.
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
PATH = """G-X-U-Y-G (rectangular 2D cell, a along x, b along y)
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
HEAD = """#!/bin/bash
#SBATCH -J %(job)s
#SBATCH -N 2
#SBATCH --ntasks-per-node=32
#SBATCH --cpus-per-task=1
#SBATCH --mem=180G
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
ended() { grep -aq "General timing" "$1/OUTCAR" 2>/dev/null; }
scf_ok() { ended "$1" && grep -aq "aborting loop because EDIFF is reached" "$1/OUTCAR"; }
blown_up() {   # past electronic step 25 with an energy far outside the physical range (-1076 eV expected)
  awk '$1 ~ /:$/ && $2 ~ /^[0-9]+$/ {n = $2; e = $3} END {exit !(n > 25 && (e > 0 || e < -3228))}' "$1/OSZICAR" 2>/dev/null; }
run() {        # one VASP run in folder $1; returns 2 when the electronic steps diverged and VASP was asked to stop (STOPCAR)
  rm -f "$1/OSZICAR" "$1/OUTCAR" "$1/STOPCAR"
  ( cd "$1" && cp "$SLURM_SUBMIT_DIR/POTCAR" . && exec mpirun -np "$SLURM_NTASKS" $VASP > vasp.log 2>&1 ) & local pid=$! bad=0 t0=0
  while kill -0 $pid 2>/dev/null; do
    sleep "${POLL:-30}"
    if [ $bad = 0 ] && blown_up "$1"; then
      bad=2; t0=$SECONDS; echo "LABORT = .TRUE." > "$1/STOPCAR"; echo "$1: electronic steps diverge, stopping VASP"
    elif [ $bad = 2 ] && [ $((SECONDS - t0)) -gt "${PATIENCE:-14400}" ]; then      # an HSE06 step takes about 1 h
      second "$1" 2; echo "$1: VASP does not stop, ending the job; submit this task again"; kill $pid; rm -f "$1/POTCAR"; exit 1
    fi
  done
  wait $pid; rm -f "$1/POTCAR" "$1/STOPCAR"; [ $bad = 0 ] || rm -f "$1/WAVECAR" "$1/CHGCAR"; return $bad; }
second() {     # $2 = result of run.  Change to INCAR.second when the electronic steps failed; not when VASP was stopped from outside
  [ "$2" = 2 ] || ended "$1" || grep -aqE "EDDDAV|EDWAV|EDDIAG|ZHEGV|ZPOTRF|BRMIX" "$1/vasp.log" 2>/dev/null || { OUTSIDE=1; return 1; }
  [ -s "$1/INCAR.second" ] || return 1
  mkdir -p "$1/first_try"; for f in INCAR OUTCAR OSZICAR vasp.log; do [ -e "$1/$f" ] && mv "$1/$f" "$1/first_try/"; done
  mv "$1/INCAR.second" "$1/INCAR"; echo "$1: not converged, second try with $(grep -m1 ALGO "$1/INCAR")"; }
seed() { [ -s "$1/WAVECAR" ] || { [ -n "$2" ] && [ -s "$2/WAVECAR" ] && cp "$2/WAVECAR" "$1/"; }; }
go() {         # run static step $1 until it is converged, at most two tries; $2 = step whose WAVECAR it starts from
  local rc; OUTSIDE=""; scf_ok "$1" && return 0
  echo "$1: start $(date '+%%F %%T')"; seed "$1" "${2:-}"; run "$1"; rc=$?; scf_ok "$1" && return 0
  second "$1" $rc || return 1
  seed "$1" "${2:-}"; run "$1"; scf_ok "$1"; }
stop() {
  if [ -n "${OUTSIDE:-}" ]; then echo "$1: VASP was stopped from outside or did not start (node, MPI, memory), see vasp.log; submit this task again"
  else echo "$1: stop, send the results"; fi; exit 1; }
"""
SR = HEAD + """
R=1_relax
relaxed() { ended $R && grep -aq "reached required accuracy" $R/OUTCAR; }
ionic() { grep -c "F=" $R/OSZICAR 2>/dev/null; }
OUTSIDE=""
for try in 1 2 3 4 5 6; do
  relaxed && break
  [ $try = 6 ] && stop "relaxation not finished after 5 runs"
  if [ -s $R/OUTCAR ]; then                    # go on from the last structure of the run before
    k=$(ls -d $R/run_* 2>/dev/null | wc -l); mkdir $R/run_$((k + 1)); steps=$(ionic)
    for f in OUTCAR OSZICAR vasp.log POSCAR; do [ -e $R/$f ] && mv $R/$f $R/run_$((k + 1))/; done
    if [ "${steps:-0}" -gt 0 ] && [ -s $R/CONTCAR ]; then cp $R/CONTCAR $R/POSCAR; else cp $R/run_$((k + 1))/POSCAR $R/POSCAR; fi
  fi
  echo "$R, run $try: start $(date '+%%F %%T')"; run $R; rc=$?
  relaxed && break
  steps=$(ionic)                               # diverged, or not even one ionic step: the other ALGO, same start structure
  if [ $rc = 2 ] || [ "${steps:-0}" = 0 ]; then second $R $rc || stop "$R not converged"; fi
done
echo "relaxed: $(tail -1 $R/OSZICAR)"
S=2_scf; B=3_bands; D=4_dense_dos_boltztrap; H=5_hse_gap
if ! scf_ok $S || { [ ! -s $S/CHGCAR ] && ! { scf_ok $B && scf_ok $D; }; }; then
  rm -f $S/OUTCAR; cp $R/CONTCAR $S/POSCAR; go $S || stop "$S not converged"
fi
grep -a "energy  without" $S/OUTCAR | tail -1
for T in $B $D; do
  scf_ok $T && continue
  cp $R/CONTCAR $T/POSCAR; cp $S/CHGCAR $T/; go $T || stop "$T not converged"; rm -f $T/CHGCAR
done
rm -f $S/CHGCAR $S/CHG
if ! scf_ok $H; then
  cp $R/CONTCAR $H/POSCAR; go $H $R || stop "$H not converged"
fi
rm -f $R/WAVECAR $H/WAVECAR; date; echo "all steps finished"
"""
NA = HEAD + """
moments() {    # spin moment of cage A (C 1-60) and cage B (C 61-120) in uB, from the last table in OUTCAR (atomic spheres only)
  awk '/magnetization \\(x\\)/ {a = b = 0; t = 1} t && $1 ~ /^[0-9]+$/ {if ($1 <= 60) a += $NF; else if ($1 <= 120) b += $NF}
       t && /^tot/ {t = 0; A = a; B = b} END {printf "%%.2f %%.2f\\n", A, B}' "$1/OUTCAR"; }
P=%(pbe)s; S=%(start)s; H=%(hse)s; SIGNS="%(signs)s"
rc=0
if [ -n "$P" ]; then
  if go $P; then echo "$P: $(tail -1 $P/OSZICAR); moment of cage A and B: $(moments $P)"; else echo "$P not converged; $H does not need it, going on"; rc=1; fi
fi
if ! scf_ok $H; then
  { scf_ok $S && [ -s $S/WAVECAR ]; } || { rm -f $S/OUTCAR; go $S; } || stop "$S not converged"
  OUTSIDE=""
  if [ -n "$SIGNS" ]; then
    m=$(moments $S); echo "$S: moment of cage A and B: $m uB (one electron gives about 0.5 inside the atomic spheres)"
    echo "$m $SIGNS" | awk '{exit !($1 * $3 > 0.3 && $2 * $4 > 0.3)}' || stop "$S: the cages do not have the wanted moments, $H would be useless"
  fi
  go $H $S || stop "$H not converged"
fi
echo "$H: $(tail -1 $H/OSZICAR)"; [ -n "$SIGNS" ] && echo "$H: moment of cage A and B: $(moments $H) uB"
rm -f $S/WAVECAR $H/WAVECAR; date; if [ $rc = 0 ]; then echo "all steps finished"; else echo "all steps but $P finished"; fi; exit $rc
"""


def read(p):
    L = open(p).read().split('\n'); lat = np.array([[float(x) for x in l.split()] for l in L[2:5]]) * float(L[1])
    n = [int(x) for x in L[6].split()]; assert L[7].strip()[0] in 'Dd'
    return lat, L[5].split(), n, np.array([[float(x) for x in l.split()[:3]] for l in L[8:8 + sum(n)]])


def dist(lat, A, B):
    d = A[:, None] - B[None]; return np.linalg.norm((d - np.round(d)) @ lat, axis=2)


def bonds(lat, F, cut=1.75):
    r = dist(lat, F, F); return int(((r < cut) & (r > .1)).sum() // 2)


def poscar(title, lat, el, n, F):
    return f'{title}\n1.0\n' + ''.join('  %18.12f %18.12f %18.12f\n' % tuple(v) for v in lat) + '  ' + '  '.join(el) + '\n  ' + '  '.join(map(str, n)) + \
        '\nDirect\n' + ''.join('  %.12f  %.12f  %.12f\n' % tuple(r % 1) for r in F)


def job(name, spec, pos, slurm, steps):
    """steps: (folder, INCAR before ALGO, first ALGO, second ALGO or None, mesh or text of KPOINTS)"""
    top = f'{HERE}/{name}'; shutil.rmtree(top, ignore_errors=True)
    for s, inc, first, other, k in steps:
        os.makedirs(f'{top}/{s}')
        w = lambda f, t: open(f'{top}/{s}/{f}', 'w').write(t)
        w('POSCAR', pos); w('KPOINTS', k if isinstance(k, str) else 'Gamma-centred\n0\nGamma\n%d %d 1\n0 0 0\n' % k)
        w('INCAR', f'SYSTEM = {name}_{s}\n' + COMMON + first + inc)
        if other: w('INCAR.second', f'SYSTEM = {name}_{s}\n' + COMMON + other + inc)
    open(f'{top}/POTCAR_SPEC', 'w').write('\n'.join(spec) + '\n'); open(f'{top}/steps.txt', 'w').write('\n'.join(s[0] for s in steps) + '\n')
    open(f'{top}/run.slurm', 'w').write(slurm)


# A. Sr in cage A of the relaxed fully filled network, as inputs/transport_stage2_inputs/make_partial_filling.py did for Ca and Ba
lat, el, n, F = read(f'{INP}/transport_stage1_inputs/Sr_qHP/1_scf/POSCAR'); assert el == ['C', 'Sr'] and n == [120, 2] and bonds(lat, F[:120]) == 188
name, no = 'Sr_qHP_50pct', 'ISPIN = 1                 ! Ca/Sr/Ba networks relaxed to 0 uB\n'
job(name, ('C', 'Sr_sv'), poscar(f'{name}: Sr in cage A of the primitive cell', lat, ['C', 'Sr'], [120, 1], F[:121]), SR % dict(job='Sr50_qHP'), [
    ('1_relax', no + RELAX, NORMAL, ALL02, (4, 3)),
    ('2_scf', no + SCF + 'LCHARG = .TRUE.\nLWAVE = .FALSE.\n', NORMAL, ALL02, (8, 6)),
    ('3_bands', no + SCF + FIXED, NORMAL, None, PATH),
    ('4_dense_dos_boltztrap', no + SCF.replace('ISMEAR = 0\nSIGMA = 0.02', 'ISMEAR = -5\nNEDOS = 4001') + FIXED, NORMAL, None, (16, 9)),
    ('5_hse_gap', no + 'NELM = 60\n' + HSE + 'LWAVE = .TRUE.            ! a second try goes on from here; deleted at the end\n', ALL04, DAMPED, (4, 3))])

# B. Na@qHP: atoms sorted by cage, cage = nearest Na
lat, el, n, F = read(f'{ROOT}/calculations/round4_2026-12-14/calculations/transport_stage1/Na_qHP/1_scf/POSCAR'); assert el == ['C', 'Na'] and n == [120, 2]
C, M = F[:120], F[120:]; own = dist(lat, C, M).argmin(1); assert (own == 0).sum() == (own == 1).sum() == 60 and bonds(lat, C) == 188
C = np.vstack([C[own == 0], C[own == 1]])
for k in (0, 1):                                      # each half is one closed cage: 60 atoms within 3.4 to 4.0 A of its own Na
    r = dist(lat, C[60 * k:60 * k + 60], M); assert r[:, k].max() < 4.0 < 5.0 < r[:, 1 - k].min()
KEEP = 'LCHARG = .FALSE.\nLWAVE = .TRUE.\nNBANDS = 304\n'
for state, mag, signs in (('antiparallel', '60*0.25 60*-0.25 2*0.0', '1 -1'), ('nonmagnetic', None, ''), ('parallel', '120*0.25 2*0.0', '1 1')):
    name = f'Na_qHP_{state}'; spin = f'ISPIN = 2\n# C 1-60 cage A, C 61-120 cage B, 2 Na\nMAGMOM = {mag}\n' if mag else 'ISPIN = 1\n'
    i = 2 if state == 'antiparallel' else 1; S, H = f'{i}_start', f'{i + 1}_hse'; steps = []
    if i == 2: steps.append(('1_pbe', spin + SCF + KEEP.replace('.TRUE.', '.FALSE.'), NORMAL, ALL02, (8, 6)))   # compare with 1_scf of Na_qHP (ISPIN = 1)
    if mag: steps.append((S, spin + 'ICHARG = 12               ! density and spins of free atoms, kept fixed\n' + SCF + KEEP, NORMAL, None, (3, 2)))
    else: steps.append((S, spin + SCF + KEEP, NORMAL, ALL02, (3, 2)))
    first, other = (ALL04, DAMPED) if mag else (DAMPED, ALL04)
    steps.append((H, spin + 'ISTART = 1                ! orbitals of the start step\n' + f'NELM = {60 if mag else 120}\n' + HSE + KEEP.replace('LCHARG = .FALSE.\n', ''), first, other, (3, 2)))
    job(name, ('C', 'Na'), poscar(f'{name}: C 1-60 cage A, C 61-120 cage B, Na in A, Na in B', lat, ['C', 'Na'], [120, 2], np.vstack([C, M])),
        NA % dict(job=f'Na_{state[:4]}', pbe='1_pbe' if i == 2 else '""', start=S, hse=H, signs=signs), steps)
print('4 folders written to', HERE)
