# driver.sh: runs the steps of one task folder in the order of its steps.txt.  run.slurm reads this file; it is not started by hand.
# Finished steps are skipped, so a job stopped by the time limit is simply submitted again (2_submit.sh does that).
#
# Cells with more than 200 atoms need care.  On two nodes VASP made random errors there: the same cell, calculated twice, had different
# energies after one to three electronic steps, and some ionic steps had wrong forces although VASP called them converged.  EDWAV, the
# wrong number of electrons and the jumping forces all came from this (calculations/round10_2026-12-29/report/task17_random_errors_2026-12-29.md).
# Therefore these cells
#   - run on one node, so that nothing goes through the network;
#   - first do the same 12 electronic steps twice (folder 0_repeat).  Only a setting that gives the same energies both times is used;
#   - have every ionic step checked (forces.awk).  A wrong step is thrown away and calculated again.
# Only ALGO, TIME, KPAR, NCORE and LSCALAPACK are changed here, never a setting that changes the result.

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
TOP=${PWD:?}; PACKAGE=$(dirname "$TOP"); PROBLEMS=""; LATER=""; LARGE=no; PARALLEL=""; TWICE=no; FIRST_RUN=""; WHY=""
say() { echo "$(date '+%F %T')  $*"; }
bad_node() {   # did VASP in folder $1 fail at the start with one of the messages $2?  Then 2_submit.sh avoids this node from now on
  [ ! -s "$1/OSZICAR" ] && grep -aqE "$2" "$1/vasp.log" 2>/dev/null && scontrol show hostnames "$SLURM_JOB_NODELIST" >> "$PACKAGE/bad_nodes.txt"; }
outside() {
  bad_node "$1" 'llc_id|MPI_Init|MPIR_Init'
  say "$1: VASP was stopped from outside or did not start (node, MPI, memory; see $1/vasp.log). Submit this task again"; exit 1; }
problem() { say "$1: $2"; PROBLEMS="$PROBLEMS $1"; }
# large files that are no longer needed: always these fixed names, inside one calculation folder
no_output()   { ( cd "${1:?}" && rm -f OSZICAR OUTCAR STOPCAR vasp.log CONTCAR.sound ); }
no_potcar()   { ( cd "${1:?}" && rm -f POTCAR STOPCAR ); }
no_orbitals() { ( cd "${1:?}" && rm -f WAVECAR ); }
no_density()  { ( cd "${1:?}" && rm -f CHGCAR CHG ); }
no_locpot()   { ( cd "${1:?}" && rm -f LOCPOT ); }

