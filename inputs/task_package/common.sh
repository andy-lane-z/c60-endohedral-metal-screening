# shared by the four scripts; not meant to be run by itself
export LC_ALL=C.UTF-8 2>/dev/null
cd "$(dirname "${BASH_SOURCE[0]}")" || exit 1
TASKS=$(ls -d [0-9][0-9]_*/ | tr -d /)
POINTS="eps_0 x_m1.0pct x_m0.5pct x_p0.5pct x_p1.0pct y_m1.0pct y_m0.5pct y_p0.5pct y_p1.0pct"
steps() {                       # calculation folders of a task
  [ -s "$1/steps.txt" ] && { cat "$1/steps.txt"; return; }
  case $1 in *_DPT_*) for e in $POINTS; do echo "$e/1_relax $e/2_static"; done;; *_hessian_*) echo vasp;; *_fill_*) echo "1_relax 2_scf 3_dense_dos_boltztrap"; [ -d "$1/4_hse_gap" ] && echo 4_hse_gap;; *) if [ -d "$1/1_scf" ]; then echo "1_scf 2_dos"; else echo "1b_scf_algo_all 2_dos"; fi;; esac; }
finished() { grep -aq "General timing" "$1/OUTCAR" 2>/dev/null; }
step_ok() {                     # finished and converged?
  finished "$1" || return 1
  case $1 in
    */1_relax) grep -aq "reached required accuracy" "$1/OUTCAR";;
    */vasp) [ "$(grep -acE '^ *[0-9]+ f(/i|  )=' "$1/OUTCAR")" -ge 3 ];;
    */1_scf) grep -aq "aborting loop because EDIFF is reached" "$1/OUTCAR" || { [ -d "$1/../1b_scf_algo_all" ] && step_ok "$1/../1b_scf_algo_all"; };;
    *) grep -aq "aborting loop because EDIFF is reached" "$1/OUTCAR";;
  esac; }
task_ok() { local s; for s in $(steps "$1"); do step_ok "$1/$s" || return 1; done; }
queued() { [ -s "$1/JOBID" ] && [ -n "$(squeue -h -j "$(cat "$1/JOBID")" 2>/dev/null)" ]; }
pick() {                        # "01 03" or "all" -> folder names
  local a n; [ "$1" = all ] && { echo "$TASKS"; return; }
  for a in "$@"; do n=$(echo "$TASKS" | grep "^$a") || { echo "没有这个任务：$a" >&2; exit 1; }; echo "$n"; done; }
