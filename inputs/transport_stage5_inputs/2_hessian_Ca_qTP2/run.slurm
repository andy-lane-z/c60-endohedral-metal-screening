#!/bin/bash
#SBATCH -J CaqTP2_hess
#SBATCH -N 2
#SBATCH --ntasks-per-node=32
#SBATCH --cpus-per-task=1
#SBATCH --mem=120G
#SBATCH --time=1-00:00:00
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
VASP=/public/home/xinyuez2025/vasp6.4.3/vasp.6.4.3/bin/vasp_std
[ -s POTCAR ] || { echo "POTCAR missing: build it from POTCAR_SPEC in this folder"; exit 1; }
run() { ( cd "$1" && cp ../POTCAR . && mpirun -np "$SLURM_NTASKS" $VASP > vasp.log 2>&1 ); }
scf_ok() { grep -q "aborting loop because EDIFF is reached" "$1/OUTCAR" 2>/dev/null && grep -q "General timing" "$1/OUTCAR"; }
run vasp; rc=$?
grep "f  =\|f/i=" vasp/OUTCAR
date; exit $rc
