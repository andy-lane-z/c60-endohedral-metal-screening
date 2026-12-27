# driver.sh: runs the steps of one task folder in the order of its steps.txt.  run.slurm reads this file; it is not started by hand.
# Finished steps are skipped, so a job stopped by the time limit is simply submitted again (2_submit.sh does that).
#
# Cells with more than 200 atoms need care.  There the blocked Davidson steps of VASP 6.4.3 lose the orthonormality of the
# orbitals (calculations/round9_2026-12-27/data/electron_count.csv): ALGO = Normal never converged, and ALGO = All can stop with
# EDWAV after its first five steps, which are Davidson steps (vasp.at/wiki/Known_issues, entry 111).  The way around it: a short
# run in the folder start with ALGO = Fast, five Davidson steps and one RMM-DIIS step, after which VASP orthonormalises the
# orbitals (vasp.at/wiki/RMM-DIIS); then ALGO = All from that WAVECAR, which begins without Davidson steps.  The number of
# electrons in OUTCAR shows whether the orbitals are orthonormal, so it is checked while VASP runs.
# Only ALGO, TIME, NELMDL (and NELM, LWAVE of the helper runs) are changed here, never a setting that changes the result.

# ------------------------------------------------------------ settings of the cluster: change them only here
module purge
module load compiler/intel/2021.3.0
module load mpi/intelmpi/2021.3.0
export MKL_DEBUG_CPU_TYPE=5 MKL_CBWR=AVX2
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
VASP=/public/home/xinyuez2025/vasp6.4.3/vasp.6.4.3/bin/vasp_std
# ------------------------------------------------------------
set -uo pipefail
export LC_ALL=C
TOP=${PWD:?}; PACKAGE=$(dirname "$TOP"); PROBLEMS=""; LATER=""
say() { echo "$(date '+%F %T')  $*"; }
outside() {
  if [ ! -s "$1/OSZICAR" ] && grep -aqE 'llc_id|MPI_Init|MPIR_Init' "$1/vasp.log" 2>/dev/null; then       # fault of a node: 2_submit.sh avoids these from now on
    scontrol show hostnames "$SLURM_JOB_NODELIST" >> "$PACKAGE/bad_nodes.txt"; fi
  say "$1: VASP was stopped from outside or did not start (node, MPI, memory; see $1/vasp.log). Submit this task again"; exit 1; }
problem() { say "$1: $2"; PROBLEMS="$PROBLEMS $1"; }
# large files that are no longer needed: always these fixed names, inside one calculation folder
no_output()   { ( cd "${1:?}" && rm -f OSZICAR OUTCAR STOPCAR vasp.log ); }
no_potcar()   { ( cd "${1:?}" && rm -f POTCAR STOPCAR ); }
no_orbitals() { ( cd "${1:?}" && rm -f WAVECAR ); }
no_density()  { ( cd "${1:?}" && rm -f CHGCAR CHG ); }
no_locpot()   { ( cd "${1:?}" && rm -f LOCPOT ); }

