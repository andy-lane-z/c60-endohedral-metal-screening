#!/bin/bash
#SBATCH -J Ca_50pct_3_dense_dos_boltztrap
#SBATCH -N 2
#SBATCH --ntasks-per-node=32
#SBATCH --cpus-per-task=1
#SBATCH -p hfacexclu08
#SBATCH -o %j.out
#SBATCH -e %j.err
set -euo pipefail
cd "${SLURM_SUBMIT_DIR}"
python3 "../../../../submit_filling_series.py" --before-run 3_dense_dos_boltztrap
module purge
module load compiler/intel/2021.3.0
module load mpi/intelmpi/2021.3.0
export MKL_DEBUG_CPU_TYPE=5
export MKL_CBWR=AVX2
export OMP_NUM_THREADS=1
export MKL_NUM_THREADS=1
mpirun -np "${SLURM_NTASKS}" /public/home/xinyuez2025/vasp6.4.3/vasp.6.4.3/bin/vasp_std > vasp.log 2>&1
