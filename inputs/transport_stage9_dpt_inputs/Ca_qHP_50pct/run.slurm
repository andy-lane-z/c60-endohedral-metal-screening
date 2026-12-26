#!/bin/bash
#SBATCH -J dpt_Ca_qHP_50pct
#SBATCH -N 2
#SBATCH --ntasks-per-node=32
#SBATCH --cpus-per-task=1
#SBATCH --mem=120G
#SBATCH --time=4-00:00:00
#SBATCH -p hfacexclu08
#SBATCH --exclude=node909
#SBATCH -o %j.out
#SBATCH -e %j.err
# five strain points one after the other; finished steps are skipped, so a stopped job is simply submitted again
set -uo pipefail
cd "$SLURM_SUBMIT_DIR"; date; scontrol show hostnames "$SLURM_JOB_NODELIST"
module purge
module load compiler/intel/2021.3.0
module load mpi/intelmpi/2021.3.0
export MKL_DEBUG_CPU_TYPE=5 MKL_CBWR=AVX2
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
VASP=/public/home/xinyuez2025/vasp6.4.3/vasp.6.4.3/bin/vasp_std
[ -s POTCAR ] || { echo "POTCAR missing: build it from POTCAR_SPEC in this folder"; exit 1; }
ended() { grep -aq "General timing" "$1/OUTCAR" 2>/dev/null; }
relaxed() { ended "$1" && grep -aq "reached required accuracy" "$1/OUTCAR"; }
scf_ok() { ended "$1" && grep -aq "aborting loop because EDIFF is reached" "$1/OUTCAR"; }
ionic() { grep -c "F=" "$1/OSZICAR" 2>/dev/null; }
blown_up() {   # past electronic step 25 with an energy far outside the physical range (-1076 eV expected)
  awk -v e0=-1076 '$1 ~ /:$/ && $2 ~ /^[0-9]+$/ {n = $2; e = $3} END {exit !(n > 25 && (e > 0 || e < 3 * e0))}' "$1/OSZICAR" 2>/dev/null; }
run() {        # one VASP run in folder $1; returns 2 when the electronic steps diverged and VASP was asked to stop (STOPCAR)
  rm -f "$1/OSZICAR" "$1/OUTCAR" "$1/STOPCAR"
  ( cd "$1" && cp "$SLURM_SUBMIT_DIR/POTCAR" . && exec mpirun -np "$SLURM_NTASKS" $VASP > vasp.log 2>&1 ) & local pid=$! bad=0
  while kill -0 $pid 2>/dev/null; do
    sleep "${POLL:-30}"
    if [ $bad = 0 ] && blown_up "$1"; then bad=2; echo "LABORT = .TRUE." > "$1/STOPCAR"; echo "$1: electronic steps diverge, stopping VASP"; fi
  done
  wait $pid; rm -f "$1/POTCAR" "$1/STOPCAR"; return $bad; }
relax() {      # at most 4 runs, each from the last structure of the run before
  local R=$1 try k rc steps
  for try in 1 2 3 4; do
    relaxed $R && return 0
    if [ -s $R/OUTCAR ]; then
      k=$(ls -d $R/run_* 2>/dev/null | wc -l); mkdir $R/run_$((k + 1)); steps=$(ionic $R)
      for f in OUTCAR OSZICAR vasp.log POSCAR; do [ -e $R/$f ] && mv $R/$f $R/run_$((k + 1))/; done
      if [ "${steps:-0}" -gt 0 ] && [ -s $R/CONTCAR ]; then cp $R/CONTCAR $R/POSCAR; else cp $R/run_$((k + 1))/POSCAR $R/POSCAR; fi
    fi
    echo "$R, run $try: start $(date '+%F %T')"; run $R; rc=$?
    relaxed $R && return 0
    [ $rc = 2 ] && return 1
    steps=$(ionic $R); [ "${steps:-0}" -gt 0 ] || { echo "$R: not even one ionic step finished, see vasp.log"; return 1; }
  done
  return 1; }
bad=0
for e in eps_0 x_m1.0pct x_p1.0pct y_m1.0pct y_p1.0pct; do
  R=$e/1_relax; S=$e/2_static
  if ! relax $R; then
    echo "$e: relaxation not converged"; bad=1
    [ $e = eps_0 ] && { echo "stop, send the results"; exit 1; }       # the strained cells would fail in the same way
    continue
  fi
  if ! scf_ok $S; then cp $R/CONTCAR $S/POSCAR; echo "$S: start $(date '+%F %T')"; run $S; rm -f $S/LOCPOT; fi
  if scf_ok $S; then echo "$e ok: $(grep -a 'vacuum level on the upper' $S/OUTCAR | tail -1)"; else echo "$e: static step not converged"; bad=1; fi
done
date; [ $bad = 0 ] && echo "all points finished"; exit $bad
