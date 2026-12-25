#!/bin/bash
#SBATCH -J fill_Sr_qTP2_25pct
#SBATCH -N 2
#SBATCH --ntasks-per-node=32
#SBATCH --cpus-per-task=1
#SBATCH --mem=120G
#SBATCH --time=4-00:00:00
#SBATCH -p hfacexclu08
#SBATCH --exclude=node909
#SBATCH -o %j.out
#SBATCH -e %j.err
# finished steps are skipped, so a stopped job is simply submitted again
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
blown_up() {   # past electronic step 25 with an energy far outside the physical range (-2153 eV expected)
  awk -v e0=-2153 '$1 ~ /:$/ && $2 ~ /^[0-9]+$/ {n = $2; e = $3} END {exit !(n > 25 && (e > 0 || e < 3 * e0))}' "$1/OSZICAR" 2>/dev/null; }
run() {        # stops VASP when the electronic steps diverge, instead of using up the time limit
  rm -f "$1/OSZICAR"
  ( cd "$1" && cp "$SLURM_SUBMIT_DIR/POTCAR" . && exec mpirun -np "$SLURM_NTASKS" $VASP > vasp.log 2>&1 ) & local pid=$!
  while kill -0 $pid 2>/dev/null; do
    sleep "${POLL:-30}"
    if blown_up "$1"; then echo "$1: electronic steps diverge, stopped"; kill $pid; wait $pid 2>/dev/null; rm -f "$1/POTCAR"; return 2; fi
  done
  wait $pid; rm -f "$1/POTCAR"; }

R=1_relax
for try in 1 2 3 4 5; do                       # round 7: ALGO = All can stop late in a relaxation (EDWAV); a restart continues
  relaxed $R && break
  [ $try = 5 ] && { echo "relaxation not finished after 4 runs: stop, send the results"; exit 1; }
  if [ -s $R/OUTCAR ]; then
    k=$(ls -d $R/run_* 2>/dev/null | wc -l); mkdir $R/run_$((k + 1)); steps=$(grep -c "F=" $R/OSZICAR 2>/dev/null)
    for f in OUTCAR OSZICAR vasp.log POSCAR; do [ -e $R/$f ] && mv $R/$f $R/run_$((k + 1))/; done
    if [ "${steps:-0}" -gt 0 ] && [ -s $R/CONTCAR ]; then cp $R/CONTCAR $R/POSCAR; else cp $R/run_$((k + 1))/POSCAR $R/POSCAR; fi
  fi
  echo "1_relax, run $try"; run $R
  relaxed $R || [ "$(grep -c "F=" $R/OSZICAR 2>/dev/null)" -gt 0 ] || { echo "not even one ionic step finished: stop, send the results"; exit 1; }
done
echo "relaxed: $(tail -1 $R/OSZICAR)"
S=2_scf
if ! scf_ok $S || { [ ! -s $S/CHGCAR ] && ! scf_ok 3_dense_dos_boltztrap; }; then
  cp $R/CONTCAR $S/POSCAR; run $S; scf_ok $S || { echo "2_scf not converged: stop, send the results"; exit 1; }
fi
grep "energy  without" $S/OUTCAR | tail -1
D=3_dense_dos_boltztrap
if ! scf_ok $D; then cp $R/CONTCAR $D/POSCAR; cp $S/CHGCAR $D/; run $D; rm -f $D/CHGCAR; scf_ok $D || { echo "3_dense not converged"; exit 1; }; fi
rm -f $S/CHGCAR $S/CHG
if [ -d 4_hse_gap ] && ! scf_ok 4_hse_gap; then
  cp $R/CONTCAR 4_hse_gap/POSCAR; [ -s $R/WAVECAR ] && cp $R/WAVECAR 4_hse_gap/
  run 4_hse_gap; rm -f 4_hse_gap/WAVECAR; scf_ok 4_hse_gap || { echo "4_hse_gap not converged"; exit 1; }
fi
rm -f $R/WAVECAR; date; echo "all steps finished"
