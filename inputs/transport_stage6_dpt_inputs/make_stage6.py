#!/usr/bin/env python3
"""Strain series for deformation-potential relaxation times (DPT).  Run from anywhere:
    python3 inputs/transport_stage6_dpt_inputs/make_stage6.py
Sr@qTP2, Ca@qTP2 (100 %) and Ba@qHP 50 %: eps_0 and +-0.5, +-1.0 % along x and y; per point 1_relax (ions, fixed cell)
and 2_static.  Same settings and strains as rounds 5 and 6, so the results can be compared directly.
"""
import os, shutil, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(f'{HERE}/../..'); CALC = f'{ROOT}/calculations'
R7 = 'round7_2026-12-25/calculations/electronic/A_qTP2_%s_full_filling/1_scf/POSCAR'
SYS = {'Sr_qTP2': (R7 % 'Sr', [60, 1], (4, 4), (8, 8), 2), 'Ca_qTP2': (R7 % 'Ca', [60, 1], (4, 4), (8, 8), 2),
       'Ba_qHP_50pct': ('round5_2026-12-18/calculations/filling_50pct/Ba_qHP_50pct/1_relax/CONTCAR', [120, 1], (4, 3), (8, 6), 4)}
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
IDIPOL = 3                ! OUTCAR then lists the vacuum level on both sides: energy reference of E1
DIPOL = 0.5 0.5 0.5
ALGO = Normal
NELM = 300
ISMEAR = 0
SIGMA = 0.02
EDIFF = 1E-6
LCHARG = .FALSE.
LWAVE = .FALSE.
KPAR = 1
NCORE = 8
"""
STEP = {'1_relax': "IBRION = 2\nPOTIM = 0.3\nISIF = 2                  ! ions relax at the fixed strained cell\nNSW = 200\nEDIFFG = -0.01\n",
        '2_static': "IBRION = -1\nNSW = 0\nLVHAR = .TRUE.\n"}
SLURM = """#!/bin/bash
#SBATCH -J dpt_%s
#SBATCH -N 2
#SBATCH --ntasks-per-node=32
#SBATCH --cpus-per-task=1
#SBATCH --mem=120G
#SBATCH --time=%d-00:00:00
#SBATCH -p hfacexclu08
#SBATCH --exclude=node909
#SBATCH -o %%j.out
#SBATCH -e %%j.err
# all nine strain points one after the other; finished steps are skipped, so a stopped job is simply submitted again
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
run() { ( cd "$1" && cp "$SLURM_SUBMIT_DIR/POTCAR" . && mpirun -np "$SLURM_NTASKS" $VASP > vasp.log 2>&1 ); rm -f "$1/POTCAR"; }
bad=0
for e in eps_0 x_m1.0pct x_m0.5pct x_p0.5pct x_p1.0pct y_m1.0pct y_m0.5pct y_p0.5pct y_p1.0pct; do
  R=$e/1_relax; S=$e/2_static
  if ! relaxed $R; then
    [ -s $R/CONTCAR ] && cp $R/CONTCAR $R/POSCAR      # continue an interrupted relaxation
    run $R
  fi
  relaxed $R || { echo "$e: relaxation not converged, static step skipped"; bad=1; continue; }
  if ! scf_ok $S; then cp $R/CONTCAR $S/POSCAR; run $S; rm -f $S/LOCPOT; fi
  if scf_ok $S; then echo "$e ok: $(grep 'vacuum level on the upper' $S/OUTCAR | tail -1)"; else echo "$e: static step not converged"; bad=1; fi
done
date; exit $bad
"""


def wfile(p, t):
    os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'w').write(t)


for name, (src, natoms, kr, ks, days) in SYS.items():
    top = f'{HERE}/{name}'; shutil.rmtree(top, ignore_errors=True)
    L = open(f'{CALC}/{src}').read().split('\n'); n = [int(x) for x in L[6].split()]; assert n == natoms and L[7].strip()[0] in 'Dd', src
    lat = np.array([[float(x) for x in l.split()] for l in L[2:5]]) * float(L[1]); F = np.array([[float(x) for x in l.split()[:3]] for l in L[8:8 + sum(n)]])
    for tag, ax, e in [('eps_0', 0, 0.)] + [(f'{"xy"[a]}_{"mp"[e > 0]}{abs(e):.1f}pct', a, e) for a in (0, 1) for e in (-1., -.5, .5, 1.)]:
        l2 = lat.copy(); l2[ax] *= 1 + e / 100
        pos = '\n'.join([f'{name} strain {tag}', '1.0'] + ['  %18.12f %18.12f %18.12f' % tuple(v) for v in l2] + L[5:7] + ['Direct']
                        + ['  %.12f  %.12f  %.12f' % tuple(r) for r in F]) + '\n'
        for step, k in (('1_relax', kr), ('2_static', ks)):
            d = f'{top}/{tag}/{step}'; wfile(f'{d}/POSCAR', pos)
            wfile(f'{d}/INCAR', f'SYSTEM = {name}_{tag}_{step}\n' + COMMON + STEP[step]); wfile(f'{d}/KPOINTS', 'Gamma-centred\n0\nGamma\n%d %d 1\n0 0 0\n' % k)
    wfile(f'{top}/POTCAR_SPEC', f'C\n{name[:2]}_sv\n'); wfile(f'{top}/run.slurm', SLURM % (name, days))
print('written to', HERE)