# ---------------------------------------- what the output says
ended() { grep -aq "General timing" "$1/OUTCAR" 2>/dev/null; }
electrons() {  # electronic steps so far, and how far the number of electrons is from NELECT: in the last step, in the last but one, at most
  awk '/NELECT =/ && !n {n = $3} /^ *number of electron / {k++; b = a; a = $4 - n; if (a < 0) a = -a; if (a > m) m = a}
       END {printf "%d %.6f %.6f %.6f\n", k, a, b, m}' "$1/OUTCAR" 2>/dev/null; }
forces() { awk -f "$PACKAGE/forces.awk" "$1/OUTCAR" 2>/dev/null || echo 0 0 0 0; }     # finished ionic steps, first wrong one, sum of its forces, error of its electrons (only cells with more than 200 atoms are judged)
forces_ok() { forces "$1" | awk '{exit ($2 > 0)}'; }
sound() { ended "$1" && forces_ok "$1" && electrons "$1" | awk '{exit !($1 > 0 && $2 < 1e-3)}'; }        # ended by itself with the right number of electrons
scf_ok() { sound "$1" && grep -aq "aborting loop because EDIFF is reached" "$1/OUTCAR"; }
relaxed() { sound "$1" && grep -aq "reached required accuracy" "$1/OUTCAR"; }
vibration_ok() { sound "$1" && [ "$(grep -acE '^ *[0-9]+ f(/i|  )=' "$1/OUTCAR")" -ge 3 ]; }
energy() { grep -a "energy(sigma->0) =" "$1/OUTCAR" | tail -1 | awk '{print $NF}'; }
dense_ok() {   # converged, and the same energy as the step that made the charge density (up to now they agreed within 0.0013 eV)
  scf_ok "$1" && scf_ok 2_scf && echo "$(energy "$1") $(energy 2_scf)" | awk '{d = $1 - $2; exit !(d < 0.02 && d > -0.02)}'; }
hours_left() { squeue -h -j "${SLURM_JOB_ID:-0}" -o %L 2>/dev/null | awk -F'[-:]' 'NF == 4 {h = 24 * $1 + $2} NF == 3 {h = $1} NF && NF < 3 {h = 0} END {print (NR && $0 ~ /[0-9]/) ? int(h) : 999}'; }    # of this job; 999 = not known
ionic() { grep -c "F=" "$1/OSZICAR" 2>/dev/null; }                                       # finished ionic steps
whole() { [ -s "$1" ] && ! grep -aqiE '\*|nan' "$1" && [ "$(awk -v n="$ATOMS" 'NR > 8 && NR <= 8 + n && NF >= 3' "$1" | wc -l)" = "$ATOMS" ]; }   # complete structure file
inside() { grep -aEm 1 'internal error|EDWAV|EDDDAV|EDDIAG|EDDRMM|ZHEGV|ZPOTRF|ZTRTRI|LAPACK|BRMIX|FEXC|SETYLM|VERY BAD NEWS|fatal error in bracketing' "$1/vasp.log" 2>/dev/null; }      # prints VASP's own error message
differs() {    # first electronic step of run $2 with another energy than in run $1
  awk '$1 !~ /^[A-Z]+:$/ {next} FNR == NR {e[$2] = $3; next} {d = $3 - e[$2]; if (d < 0) d = -d; if (($2 in e) && (d > 1e-4 || $3 !~ /^[-+.0-9Ee]+$/)) {printf "electronic step %d differs from the first run by %.2g eV", $2, d; f = 1; exit}}
       END {exit !f}' "$1/OSZICAR" "$2/OSZICAR" 2>/dev/null; }
wrong() {      # prints why the electronic steps cannot come right any more; an error in a single step can still be repaired by VASP
  if [ $TWICE = yes ]; then                                                              # but not in the test of a large cell: there every step counts
    electrons "$1" | awk '$4 > 1e-3 {printf "the number of electrons is wrong by %g", $4; f = 1} END {exit !f}' && return 0
    [ -n "$FIRST_RUN" ] && differs "$FIRST_RUN" "$1" && return 0
  fi
  electrons "$1" | awk '$1 >= 9 && $2 > 1e-3 && $3 > 1e-3 {printf "the number of electrons is wrong by %g", $2; f = 1} END {exit !f}' && return 0
  awk -v n="$ATOMS" '$1 ~ /:$/ && $2 ~ /^[0-9]+$/ {k = $2; e = $3} END {if (k > 25 && (e > 0 || e < -27 * n)) {printf "the energy %s eV is impossible", e; exit 0}; exit 1}' "$1/OSZICAR" 2>/dev/null; }

# ---------------------------------------- one VASP run
run() {        # folder $1.  0: ended by itself; 1: VASP reported an error; 2: stopped here, the electronic steps went wrong; 3: stopped from outside; 4: an ionic step is wrong.  WHY = reason
  local d=${1:?} pid bad=0 t0=0 seen=0 n b s e; WHY=""
  no_output "$d"; [ -s "$d/WAVECAR" ] || no_orbitals "$d"; cp "$TOP/POTCAR" "$d/" || return 3          # an empty WAVECAR would switch off the delay steps
  ( cd "$d" && exec mpirun -np "$SLURM_NTASKS" $VASP > vasp.log 2>&1 ) & pid=$!
  while kill -0 $pid 2>/dev/null; do
    sleep "${POLL:-30}"
    if [ $bad = 0 ]; then
      if WHY=$(wrong "$d"); then bad=2
      elif [ $LARGE = yes ] && [ $TWICE = no ]; then
        read -r n b s e < <(forces "$d")
        if [ "$b" -gt 0 ]; then bad=4; WHY="ionic step $b is wrong: its forces add up to $s eV/A instead of 0, electrons off by $e"
        elif [ "$n" -gt $seen ] && whole "$d/CONTCAR"; then cp "$d/CONTCAR" "$d/CONTCAR.sound"; seen=$n; fi       # reached with right forces only
      fi
      [ $bad = 0 ] || { t0=$SECONDS; echo "LABORT = .TRUE." > "$d/STOPCAR"; say "$d: $WHY; stopping VASP"; }
    elif [ $((SECONDS - t0)) -gt "${PATIENCE:-14400}" ]; then              # one HSE06 step takes about 1 h
      kill $pid; no_potcar "$d"; no_orbitals "$d"; [ $bad = 2 ] && [ $LARGE = no ] && [ -s "$d/minimiser" ] && failed "$d" "$(cat "$d/minimiser")"
      say "$d: VASP does not stop; ending the job, submit this task again"; exit 1
    fi
  done
  wait $pid; no_potcar "$d"
  [ $bad = 0 ] || return $bad
  [ $TWICE = yes ] || forces_ok "$d" || { WHY="ionic step $(forces "$d" | cut -d' ' -f2) is wrong"; say "$d: $WHY"; return 4; }
  ended "$d" && return 0
  WHY=$(inside "$d") && return 1
  return 3; }
keep() {       # put the output of the last run in folder $1 aside
  local d=${1:?} k=1 f; [ -e "$d/OUTCAR" ] || return 0
  while [ -e "$d/run_$k" ]; do k=$((k + 1)); done; mkdir "$d/run_$k"
  for f in OUTCAR OSZICAR vasp.log; do [ -e "$d/$f" ] && mv "$d/$f" "$d/run_$k/"; done
  cp -p "$d/INCAR" "$d/POSCAR" "$d/run_$k/"; }

# ---------------------------------------- large cells: how the processes exchange data, and does the same input give the same result twice?
SETTINGS="shm psm2 shm_noscalapack psm2_noscalapack"                       # tried in this order; all on one node
setting() {    # Intel's shared memory or the Omni-Path library; orbitals orthonormalised with or without ScaLAPACK
  export I_MPI_DEBUG=5; PARALLEL='KPAR = 4|NCORE = 4'                       # vasp.log then begins with what MPI really used
  case $1 in shm*) export I_MPI_FABRICS=shm; unset I_MPI_SHM;; psm2*) export I_MPI_FABRICS=ofi I_MPI_SHM=off;; esac
  case $1 in *_noscalapack) PARALLEL="$PARALLEL|LSCALAPACK = .FALSE.";; esac; }
