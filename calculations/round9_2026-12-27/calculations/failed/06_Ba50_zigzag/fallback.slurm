#!/bin/bash
#SBATCH -J Ba50_2x1
#SBATCH -N 2
#SBATCH --ntasks-per-node=32
#SBATCH --cpus-per-task=1
#SBATCH --mem=120G
#SBATCH --time=3-00:00:00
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
set -e
S=1b_scf_algo_all
for sub in "$S" 2_dos; do
  for f in OUTCAR OSZICAR vasp.log CHGCAR WAVECAR vasprun.xml; do
    if [ -e "$sub/$f" ]; then echo "STOP existing $sub/$f"; exit 1; fi
  done
done
run "$S"
scf_ok "$S" && [ -s "$S/CHGCAR" ] || { echo "SCF failed"; exit 1; }
cp "$S/CHGCAR" 2_dos/
run 2_dos
scf_ok 2_dos || { echo "DOS failed"; exit 1; }
echo "Fallback SCF and DOS passed"
