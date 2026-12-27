# shared by the scripts 0 to 4; not meant to be run by itself
export LC_ALL=C.UTF-8 2>/dev/null
cd "$(dirname "${BASH_SOURCE[0]}")" || exit 1
TASKS=$(ls -d [0-9][0-9]_*/ | tr -d /)
steps() {                       # calculation folders of a task, one per line
  local s p
  for s in $(cat "$1/steps.txt"); do
    if [ -e "$1/NOT_NEEDED" ]; then case $s in 1_relax | 1b_spin) echo "$s";; esac; continue; fi
    if [ "$s" != 6_strain ]; then echo "$s"; continue; fi
    [ -e "$1/6_strain/SKIP" ] && continue
    if [ -s "$1/6_strain/points.txt" ]; then for p in $(cat "$1/6_strain/points.txt"); do echo "6_strain/$p/1_relax"; echo "6_strain/$p/2_static"; done; else echo 6_strain; fi
  done; }
finished() { grep -aq "General timing" "$1/OUTCAR" 2>/dev/null; }
electrons_ok() { awk '/NELECT =/ && !n {n = $3} /^ *number of electron / {a = $4 - n} END {exit !(n > 0 && a < 1e-3 && a > -1e-3)}' "$1/OUTCAR"; }
step_ok() {                     # finished, converged, right number of electrons?
  finished "$1" && electrons_ok "$1" || return 1
  case $1 in
    *1_relax) grep -aq "reached required accuracy" "$1/OUTCAR";;
    *_vibration) [ "$(grep -acE '^ *[0-9]+ f(/i|  )=' "$1/OUTCAR")" -ge 3 ];;
    *) grep -aq "aborting loop because EDIFF is reached" "$1/OUTCAR";;
  esac; }
task_ok() { local s; for s in $(steps "$1"); do step_ok "$1/$s" || return 1; done; }
job_name() { sed -n 's/^#SBATCH -J *//p' "$1/run.slurm"; }
queued() {                      # the job of this folder, or one with the same name from an older package, is in the queue
  [ -s "$1/JOBID" ] && [ -n "$(squeue -h -j "$(cat "$1/JOBID")" 2>/dev/null)" ] && return 0
  squeue -h -u "$(id -un)" -o %j 2>/dev/null | grep -qxF "$(job_name "$1")"; }
pick() {                        # "01 03" or "all" -> folder names
  local a n; [ "$1" = all ] && { echo "$TASKS"; return; }
  for a in "$@"; do n=$(echo "$TASKS" | grep "^$a") || { echo "没有这个任务：$a" >&2; exit 1; }; echo "$n"; done; }