reproducible() {       # folder $1 = first step.  0: 0_repeat/setting holds the first setting with which both runs agree; every step uses it
  local from=${1:?} t=0_repeat s r d why rc later="" TWICE=yes FIRST_RUN; mkdir -p $t
  [ -s $t/setting ] && { setting "$(cat $t/setting)"; return 0; }
  for s in $SETTINGS; do
    grep -q "^$s:" $t/result.txt 2>/dev/null && continue                    # did not pass in an earlier job
    setting $s; FIRST_RUN=""
    for r in a b; do
      d=$t/$s/$r; mkdir -p $d; rc=0
      if ! ended $d; then
        cp "$from/POSCAR" "$from/KPOINTS" $d/; no_orbitals $d
        { grep -vE '^ *(ALGO|TIME|NELM|NELMIN|NELMDL|ISTART|ICHARG|EDIFF|EDIFFG|IBRION|NFREE|NSW|POTIM|ISIF|LATTICE_CONSTRAINTS|LWAVE|LCHARG|LVHAR|LORBIT|KPAR|NCORE|LSCALAPACK) *=' "$from/INCAR"
          printf 'ALGO = Normal\nNELM = 12\nEDIFF = 1E-9\nIBRION = -1\nNSW = 0\nLCHARG = .FALSE.\nLWAVE = %s\n' "$([ $r = a ] && echo .TRUE. || echo .FALSE.)"; echo "$PARALLEL" | tr '|' '\n'; } > $d/INCAR
        say "$d: 12 electronic steps"; run $d; rc=$?
      fi
      why=$(wrong $d) || { why=""; ended $d || why=$(inside $d) || why="VASP did not start or was stopped"; }
      [ -n "$why" ] && break
      FIRST_RUN=$d
    done
    if [ $rc = 3 ]; then                                                    # the node, the memory or the setting?  Now the next setting; if none passes, this one again in the next job
      bad_node $d llc_id || echo "$SLURM_JOB_NODELIST" >> $t/$s/stopped.txt
      [ "$(cat $t/$s/stopped.txt 2>/dev/null | wc -l)" -lt 2 ] && { say "$d: $why (see vasp.log there)"; later=$d; continue; }
    fi
    if [ -z "$why" ]; then
      echo "$s: passed, the same energies in both runs, $(grep -a 'LOOP:' $t/$s/b/OUTCAR | awk '{t += $NF; n++} END {printf "%.0f", n ? t / n : 0}') s per electronic step" >> $t/result.txt; echo $s > $t/setting
      [ -e "$from/OUTCAR" ] || [ ! -s $t/$s/a/WAVECAR ] || mv $t/$s/a/WAVECAR "$from/"      # good orbitals: the relaxation goes on from them
    else echo "$s: failed, run $r: $why" >> $t/result.txt; fi
    say "$(tail -1 $t/result.txt)"; no_orbitals $t/$s/a; [ -d $t/$s/b ] && no_orbitals $t/$s/b
    [ -z "$why" ] && return 0
  done
  [ -n "$later" ] && { say "VASP did not start or was stopped with some settings ($later/vasp.log). Submit this task again"; exit 1; }
  return 1; }

