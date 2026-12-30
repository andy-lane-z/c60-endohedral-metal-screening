# shared by the scripts 1 to 4; not meant to be run by itself
export LC_ALL=C.UTF-8 2>/dev/null
cd "$(dirname "${BASH_SOURCE[0]}")" || exit 1
TASKS=$(ls -d [0-9][0-9]_*/ 2>/dev/null | tr -d /)
[ -n "$TASKS" ] || { echo "这里没有任务文件夹。请在压缩包解压出来的文件夹里运行"; exit 1; }
ORDER="41 35 36 37 38 32 33 34 28 30 09 10 19 26 17 15 23 18 16 24 13 11 25 14 12 27"       # of submission: does Sc stay, short tasks, long tasks, large cells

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
done_of() { local s n=0 k=0; for s in $(steps "$1"); do n=$((n + 1)); step_ok "$1/$s" && k=$((k + 1)); done; echo "$k/$n"; }      # "3/14" = 3 of 14 calculations are finished
job_name() { sed -n 's/^#SBATCH -J *//p' "$1/run.slurm"; }
large() { [ -s "$1/1_relax/POSCAR" ] && [ "$(awk 'NR == 7 {for (i = 1; i <= NF; i++) n += $i; print n}' "$1/1_relax/POSCAR")" -gt 200 ]; }
tested() { [ -s "$1/0_repeat/setting" ]; }                                               # large cells: the same input gave the same energies twice
last_line() { local f; f=$(ls -t "$1"/*.out 2>/dev/null | head -1); [ -n "$f" ] && tail -1 "$f"; }
gave_up() { last_line "$1" | grep -q "Do not submit again" || [ "$(cat "$1/JOBS" 2>/dev/null | wc -l)" -ge 8 ]; }      # nothing left to try, or submitted 8 times
numbers() { local d; for d in "$@"; do echo "${d%%_*}"; done | sort -u | xargs; }          # 17_Ba_qHP_25pct 09_... -> 09 17

# ---------------------------------------- the queue
queue() {                       # QUEUED = my jobs, "number name state".  A job that was just stopped (CG) still writes its files: wait up to two minutes for it
  local i names; names=" $(sed -n 's/^#SBATCH -J *//p' [0-9][0-9]_*/run.slurm | tr '\n' ' ') "
  for i in $(seq 0 24); do
    QUEUED=$(squeue -h -u "$(id -un)" -o '%i %j %t' 2>/dev/null) || { echo "squeue 没有回应，不知道哪些作业还在，所以什么也没有做。过几分钟再运行一次"; exit 1; }
    echo "$QUEUED" | awk -v names="$names" '$3 == "CG" && index(names, " " $2 " ") {f = 1} END {exit !f}' || return 0
    [ "$i" = 0 ] && echo "有作业刚停掉，等它退出队列（最多两分钟）……"; [ "$i" = 24 ] || sleep "${PAUSE:-5}"
  done; }
jobs_of() { echo "$QUEUED" | awk -v n="$(job_name "$1")" '$2 == n {print $1}'; }          # also jobs with the same name from an older package
queued() { [ -n "$(jobs_of "$1")" ]; }
foreign() { jobs_of "$1" | grep -vxF -f <(awk '{print $NF}' "$1/JOBS" 2>/dev/null); }     # only those that were submitted from another folder

# ---------------------------------------- what was calculated in older packages
# old_folders.txt, written by 1_prepare.sh: a line "task folder" for every older folder whose results are still to be copied here.  The older folders are never changed
old_folder() { awk -v d="$1" '$1 == d {sub(/^[^ ]+ /, ""); print; exit}' old_folders.txt 2>/dev/null; }
given() { if [ -e "$1/INCAR.given" ]; then echo "$1/INCAR.given"; else echo "$1/INCAR"; fi; }      # as delivered: the driver may have written another minimiser into INCAR
same_inputs() {                 # does folder $1 have the same steps with the same settings as the task $2 of this package?
  local f s; cmp -s "$1/steps.txt" "$2/steps.txt" || return 1
  while read -r f; do s=${f#"$2"/}; s=${s%/INCAR}
    cmp -s "$(given "$1/$s")" "$(given "$2/$s")" && cmp -s "$1/$s/KPOINTS" "$2/$s/KPOINTS" || return 1
  done < <(find "$2" -name INCAR); }
adopt() {                       # old folder $1 with the same inputs -> task $2, complete with unfinished steps, as if it had always been here
  local o=${1:?} d=${2:?}; rm -rf "part_$d"
  cp -rp "$o" "part_$d" && cp -p "$d/run.slurm" "$d/POTCAR_SPEC" "part_$d/" || { rm -rf "part_$d"; echo "$d：没能从 $o 复制过来（磁盘满了？）。先不提交，解决以后再运行一次"; return 1; }
  find "part_$d" \( -name POTCAR -o -name STOPCAR \) -delete; [ ! -e "$d/POTCAR" ] || cp -p "$d/POTCAR" "part_$d/" || return 1
  mv "$d" "given_$d" && mv "part_$d" "$d" && rm -rf "given_$d" && echo "$d：从旧文件夹接过来，已经算完 $(done_of "$d") 步"; }
bring() { local f; mkdir -p "$2"; for f in "$1"/*; do case ${f##*/} in POTCAR* | STOPCAR) ;; *) [ -f "$f" ] && cp -p "$f" "$2/";; esac; done; }        # $1 -> $2
whole() { [ -s "$1" ] && ! grep -aqiE '\*|nan' "$1" && [ "$(sed -n 6,7p "$1" | xargs)" = "$(sed -n 6,7p "$2" | xargs)" ] &&
  [ "$(awk 'NR == 7 {for (i = 1; i <= NF; i++) n += $i} NR > 8 && NR <= 8 + n && NF >= 3 {k++} END {print (k == n)}' "$1")" = 1 ]; }      # complete, same atoms as $2