# ---------------------------------------- what the output says
ended() { grep -aq "General timing" "$1/OUTCAR" 2>/dev/null; }
electrons() {  # electronic steps so far, and how far the number of electrons is from NELECT in the last and in the last but one
  awk '/NELECT =/ && !n {n = $3} /^ *number of electron / {k++; b = a; a = $4 - n; if (a < 0) a = -a}
       END {printf "%d %.6f %.6f\n", k, a, b}' "$1/OUTCAR" 2>/dev/null; }
sound() { ended "$1" && electrons "$1" | awk '{exit !($1 > 0 && $2 < 1e-3)}'; }        # ended by itself with the right number of electrons
scf_ok() { sound "$1" && grep -aq "aborting loop because EDIFF is reached" "$1/OUTCAR"; }
relaxed() { sound "$1" && grep -aq "reached required accuracy" "$1/OUTCAR"; }
vibration_ok() { sound "$1" && [ "$(grep -acE '^ *[0-9]+ f(/i|  )=' "$1/OUTCAR")" -ge 3 ]; }
energy() { grep -a "energy(sigma->0) =" "$1/OUTCAR" | tail -1 | awk '{print $NF}'; }
dense_ok() {   # converged, and the same energy as the step that made the charge density (up to now they agreed within 0.0013 eV)
  scf_ok "$1" && scf_ok 2_scf && echo "$(energy "$1") $(energy 2_scf)" | awk '{d = $1 - $2; exit !(d < 0.02 && d > -0.02)}'; }
hours_left() { squeue -h -j "${SLURM_JOB_ID:-0}" -o %L 2>/dev/null | awk -F'[-:]' 'NF == 4 {h = 24 * $1 + $2} NF == 3 {h = $1} NF && NF < 3 {h = 0} END {print (NR && $0 ~ /[0-9]/) ? int(h) : 999}'; }    # of this job; 999 = not known
ionic() { grep -c "F=" "$1/OSZICAR" 2>/dev/null; }                                       # finished ionic steps
inside() { grep -aqE 'internal error|EDWAV|EDDDAV|EDDIAG|EDDRMM|ZHEGV|ZPOTRF|ZTRTRI|LAPACK|BRMIX|FEXC|SETYLM|VERY BAD NEWS' "$1/vasp.log" 2>/dev/null; }
wrong() {      # prints why the electronic steps cannot come right any more; an error in a single step can still be repaired by VASP
  electrons "$1" | awk '$1 >= 9 && $2 > 1e-3 && $3 > 1e-3 {printf "the number of electrons is wrong by %g", $2; f = 1} END {exit !f}' && return 0
  awk -v n="$ATOMS" '$1 ~ /:$/ && $2 ~ /^[0-9]+$/ {k = $2; e = $3} END {if (k > 25 && (e > 0 || e < -27 * n)) {printf "the energy %s eV is impossible", e; exit 0}; exit 1}' "$1/OSZICAR" 2>/dev/null; }

# ---------------------------------------- one VASP run
run() {        # folder $1.  0: ended by itself; 1: VASP reported an error; 2: stopped here because the electronic steps went wrong; 3: stopped from outside
  local d=${1:?} pid why bad=0 t0=0
  no_output "$d"; [ -s "$d/WAVECAR" ] || no_orbitals "$d"; cp "$TOP/POTCAR" "$d/" || return 3          # an empty WAVECAR would switch off the delay steps
  ( cd "$d" && exec mpirun -np "$SLURM_NTASKS" $VASP > vasp.log 2>&1 ) & pid=$!
  while kill -0 $pid 2>/dev/null; do
    sleep "${POLL:-30}"
    if [ $bad = 0 ]; then
      if why=$(wrong "$d"); then bad=1; t0=$SECONDS; echo "LABORT = .TRUE." > "$d/STOPCAR"; say "$d: $why; stopping VASP"; fi
    elif [ $((SECONDS - t0)) -gt "${PATIENCE:-14400}" ]; then              # one HSE06 step takes about 1 h
      kill $pid; no_potcar "$d"; no_orbitals "$d"; [ -s "$d/minimiser" ] && failed "$d" "$(cat "$d/minimiser")"
      say "$d: VASP does not stop; ending the job, submit this task again"; exit 1
    fi
  done
  wait $pid; no_potcar "$d"
  [ $bad = 1 ] && return 2
  ended "$d" && return 0
  inside "$d" && return 1
  return 3; }
keep() {       # put the output of the last run in folder $1 aside
  local d=${1:?} k=1 f; [ -e "$d/OUTCAR" ] || return 0
  while [ -e "$d/run_$k" ]; do k=$((k + 1)); done; mkdir "$d/run_$k"
  for f in OUTCAR OSZICAR vasp.log; do [ -e "$d/$f" ] && mv "$d/$f" "$d/run_$k/"; done
  cp -p "$d/INCAR" "$d/POSCAR" "$d/run_$k/"; }

# ---------------------------------------- electronic minimisers
use() {        # write minimiser $2 into the INCAR of folder $1; INCAR.given keeps the file as delivered
  local d=${1:?} t tags='ALGO|TIME|NELMDL'
  case $2 in
    normal) t="ALGO = Normal";;            all | all4) t="ALGO = All|TIME = 0.2";;     fast) t="ALGO = Fast";;
    veryfast) t="ALGO = VeryFast|NELMDL = -5";;       hse) t="ALGO = All|TIME = 0.4";;      damped) t="ALGO = Damped|TIME = 0.4";;
    pieces) t="ALGO = Normal|NELM = 4|LWAVE = .TRUE."; tags="$tags|NELM|LWAVE";;       # Davidson steps, four at a time
  esac
  [ -e "$d/INCAR.given" ] || cp "$d/INCAR" "$d/INCAR.given"
  { grep -vE "^ *($tags) *=" "$d/INCAR.given"; echo "$t" | tr '|' '\n'; } > "$d/INCAR"; echo "$2" > "$d/minimiser"; }