# ---------------------------------------- electronic minimisers
use() {        # write minimiser $2 into the INCAR of folder $1; INCAR.given keeps the file as delivered
  local d=${1:?} t tags='ALGO|TIME|NELMDL'
  case $2 in
    normal) t="ALGO = Normal";;  all) t="ALGO = All|TIME = 0.2";;  fast) t="ALGO = Fast";;  hse) t="ALGO = All|TIME = 0.4";;  damped) t="ALGO = Damped|TIME = 0.4";;
  esac
  [ -n "$PARALLEL" ] && { t="$t|$PARALLEL"; tags="$tags|KPAR|NCORE|LSCALAPACK"; }
  [ -e "$d/INCAR.given" ] || cp "$d/INCAR" "$d/INCAR.given"
  { grep -vE "^ *($tags) *=" "$d/INCAR.given"; echo "$t" | tr '|' '\n'; } > "$d/INCAR"; echo "$2" > "$d/minimiser"; }
failed() { echo "$2" >> "$1/failed"; say "$1: $2 did not work"; }
next() { local s; for s in $2; do grep -qx "$s" "$1/failed" 2>/dev/null || { echo "$s"; return 0; }; done; return 1; }    # first of list $2 that has not failed yet
orbitals() {   # starting orbitals of folder $1: its own, else $2 (converged on the same mesh), else VASP takes random numbers
  [ -s "$1/WAVECAR" ] || [ -z "$2" ] || [ ! -s "$2" ] || cp "$2" "$1/WAVECAR"; }

# ---------------------------------------- a step until it is finished
chance() { [ $LARGE = yes ] && case $1 in 1 | 2 | 4) true;; *) false;; esac; }       # large cells: such an error comes by chance, the minimiser is not to blame
again() {      # so the calculation is repeated without its orbitals.  With the 5th error in one folder the setting is given up; the next job tests the next one
  local s f k; s=$(cat 0_repeat/setting); f=$1/repeats_$s.txt; no_orbitals "$1"
  echo "$(date '+%F %T')  $WHY" >> "$f"; k=$(wc -l < "$f"); [ "$k" -le "${REPEATS:-4}" ] && return 0
  echo "$s: failed later, $k errors in $1" >> 0_repeat/result.txt; mv 0_repeat/setting 0_repeat/$s/given_up
  say "$1: went wrong $k times although the setting $s had passed the test. Submit this task again, it will test the next setting"; exit 1; }
