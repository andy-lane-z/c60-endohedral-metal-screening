# shared by the scripts 0 to 4; not meant to be run by itself
export LC_ALL=C.UTF-8 2>/dev/null
cd "$(dirname "${BASH_SOURCE[0]}")" || exit 1
TASKS=$(ls -d [0-9][0-9]_*/ 2>/dev/null | tr -d /)
[ -n "$TASKS" ] || { echo "这里没有任务文件夹。请在放 17_Ba_qHP_25pct 等文件夹的地方解压和运行"; exit 1; }
ORDER="17 39 41 40 08 31 35 36 37 38 32 33 34 28 30 09 10 19 26 18 15 16 13 14 11 12 25 27 23 24"       # of submission: test of the large cells, short tasks, long tasks, large cells
GATE=17                         # the other cells with more than 200 atoms wait until this one has passed its repeat test

# ---------------------------------------- one calculation
steps() {                       # calculation folders of a task, one per line
  local s p
  for s in $(cat "$1/steps.txt"); do
    if [ -e "$1/NOT_NEEDED" ]; then case $s in 1_relax | 1b_spin) echo "$s";; esac; continue; fi
    if [ "$s" != 6_strain ]; then echo "$s"; continue; fi
    [ -e "$1/6_strain/SKIP" ] && continue
    if [ -s "$1/6_strain/points.txt" ]; then for p in $(cat "$1/6_strain/points.txt"); do echo "6_strain/$p/1_relax"; echo "6_strain/$p/2_static"; done; else echo 6_strain; fi
  done; }
finished() { grep -aq "General timing" "$1/OUTCAR" 2>/dev/null; }
electrons_ok() { awk '/NELECT =/ && !n {n = $3} /^ *number of electron / {a = $4 - n; k++} END {exit !(n > 0 && k > 0 && a < 1e-3 && a > -1e-3)}' "$1/OUTCAR" 2>/dev/null; }
forces_ok() { awk -f forces.awk "$1/OUTCAR" 2>/dev/null | awk '{exit ($2 > 0)}'; }         # judges only cells with more than 200 atoms
step_ok() {                     # finished, converged, right number of electrons, right forces?
  finished "$1" && electrons_ok "$1" && forces_ok "$1" || return 1
  case $1 in
    *1_relax) grep -aq "reached required accuracy" "$1/OUTCAR";;
    *_vibration) [ "$(grep -acE '^ *[0-9]+ f(/i|  )=' "$1/OUTCAR")" -ge 3 ];;
    *) grep -aq "aborting loop because EDIFF is reached" "$1/OUTCAR";;
  esac; }
ionic() { cat "$1/OSZICAR" "$1"/run_*/OSZICAR 2>/dev/null | grep -c "F="; }             # finished ionic steps, all runs

# ---------------------------------------- one task
task_ok() { local s; for s in $(steps "$1"); do step_ok "$1/$s" || return 1; done; }
job_name() { sed -n 's/^#SBATCH -J *//p' "$1/run.slurm"; }
large() { [ -s "$1/1_relax/POSCAR" ] && [ "$(awk 'NR == 7 {for (i = 1; i <= NF; i++) n += $i; print n}' "$1/1_relax/POSCAR")" -gt 200 ]; }
old_input() { large "$1" && ! grep -q '^#SBATCH -N 1$' "$1/run.slurm"; }                 # a large cell that would still run on two nodes
works() { [ -s "$1/0_repeat/setting" ]; }                                                # the same input gave the same energies twice
last_line() { local f; f=$(ls -t "$1"/*.out 2>/dev/null | head -1); [ -n "$f" ] && tail -1 "$f"; }
gave_up() { last_line "$1" | grep -q "Do not submit again" || [ "$(cat "$1/JOBS" 2>/dev/null | wc -l)" -ge 8 ]; }      # nothing left to try, or submitted 8 times

# ---------------------------------------- the queue
queue() { QUEUED=$(squeue -h -u "$(id -un)" -o '%i %j' 2>/dev/null) || { echo "squeue 没有回应，不知道哪些作业还在，所以什么也没有做。过几分钟再运行一次"; exit 1; }; }
jobs_of() { echo "$QUEUED" | awk -v n="$(job_name "$1")" '$2 == n {print $1}'; }          # also a job with the same name from an older package
queued() { [ -n "$(jobs_of "$1")" ]; }

pick() {                        # "17 10" or "all" -> folder names
  local a n; [ "$1" = all ] && { echo "$TASKS"; return; }
  for a in "$@"; do n=$(echo "$TASKS" | grep "^$a") || { echo "没有这个任务：$a" >&2; exit 1; }; echo "$n"; done; }
