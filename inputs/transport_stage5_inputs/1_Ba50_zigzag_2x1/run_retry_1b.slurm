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
blown_up() {   # past electronic step 25 with an energy far outside the physical range (-2152 eV expected)
  awk -v e0=-2152 '$1 ~ /:$/ && $2 ~ /^[0-9]+$/ {n = $2; e = $3} END {exit !(n > 25 && (e > 0 || e < 3 * e0))}' "$1/OSZICAR" 2>/dev/null; }
run() {        # stops VASP when the electronic steps diverge, instead of using up the time limit
  rm -f "$1/OSZICAR"
  ( cd "$1" && cp "$SLURM_SUBMIT_DIR/POTCAR" . && exec mpirun -np "$SLURM_NTASKS" $VASP > vasp.log 2>&1 ) & local pid=$!
  while kill -0 $pid 2>/dev/null; do
    sleep "${POLL:-30}"
    if blown_up "$1"; then echo "$1: electronic steps diverge, stopped"; kill $pid; wait $pid 2>/dev/null; rm -f "$1/POTCAR"; return 2; fi
  done
  wait $pid; rm -f "$1/POTCAR"; }
scf_ok() { grep -q "aborting loop because EDIFF is reached" "$1/OUTCAR" 2>/dev/null && grep -q "General timing" "$1/OUTCAR"; }
# retry after round 8: 1_scf (ALGO = Normal) diverged, so only ALGO = All from random wavefunctions; finished steps are skipped
S=1b_scf_algo_all; D=2_dos
if ! scf_ok $S || { [ ! -s $S/CHGCAR ] && ! scf_ok $D; }; then
  rm -f $S/WAVECAR $S/CHGCAR; run $S; scf_ok $S || { echo "1b_scf_algo_all not converged: stop, send the results"; exit 1; }
fi
grep "energy  without" $S/OUTCAR | tail -1
if ! scf_ok $D; then cp $S/CHGCAR $D/ && run $D; rm -f $D/CHGCAR; scf_ok $D || { echo "2_dos not converged"; exit 1; }; fi
rm -f $S/CHGCAR $S/CHG; date; echo "all steps finished"