earlier() {    # output of a job before this one: if VASP itself went wrong, that minimiser does not get another try
  local d=${1:?} s; [ -e "$d/OUTCAR" ] || return 0
  s=$(cat "$d/minimiser" 2>/dev/null)
  if [ $LARGE = yes ] && { ! forces_ok "$d" || wrong "$d" || inside "$d"; } > /dev/null; then no_orbitals "$d"
  elif [ -n "$s" ] && { ended "$d" || inside "$d" || wrong "$d"; } > /dev/null; then failed "$d" "$s"; no_orbitals "$d"; fi
  keep "$d"; }
static() {     # folder $1, minimisers $2 in this order, $3 = WAVECAR to start from, $4 = test that the step is finished
  local d=${1:?} seed=${3:-} ok=${4:-scf_ok} s rc
  $ok "$d" && return 0
  earlier "$d"
  while s=$(next "$d" "$2"); do
    use "$d" "$s"; orbitals "$d" "$seed"; say "$d: start ($s)"; run "$d"; rc=$?
    $ok "$d" && return 0
    [ $rc = 3 ] && outside "$d"
    if chance $rc; then keep "$d"; again "$d"; seed=""; continue; fi
    { [ $rc = 0 ] && sound "$d"; } || no_orbitals "$d"                      # not converged, but sound: the next minimiser goes on from here
    failed "$d" "$s"; keep "$d"
  done
  return 1; }
go_on() {      # folder $1: put the last run aside and continue from its last structure; if an ionic step is wrong, from the last one before it
  local n b c=CONTCAR; [ -e "$1/OUTCAR" ] || return 0
  n=$(ionic "$1"); b=$(forces "$1" | cut -d' ' -f2); [ "$b" -gt 0 ] && { c=CONTCAR.sound; no_orbitals "$1"; }
  keep "$1"; [ "${n:-0}" -gt 0 ] && whole "$1/$c" && cp "$1/$c" "$1/POSCAR"; return 0; }
relax() {      # folder $1, minimisers $2, $3 = WAVECAR to start from; at most 15 runs, each from the last sound structure of the run before
  local d=${1:?} seed=${3:-} s rc n try
  for try in $(seq 1 "${MAXRUN:-15}"); do
    relaxed "$d" && return 0
    go_on "$d"
    s=$(next "$d" "$2") || return 1
    use "$d" "$s"; orbitals "$d" "$seed"; say "$d: run $try ($s)"; run "$d"; rc=$?
    relaxed "$d" && return 0
    [ $rc = 3 ] && outside "$d"
    n=$(ionic "$d"); say "$d: run $try stopped after ${n:-0} ionic steps"
    if [ $rc = 2 ] || [ "${n:-0}" = 0 ]; then no_orbitals "$d"; seed=""; fi
    if chance $rc; then seed=""; again "$d"; elif [ "${n:-0}" = 0 ]; then failed "$d" "$s"; fi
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
  ATOMS=$(awk 'NR == 7 {for (i = 1; i <= NF; i++) n += $i; print n}' "$first/POSCAR"); [ "$ATOMS" -gt 200 ] && LARGE=yes
  [ -s POTCAR ] || { say "POTCAR missing: run 1_prepare.sh first"; exit 1; }
  SCF="normal all"; MOVE="normal all"; DENSE="normal fast"; VIB="normal all"
  HSE_HOURS=54; [ "$ATOMS" -lt 100 ] && HSE_HOURS=12                    # up to 47 h with 122 atoms, 8 h with 61
  say "$(basename "$TOP"): $ATOMS atoms"
  if [ $LARGE = yes ]; then
    reproducible "$first" || { say "no setting passed the repeat test (0_repeat/result.txt). Do not submit again; send the results"; exit 1; }
    say "setting $(cat 0_repeat/setting), one node"
  fi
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
