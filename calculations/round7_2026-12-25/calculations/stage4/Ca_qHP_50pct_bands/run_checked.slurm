#!/bin/bash
#SBATCH -J s4_Ca50_bands
#SBATCH -N 2
#SBATCH --ntasks-per-node=32
#SBATCH --cpus-per-task=1
#SBATCH --mem=180G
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
cp INCAR.scf INCAR
cp KPOINTS.scf KPOINTS
mpirun -np "$SLURM_NTASKS" /public/home/xinyuez2025/vasp6.4.3/vasp.6.4.3/bin/vasp_std > vasp.log 2>&1
/public/home/xinyuez2025/LINUXDESKTOP/ENTER/bin/python3 /public/home/xinyuez2025/C60/transport_stage4_checked_20261221/stage4_driver.py --check-scf /public/home/xinyuez2025/C60/transport_stage4_checked_20261221/transport_stage4_inputs/2_bands_Ca_qHP_50pct
mkdir -p scf
cp POSCAR POTCAR_SPEC INCAR KPOINTS OUTCAR OSZICAR EIGENVAL vasprun.xml vasp.log scf/
cp INCAR.band INCAR
cp KPOINTS.band KPOINTS
mpirun -np "$SLURM_NTASKS" /public/home/xinyuez2025/vasp6.4.3/vasp.6.4.3/bin/vasp_std > vasp.log 2>&1