failed() { echo "$2" >> "$1/failed"; say "$1: $2 did not work"; }
next() { local s; for s in $2; do grep -qx "$s" "$1/failed" 2>/dev/null || { echo "$s"; return 0; }; done; return 1; }    # first of list $2 that has not failed yet
start() {      # orbitals for ALGO = All in a large cell, from random numbers in the potential of free atoms; $2 = ALGO, $3 = number of steps
  local d=${1:?} s=${1:?}/start; mkdir -p "$s"; no_orbitals "$s"
  cp "$d/POSCAR" "$d/KPOINTS" "$s/"
  { grep -vE '^ *(ALGO|TIME|NELM|NELMIN|NELMDL|ISTART|ICHARG|IBRION|NFREE|NSW|POTIM|ISIF|EDIFFG|LATTICE_CONSTRAINTS|LWAVE|LCHARG|LVHAR|LORBIT) *=' "$d/INCAR.given"
    printf 'ALGO = %s\nNELM = %d\nNELMDL = -5\nIBRION = -1\nNSW = 0\nLWAVE = .TRUE.\nLCHARG = .FALSE.\n' "$2" "$3"; } > "$s/INCAR"
  run "$s"; [ $? = 3 ] && outside "$s"
  say "$s: error in the number of electrons $(electrons "$s" | cut -d' ' -f2)"
  sound "$s" && [ -s "$s/WAVECAR" ] && mv "$s/WAVECAR" "$d/"; }
orbitals() {   # starting orbitals of folder $1 for minimiser $2; $3 = converged WAVECAR on the same mesh, or empty
  local d=${1:?}
  [ -s "$d/WAVECAR" ] && return 0
  [ -n "$3" ] && [ -s "$3" ] && { cp "$3" "$d/WAVECAR"; return 0; }
  [ $LARGE = yes ] || return 0
  case $2 in all) start "$d" Fast 6;; all4) start "$d" Normal 4;; *) return 0;; esac; }

# ---------------------------------------- a step until it is finished
earlier() {    # output of a job before this one: if VASP itself went wrong, that minimiser does not get another try
  local d=${1:?} s; [ -e "$d/OUTCAR" ] || return 0
  s=$(cat "$d/minimiser" 2>/dev/null)
  if [ -n "$s" ] && { ended "$d" || inside "$d" || wrong "$d" > /dev/null; }; then failed "$d" "$s"; no_orbitals "$d"; fi
  keep "$d"; }
static() {     # folder $1, minimisers $2 in this order, $3 = WAVECAR to start from, $4 = test that the step is finished
  local d=${1:?} seed=${3:-} ok=${4:-scf_ok} s rc i
  $ok "$d" && return 0
  earlier "$d"
  while s=$(next "$d" "$2"); do
    use "$d" "$s"
    if orbitals "$d" "$s" "$seed"; then
      say "$d: start ($s)"; run "$d"; rc=$?
      if [ $s = pieces ]; then for i in 2 3 4 5 6 7 8 9; do $ok "$d" || [ $rc != 0 ] || { run "$d"; rc=$?; }; done; fi
      $ok "$d" && return 0
      [ $rc = 3 ] && outside "$d"
      { [ $rc = 0 ] && sound "$d"; } || no_orbitals "$d"                    # not converged, but sound: the next minimiser goes on from here
    fi
    failed "$d" "$s"; keep "$d"
  done
  return 1; }
