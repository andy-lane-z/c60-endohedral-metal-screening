#!/bin/bash
#SBATCH -J s3_bands_50pct_Ca_qHP_50pct
#SBATCH -N 2
#SBATCH --ntasks-per-node=32
#SBATCH --cpus-per-task=1
#SBATCH -p hfacexclu08
#SBATCH -o %j.out
#SBATCH -e %j.err
set -euo pipefail
cd "$SLURM_SUBMIT_DIR"
python3 /public/home/xinyuez2025/C60/transport_stage3_checked_20261218/stage3_driver.py --before-run /public/home/xinyuez2025/C60/transport_stage3_checked_20261218/transport_stage3_inputs/bands_50pct/Ca_qHP_50pct
module purge
module load compiler/intel/2021.3.0
module load mpi/intelmpi/2021.3.0
export MKL_DEBUG_CPU_TYPE=5 MKL_CBWR=AVX2
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
cp INCAR.scf INCAR
cp KPOINTS.scf KPOINTS
mpirun -np "$SLURM_NTASKS" /public/home/xinyuez2025/vasp6.4.3/vasp.6.4.3/bin/vasp_std > vasp.log 2>&1
python3 /public/home/xinyuez2025/C60/transport_stage3_checked_20261218/stage3_driver.py --check-scf /public/home/xinyuez2025/C60/transport_stage3_checked_20261218/transport_stage3_inputs/bands_50pct/Ca_qHP_50pct
mkdir -p scf
cp POSCAR POTCAR_SPEC INCAR KPOINTS OUTCAR OSZICAR EIGENVAL vasprun.xml vasp.log scf/
cp INCAR.band INCAR
cp KPOINTS.band KPOINTS
mpirun -np "$SLURM_NTASKS" /public/home/xinyuez2025/vasp6.4.3/vasp.6.4.3/bin/vasp_std > vasp.log 2>&1
