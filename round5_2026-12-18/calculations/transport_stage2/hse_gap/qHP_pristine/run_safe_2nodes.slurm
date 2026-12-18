#!/bin/bash
#SBATCH -N 2
#SBATCH --ntasks=64
#SBATCH --ntasks-per-node=32
#SBATCH --mem=118336M
#SBATCH -J qHP_pristine_5_hse_
#SBATCH -p hfacexclu08
#SBATCH -o %j.out
#SBATCH -e %j.err
set -e

python - <<'CHECK_STAGE2'
from pathlib import Path

CHECK_STAGE2
export OMP_NUM_THREADS=1
export MKL_NUM_THREADS=1
module purge
module load compiler/intel/2021.3.0
module load mpi/intelmpi/2021.3.0
export MKL_DEBUG_CPU_TYPE=5
export MKL_CBWR=AVX2
mpirun -np 64 /public/home/xinyuez2025/vasp6.4.3/vasp.6.4.3/bin/vasp_std > vasp.log 2>&1