whole() { [ -s "$1" ] && ! grep -aqiE '\*|nan' "$1" && [ "$(awk -v n="$ATOMS" 'NR > 8 && NR <= 8 + n && NF >= 3' "$1" | wc -l)" = "$ATOMS" ]; }   # complete structure file
go_on() {      # folder $1: put the last run aside and continue from its last structure
  local n; n=$(ionic "$1"); [ -e "$1/OUTCAR" ] || return 0
  keep "$1"; [ "${n:-0}" -gt 0 ] && whole "$1/CONTCAR" && cp "$1/CONTCAR" "$1/POSCAR"; return 0; }
relax() {      # folder $1, minimisers $2, $3 = WAVECAR to start from; at most 15 runs, each from the last structure of the run before
  local d=${1:?} seed=${3:-} s rc n try empty=0 allowed=1; [ $LARGE = yes ] && allowed=2
  for try in $(seq 1 "${MAXRUN:-15}"); do
    relaxed "$d" && return 0
    go_on "$d"
    s=$(next "$d" "$2") || return 1
    use "$d" "$s"; orbitals "$d" "$s" "$seed" || { failed "$d" "$s"; continue; }
    say "$d: run $try ($s)"; run "$d"; rc=$?
    relaxed "$d" && return 0
    [ $rc = 3 ] && outside "$d"
    n=$(ionic "$d"); say "$d: run $try stopped after ${n:-0} ionic steps"
    [ $rc = 2 ] && { no_orbitals "$d"; seed=""; }
    if [ "${n:-0}" -gt 0 ]; then empty=0
    else no_orbitals "$d"; seed=""; empty=$((empty + 1)); [ $empty -ge $allowed ] && { failed "$d" "$s"; empty=0; }; fi
  done
  relaxed "$d"; }

