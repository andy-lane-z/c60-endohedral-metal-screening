#!/bin/bash
#SBATCH -J Sr50_qHP
#SBATCH -N 2
#SBATCH --ntasks-per-node=32
#SBATCH --cpus-per-task=1
#SBATCH --mem=180G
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
ended() { grep -aq "General timing" "$1/OUTCAR" 2>/dev/null; }
scf_ok() { ended "$1" && grep -aq "aborting loop because EDIFF is reached" "$1/OUTCAR"; }
blown_up() {   # past electronic step 25 with an energy far outside the physical range (-1076 eV expected)
  awk '$1 ~ /:$/ && $2 ~ /^[0-9]+$/ {n = $2; e = $3} END {exit !(n > 25 && (e > 0 || e < -3228))}' "$1/OSZICAR" 2>/dev/null; }
run() {        # one VASP run in folder $1; returns 2 when the electronic steps diverged and VASP was asked to stop (STOPCAR)
  rm -f "$1/OSZICAR" "$1/OUTCAR" "$1/STOPCAR"
  ( cd "$1" && cp "$SLURM_SUBMIT_DIR/POTCAR" . && exec mpirun -np "$SLURM_NTASKS" $VASP > vasp.log 2>&1 ) & local pid=$! bad=0 t0=0
  while kill -0 $pid 2>/dev/null; do
    sleep "${POLL:-30}"
    if [ $bad = 0 ] && blown_up "$1"; then
      bad=2; t0=$SECONDS; echo "LABORT = .TRUE." > "$1/STOPCAR"; echo "$1: electronic steps diverge, stopping VASP"
    elif [ $bad = 2 ] && [ $((SECONDS - t0)) -gt "${PATIENCE:-14400}" ]; then      # an HSE06 step takes about 1 h
      second "$1" 2; echo "$1: VASP does not stop, ending the job; submit this task again"; kill $pid; rm -f "$1/POTCAR"; exit 1
    fi
  done
  wait $pid; rm -f "$1/POTCAR" "$1/STOPCAR"; [ $bad = 0 ] || rm -f "$1/WAVECAR" "$1/CHGCAR"; return $bad; }
second() {     # $2 = result of run.  Change to INCAR.second when the electronic steps failed; not when VASP was stopped from outside
  [ "$2" = 2 ] || ended "$1" || grep -aqE "EDDDAV|EDWAV|EDDIAG|ZHEGV|ZPOTRF|BRMIX" "$1/vasp.log" 2>/dev/null || { OUTSIDE=1; return 1; }
  [ -s "$1/INCAR.second" ] || return 1
  mkdir -p "$1/first_try"; for f in INCAR OUTCAR OSZICAR vasp.log; do [ -e "$1/$f" ] && mv "$1/$f" "$1/first_try/"; done
  mv "$1/INCAR.second" "$1/INCAR"; echo "$1: not converged, second try with $(grep -m1 ALGO "$1/INCAR")"; }
seed() { [ -s "$1/WAVECAR" ] || { [ -n "$2" ] && [ -s "$2/WAVECAR" ] && cp "$2/WAVECAR" "$1/"; }; }
go() {         # run static step $1 until it is converged, at most two tries; $2 = step whose WAVECAR it starts from
  local rc; OUTSIDE=""; scf_ok "$1" && return 0
  echo "$1: start $(date '+%F %T')"; seed "$1" "${2:-}"; run "$1"; rc=$?; scf_ok "$1" && return 0
  second "$1" $rc || return 1
  seed "$1" "${2:-}"; run "$1"; scf_ok "$1"; }
stop() {
  if [ -n "${OUTSIDE:-}" ]; then echo "$1: VASP was stopped from outside or did not start (node, MPI, memory), see vasp.log; submit this task again"
  else echo "$1: stop, send the results"; fi; exit 1; }

R=1_relax
relaxed() { ended $R && grep -aq "reached required accuracy" $R/OUTCAR; }
ionic() { grep -c "F=" $R/OSZICAR 2>/dev/null; }
OUTSIDE=""
for try in 1 2 3 4 5 6; do
  relaxed && break
  [ $try = 6 ] && stop "relaxation not finished after 5 runs"
  if [ -s $R/OUTCAR ]; then                    # go on from the last structure of the run before
    k=$(ls -d $R/run_* 2>/dev/null | wc -l); mkdir $R/run_$((k + 1)); steps=$(ionic)
    for f in OUTCAR OSZICAR vasp.log POSCAR; do [ -e $R/$f ] && mv $R/$f $R/run_$((k + 1))/; done
    if [ "${steps:-0}" -gt 0 ] && [ -s $R/CONTCAR ]; then cp $R/CONTCAR $R/POSCAR; else cp $R/run_$((k + 1))/POSCAR $R/POSCAR; fi
  fi
  echo "$R, run $try: start $(date '+%F %T')"; run $R; rc=$?
  relaxed && break
  steps=$(ionic)                               # diverged, or not even one ionic step: the other ALGO, same start structure
  if [ $rc = 2 ] || [ "${steps:-0}" = 0 ]; then second $R $rc || stop "$R not converged"; fi
done
echo "relaxed: $(tail -1 $R/OSZICAR)"
S=2_scf; B=3_bands; D=4_dense_dos_boltztrap; H=5_hse_gap
if ! scf_ok $S || { [ ! -s $S/CHGCAR ] && ! { scf_ok $B && scf_ok $D; }; }; then
  rm -f $S/OUTCAR; cp $R/CONTCAR $S/POSCAR; go $S || stop "$S not converged"
fi
grep -a "energy  without" $S/OUTCAR | tail -1
for T in $B $D; do
  scf_ok $T && continue
  cp $R/CONTCAR $T/POSCAR; cp $S/CHGCAR $T/; go $T || stop "$T not converged"; rm -f $T/CHGCAR
done
rm -f $S/CHGCAR $S/CHG
if ! scf_ok $H; then
  cp $R/CONTCAR $H/POSCAR; go $H $R || stop "$H not converged"
fi
rm -f $R/WAVECAR $H/WAVECAR; date; echo "all steps finished"
