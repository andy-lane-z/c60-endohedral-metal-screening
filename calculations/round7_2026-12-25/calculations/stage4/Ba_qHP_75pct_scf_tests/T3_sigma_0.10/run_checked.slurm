#!/bin/bash
#SBATCH -J s4_Ba75_T3_sigma_0.10
#SBATCH -N 2
#SBATCH --ntasks-per-node=32
#SBATCH --cpus-per-task=1
#SBATCH --mem=96G
#SBATCH --time=1-00:00:00
#SBATCH -p hfacexclu08
#SBATCH -o %j.out
#SBATCH -e %j.err
set -euo pipefail
trap 'rc=$?; echo "FAILED line=$LINENO command=$BASH_COMMAND exit=$rc" >&2; exit "$rc"' ERR
cd "$SLURM_SUBMIT_DIR"
date
hostname
module purge
module load compiler/intel/2021.3.0
module load mpi/intelmpi/2021.3.0
export MKL_DEBUG_CPU_TYPE=5 MKL_CBWR=AVX2
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
command -v mpirun
test -x /public/home/xinyuez2025/vasp6.4.3/vasp.6.4.3/bin/vasp_std
ldd /public/home/xinyuez2025/vasp6.4.3/vasp.6.4.3/bin/vasp_std > vasp_ldd.txt
if grep -q 'not found' vasp_ldd.txt; then cat vasp_ldd.txt; exit 127; fi
mpirun -np "$SLURM_NTASKS" /public/home/xinyuez2025/vasp6.4.3/vasp.6.4.3/bin/vasp_std > vasp.log 2>&1