# ---------------------------------------- the steps of a task
structure() { if [ -d 1_relax ]; then cp 1_relax/CONTCAR "$1/POSCAR"; fi; }                 # without 1_relax the delivered POSCAR is the relaxed structure
movable() {    # only the metal atoms move
  awk -v n="$ATOMS" 'NR == 6 {e = $1} NR == 7 {c = (e == "C") ? $1 : 0} NR == 8 {print "Selective dynamics\nDirect"; next} NR <= 7 {print; next}
    NR <= 8 + n {print $1, $2, $3, (NR - 8 <= c) ? "F F F" : "T T T"}' "$1/POSCAR" > "$1/POSCAR.new" && mv "$1/POSCAR.new" "$1/POSCAR"; }
gate() {       # limit.txt: energy of the empty network plus the bulk metal, and the number of metal atoms; above it the metal does not stay
  local b stays; [ -s limit.txt ] || return 0
  { energy 1_relax; scf_ok 1b_spin && energy 1b_spin; } | sort -n | head -1 | cat - limit.txt | awk 'NR == 1 {e = $1} NR == 2 {b = (e - $1) / $2}
    END {printf "%.3f %s\n", b, (b > 0 ? "no" : "yes")}' > binding.txt
  read -r b stays < binding.txt; say "binding energy $b eV per metal atom"
  [ "$stays" = yes ] || { echo "binding energy +$b eV per metal atom: the metal does not stay in this network" > NOT_NEEDED; return 1; }; }
main() {
  local s first other; first=$(head -1 steps.txt); [ "$first" = 6_strain ] && first=6_strain/eps_0/1_relax
  scontrol show hostnames "$SLURM_JOB_NODELIST"
  other=$(squeue -h -u "$(id -un)" -t R -o '%i %j' 2>/dev/null | awk -v i="${SLURM_JOB_ID:-0}" -v n="$(sed -n 's/^#SBATCH -J *//p' run.slurm)" '$2 == n && $1 + 0 < i + 0 {print $1; exit}')
  [ -n "$other" ] && { say "job $other with the same name is still running: this one does nothing"; exit 0; }
  ATOMS=$(awk 'NR == 7 {for (i = 1; i <= NF; i++) n += $i; print n}' "$first/POSCAR"); LARGE=no; [ "$ATOMS" -gt 200 ] && LARGE=yes
  [ -s POTCAR ] || { say "POTCAR missing: run 1_prepare.sh first"; exit 1; }
  SCF="normal all"; MOVE="normal all"; DENSE="normal fast"; VIB="normal all"
  [ $LARGE = yes ] && { SCF="all fast all4 veryfast"; MOVE="all all4 fast veryfast"; DENSE="fast pieces veryfast"; VIB="fast all"; }
  HSE_HOURS=54; [ "$ATOMS" -lt 100 ] && HSE_HOURS=12                    # up to 47 h with 122 atoms, 8 h with 61
  say "$(basename "$TOP"): $ATOMS atoms"
  for s in $(cat steps.txt); do
    [ -e NOT_NEEDED ] && break
    case $s in
      1_relax) relax $s "$MOVE" || { problem $s "relaxation not finished; the other steps need its structure"; break; }
        say "relaxed: $(tail -1 $s/OSZICAR)"; [ -d 1b_spin ] || gate || break;;
      1b_spin) scf_ok $s || structure $s; static $s "normal all" || problem $s "not converged"; gate || break;;
      2_scf)
        dense_ok 3_dense && continue                                       # finished before; its charge density is no longer needed
        scf_ok $s && [ ! -s $s/CHGCAR ] && keep $s                          # converged, but the charge density is gone: once more
        scf_ok $s || { structure $s; static $s "$SCF" || { problem $s "not converged"; continue; }; }
        no_orbitals $s; say "2_scf: E0 = $(energy $s) eV";;
      3_dense)
        dense_ok $s && continue
        { scf_ok 2_scf && [ -s 2_scf/CHGCAR ]; } || { problem $s "needs the charge density of 2_scf"; continue; }
        structure $s; cp 2_scf/CHGCAR $s/; static $s "$DENSE" "" dense_ok || problem $s "not converged, or another energy than 2_scf"
        no_density $s; no_orbitals $s; dense_ok $s && { no_density 2_scf; say "3_dense: E0 = $(energy $s) eV"; };;
      4_vibration)
        vibration_ok $s && continue
        structure $s; [ "$(sed -n 8p $s/POSCAR | cut -c1)" = S ] || movable $s
        static $s "$VIB" 1_relax/WAVECAR vibration_ok || problem $s "not finished"; no_orbitals $s;;
      5_hse_gap)
        scf_ok $s && continue
        [ $SECONDS -gt "${FRESH:-7200}" ] && [ "$(hours_left)" -lt "$HSE_HOURS" ] && { say "5_hse_gap takes up to 2 days and does not fit into this job any more. Submit this task again"; exit 0; }
        structure $s; static $s "hse damped" 1_relax/WAVECAR || problem $s "not converged"; no_orbitals $s;;
      6_strain) strain;;
    esac
  done
  if [ -e NOT_NEEDED ]; then say "$(cat NOT_NEEDED); the other steps are not needed"
  elif [ -n "$PROBLEMS" ]; then say "not finished:$PROBLEMS. Do not submit again; send the results"; exit 1
  elif [ -n "$LATER" ]; then say "$LATER"; exit 1; fi
  if [ -d 1_relax ]; then no_orbitals 1_relax; fi; say "all steps finished"; }
strain() {
  local p d
  if [ ! -s 6_strain/points.txt ] && [ ! -e 6_strain/SKIP ]; then
    dense_ok 3_dense || { problem 6_strain "needs 3_dense"; return; }
    command -v python3 > /dev/null || { LATER="no python3 on this node: run  python3 strain.py $(basename "$TOP")  on the login node, then submit this task again"; return; }
    python3 -B "$PACKAGE/strain.py" "$TOP" || { problem 6_strain "the strained cells could not be written"; return; }
  fi
  [ -e 6_strain/SKIP ] && { say "6_strain: $(cat 6_strain/SKIP)"; return; }
  for p in $(cat 6_strain/points.txt); do
    d=6_strain/$p; scf_ok $d/2_static && continue
    if ! relax $d/1_relax "$MOVE" 1_relax/WAVECAR; then
      problem $d "relaxation not finished"; [ $p = eps_0 ] && return; continue                # the strained cells would fail in the same way
    fi
    cp $d/1_relax/CONTCAR $d/2_static/POSCAR
    static $d/2_static "$SCF" || problem $d/2_static "not converged"
    no_orbitals $d/1_relax; no_orbitals $d/2_static; no_locpot $d/2_static
    scf_ok $d/2_static && say "$d finished: $(grep -a 'vacuum level on the upper' $d/2_static/OUTCAR | tail -1)"
  done; }
