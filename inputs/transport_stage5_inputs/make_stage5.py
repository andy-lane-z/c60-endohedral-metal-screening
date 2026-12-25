#!/usr/bin/env python3
"""Generate the stage-5 inputs from the round-7 results.  Run from anywhere:
    python3 inputs/transport_stage5_inputs/make_stage5.py
1_Ba50_*      Ba@qHP 50 %, two arrangements: single point + DOS at the last relaxed geometry (no further relaxation)
2_hessian_*   M@qTP2 (Ca, Sr, Ba): finite displacements of the metal only (same recipe as transport stage 1)
"""
import os, shutil
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(f'{HERE}/../..')
R7 = f'{ROOT}/calculations/round7_2026-12-25/calculations/electronic'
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
"""
SCF = """LORBIT = 11
%s
ISMEAR = 0
SIGMA = 0.02
EDIFF = 1E-6
IBRION = -1
NSW = 0
LCHARG = .TRUE.
LWAVE = .FALSE.
KPAR = 1
NCORE = 8
"""
NORMAL = "ALGO = Normal             ! as in the round-5 ordered reference; ALGO = All stopped with EDWAV in round 7\nNELM = 150"
ALL = "ALGO = All                ! fallback: from random wavefunctions this converged at ionic step 1 in round 7\nTIME = 0.2\nNELM = 200"
DOS = """LORBIT = 11
ALGO = Normal
NELM = 300
ICHARG = 11               ! CHGCAR from the converged SCF
ISMEAR = -5
NEDOS = 4001
EDIFF = 1E-6
IBRION = -1
NSW = 0
NBANDS = 672
LCHARG = .FALSE.
LWAVE = .FALSE.
KPAR = 1
NCORE = 8
"""
HESS = """NCORE = 4
KPAR = 4
ALGO = Normal
NELM = 300
ISMEAR = 0
SIGMA = 0.05
EDIFF = 1E-7
IBRION = 5                ! finite differences, metal atom only (cage frozen)
NFREE = 2
POTIM = 0.02
NSW = 1
LCHARG = .FALSE.
LWAVE = .FALSE.
"""
kp = lambda a, b: f'Gamma-centred\n0\nGamma\n{a} {b} 1\n0 0 0\n'


def slurm(job, days, body):
    return f"""#!/bin/bash
#SBATCH -J {job}
#SBATCH -N 2
#SBATCH --ntasks-per-node=32
#SBATCH --cpus-per-task=1
#SBATCH --mem=120G
#SBATCH --time={days}-00:00:00
#SBATCH -p hfacexclu08
#SBATCH --exclude=node909
#SBATCH -o %j.out
#SBATCH -e %j.err
# node909: Intel MPI stopped there with "intel_transport.c: llc_id >= 0" in all three T1/T2/T3 jobs of round 7
set -uo pipefail
cd "$SLURM_SUBMIT_DIR"; date; scontrol show hostnames "$SLURM_JOB_NODELIST"
module purge
module load compiler/intel/2021.3.0
module load mpi/intelmpi/2021.3.0
export MKL_DEBUG_CPU_TYPE=5 MKL_CBWR=AVX2
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
VASP={VASP}
[ -s POTCAR ] || {{ echo "POTCAR missing: build it from POTCAR_SPEC in this folder"; exit 1; }}
run() {{ ( cd "$1" && cp ../POTCAR . && mpirun -np "$SLURM_NTASKS" $VASP > vasp.log 2>&1 ); }}
scf_ok() {{ grep -q "aborting loop because EDIFF is reached" "$1/OUTCAR" 2>/dev/null && grep -q "General timing" "$1/OUTCAR"; }}
{body}"""


def wfile(p, t):
    os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'w').write(t)


def poscar(p):
    L = open(p).read().split('\n'); n = [int(x) for x in L[6].split()]
    assert L[7].strip()[0] in 'Dd', p
    return L, n, np.array([[float(x) for x in l.split()[:3]] for l in L[8:8 + sum(n)]])


for top in os.listdir(HERE):
    if top.startswith(('1_Ba50', '2_hessian')): shutil.rmtree(f'{HERE}/{top}')

for name, src, k_scf, k_dos in (('1_Ba50_zigzag_2x1', 'B_Ba_qHP_50pct_2x1_zigzag_chains', (4, 6), (8, 9)),
                                ('1_Ba50_double_rows_1x2', 'B_Ba_qHP_50pct_1x2_double_rows', (8, 3), (16, 5))):
    top = f'{HERE}/{name}'; L, n, fr = poscar(f'{R7}/{src}/1_relax/CONTCAR'); assert n == [240, 2]
    pos = '\n'.join([f'{name}: last completed ionic step of round 7 1_relax'] + L[1:8 + sum(n)]) + '\n'
    for step, inc, k in (('1_scf', SCF % NORMAL, k_scf), ('1b_scf_algo_all', SCF % ALL, k_scf), ('2_dos', DOS, k_dos)):
        wfile(f'{top}/{step}/INCAR', f'SYSTEM = {name}_{step}\n' + COMMON + inc)
        wfile(f'{top}/{step}/KPOINTS', kp(*k)); wfile(f'{top}/{step}/POSCAR', pos)
    wfile(f'{top}/POTCAR_SPEC', 'C\nBa_sv\n')
    wfile(f'{top}/run.slurm', slurm('Ba50_' + name.split('_')[-1], 3, """S=1_scf
run $S
if ! scf_ok $S; then
  echo "1_scf (ALGO = Normal) not converged, trying ALGO = All"; S=1b_scf_algo_all; run $S
  scf_ok $S || { echo "both SCF routes failed: stop, keep the logs"; exit 1; }
fi
echo "SCF used: $S"; grep "energy  without" $S/OUTCAR | tail -1
cp $S/CHGCAR 2_dos/ && run 2_dos; rc=$?
rm -f 2_dos/CHGCAR; date; exit $rc
"""))

for M in ('Ca', 'Sr', 'Ba'):
    top = f'{HERE}/2_hessian_{M}_qTP2'; L, n, fr = poscar(f'{R7}/A_qTP2_{M}_full_filling/1_scf/POSCAR'); assert n == [60, 1]
    body = [f'{M}@qTP2 100% metal Hessian (round3a geometry)'] + L[1:7] + ['Selective dynamics', 'Direct']
    body += ['  %.12f  %.12f  %.12f   %s' % (*r, 'F F F' if i < 60 else 'T T T') for i, r in enumerate(fr)]
    wfile(f'{top}/vasp/POSCAR', '\n'.join(body) + '\n')
    wfile(f'{top}/vasp/INCAR', f'SYSTEM = {M}_qTP2_metal_hessian\n' + COMMON + HESS); wfile(f'{top}/vasp/KPOINTS', kp(4, 4))
    wfile(f'{top}/POTCAR_SPEC', f'C\n{M}_sv\n')
    wfile(f'{top}/run.slurm', slurm(f'{M}qTP2_hess', 1, 'run vasp; rc=$?\ngrep "f  =\\|f/i=" vasp/OUTCAR\ndate; exit $rc\n'))
print('written to', HERE)