take() {                        # old folder $1 with other steps or settings -> task $2: only the finished steps, and the last structure of a relaxation
  local o=$1 d=$2 s p from n got=""
  for s in '1_relax:1_relax' '1b_spin:1b_spin' '2_scf:2_scf' '[34]_dense*:3_dense' '4_vibration:4_vibration' '[45]_hse*:5_hse_gap'; do
    from=$(ls -d "$o"/${s%:*} 2>/dev/null | head -1); s=${s#*:}
    [ -d "$d/$s" ] && [ -n "$from" ] && step_ok "$from" && ! step_ok "$d/$s" || continue
    [ "$s" = 1_relax ] || [ ! -d "$d/1_relax" ] || cmp -s "$o/1_relax/CONTCAR" "$d/1_relax/CONTCAR" || continue      # belongs to another relaxed structure
    bring "$from" "$d/$s" && got="$got $s"
  done
  if [ -d "$d/1_relax" ] && [ ! -e "$d/1_relax/OUTCAR" ]; then                         # not finished, but sound: go on from the last structure
    n=$(ionic "$o/1_relax"); p=$(cut -d' ' -f1 "$d/1_relax/start_from.txt" 2>/dev/null)
    if [ "$n" -gt "${p:-0}" ] && electrons_ok "$o/1_relax" && whole "$o/1_relax/CONTCAR" "$d/1_relax/POSCAR"; then
      cp "$o/1_relax/CONTCAR" "$d/1_relax/POSCAR"; echo "$n ionic steps in $o/1_relax" > "$d/1_relax/start_from.txt"
      got="$got 1_relax（算了 $n 步，从最后的结构继续）"; fi
  fi
  if [ -s "$d/6_strain/points.txt" ]; then
    n=0; p=$o; [ -d "$o/6_strain" ] && p=$o/6_strain
    for from in "$p"/eps_0 "$p"/[xy]_[mp]*pct; do
      s=6_strain/${from##*/}; step_ok "$from/1_relax" && ! step_ok "$d/$s/2_static" || continue
      if step_ok "$from/2_static"; then bring "$from/1_relax" "$d/$s/1_relax"; bring "$from/2_static" "$d/$s/2_static"; n=$((n + 1)); grep -qx "${from##*/}" "$d/6_strain/points.txt" || echo "${from##*/}" >> "$d/6_strain/points.txt"
      elif [ -d "$d/$s" ] && ! step_ok "$d/$s/1_relax"; then bring "$from/1_relax" "$d/$s/1_relax"; fi
    done
    [ $n -gt 0 ] && got="$got $n 个应变点"
  fi
  [ -z "$got" ] || echo "$d：从更早的包接过来$got"; }
catch_up() {                    # copy the older results of every task whose old job is no longer in the queue
  local d o keep=""; [ -s old_folders.txt ] || return 0
  while read -r d o; do
    [ -d "$d" ] && [ -n "$o" ] || continue
    if [ -n "$(foreign "$d")" ]; then keep="$keep$d $o
"
    elif [ ! -d "$o" ]; then echo "$d：旧文件夹 $o 不见了，里面的结果接不过来"
    elif [ -z "$(find "$d" -name OUTCAR | head -1)" ] && same_inputs "$o" "$d"; then adopt "$o" "$d" || keep="$keep$d $o
"
    elif ! large "$d"; then take "$o" "$d"; fi                                             # forces of large cells from older packages are not reliable
  done < old_folders.txt
  printf '%s' "$keep" > old_folders.txt; }

pick() {                        # "17 10" or "all" -> folder names
  local a n; [ "$1" = all ] && { echo "$TASKS"; return; }
  for a in "$@"; do n=$(echo "$TASKS" | grep "^$a") || { echo "没有这个任务：$a" >&2; exit 1; }; echo "$n"; done; }
