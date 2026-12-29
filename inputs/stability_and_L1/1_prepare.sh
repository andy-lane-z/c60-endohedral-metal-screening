#!/bin/bash
# 第一步，只需运行一次：bash 1_prepare.sh
# 1. 停掉旧文件夹里大晶胞的作业（用 2 个节点算的受力不可靠）。小晶胞的旧作业留着继续算
# 2. 从旧文件夹拿 POTCAR，接过小晶胞已经算完的部分。还在算的，算完以后 2_submit.sh 会接过来。旧文件夹里的文件都不改动
# 3. 检查输入
# 旧文件夹不在这个文件夹旁边时：  OLD=/放旧文件夹的地方 bash 1_prepare.sh
# 没有旧文件夹，全部从头算时：    POTDIR=/你的路径/potpaw_PBE bash 1_prepare.sh
. "$(dirname "$0")/common.sh"
[ -z "${POTDIR:-}" ] || [ -d "$POTDIR" ] || { echo "没有这个赝势库文件夹：$POTDIR"; exit 1; }
[ -d "${OLD:=..}" ] || { echo "没有这个文件夹：$OLD"; exit 1; }
here=$(pwd -P); OLD=$(cd "$OLD" && pwd -P)
queue

# ---------------------------------------- folders of the same tasks in older packages: where the jobs in the queue run, and everything in $OLD
echo "在 $OLD 里找旧文件夹……"
names=$(for d in $TASKS; do echo "$(job_name "$d") $d"; done; echo "C60_Ba_qHP_50pct $(echo "$TASKS" | grep Ba_qHP_50pct)")
found=$({ squeue -h -u "$(id -un)" -o %Z 2>/dev/null; timeout 600 find "$OLD" -maxdepth 4 -path "$here" -prune -o -name run.slurm -print 2>/dev/null | sed 's|/run\.slurm$||'; } |
  while read -r o; do [ -s "$o/run.slurm" ] && o=$(cd "$o" && pwd -P) && case $o in "$here"/*) ;; *) echo "$o";; esac; done | sort -u |
  while read -r o; do d=$(echo "$names" | awk -v n="$(job_name "$o")" 'n != "" && $1 == n {print $2; exit}'); [ -n "$d" ] && echo "$d $o"; done)
list=""
while read -r d o; do
  [ -n "$o" ] && [ ! -e "$d/JOBS" ] || continue                                           # submitted from here, or copied before
  if same_inputs "$o" "$d"; then kind=1; elif large "$d"; then continue; else kind=2; fi     # first the package before this one, then still older ones
  n=$(find "$o" -name OUTCAR | wc -l); [ "$n" -gt 0 ] || [ -n "$(foreign "$d")" ] || continue
  list="$list$kind $((100000 - n)) $d $o
"
done <<< "$found"
printf '%s' "$list" | sort | cut -d' ' -f3- > old_folders.txt
while read -r d o; do [ -n "$o" ] && [ -s "${o%/*}/bad_nodes.txt" ] && cat "${o%/*}/bad_nodes.txt"; done <<< "$found" | sort -u >> bad_nodes.txt

# ---------------------------------------- large cells: stop the old jobs
ids=""
for d in $TASKS; do
  large "$d" && [ -z "$(old_folder "$d")" ] || continue                                   # in old_folders.txt: a job with the settings of this package, it may go on
  j=$(foreign "$d" | xargs); [ -n "$j" ] || continue
  if scancel $j; then echo "$d：停掉旧作业 $j"; ids="$ids $j"; else echo "$d：旧作业 $j 没有停掉，请手动运行 scancel $j"; fi
done
for i in 1 2 3; do
  [ -n "$ids" ] || break
  sleep "${PAUSE:-5}"; queue; left=""; for j in $ids; do echo "$QUEUED" | grep -q "^$j " && left="$left $j"; done; ids=$left       # queue waits for them
done
[ -z "$ids" ] || echo "作业$ids 还没有退出队列。过几分钟再运行一次 bash 1_prepare.sh"

# ---------------------------------------- POTCAR and inputs
title() { case $1 in                                    # the potentials of the finished calculations
  C) echo "PAW_PBE C 08Apr2002";;          Li) echo "PAW_PBE Li 17Jan2003";;        Na) echo "PAW_PBE Na 08Apr2002";;
  K_sv) echo "PAW_PBE K_sv 06Sep2000";;    Rb_sv) echo "PAW_PBE Rb_sv 06Sep2000";;  Cs_sv) echo "PAW_PBE Cs_sv 08Apr2002";;
  Ca_sv) echo "PAW_PBE Ca_sv 06Sep2000";;  Sr_sv) echo "PAW_PBE Sr_sv 07Sep2000";;  Ba_sv) echo "PAW_PBE Ba_sv 06Sep2000";;
  Sc_sv) echo "PAW_PBE Sc_sv 07Sep2000";;  Y_sv) echo "PAW_PBE Y_sv 25May2007";;    esac; }
titles() { grep -a "TITEL" "$1" 2>/dev/null | sed 's/.*= *//;s/ *$//'; }
declare -A pot own                                      # a POTCAR in an older folder for these titles, for this task
while read -r d o; do [ -n "$o" ] && t=$(titles "$o/POTCAR") && [ -n "$t" ] && { pot[$t]=$o/POTCAR; own[$d]=$o/POTCAR; }; done <<< "$found"
bad=0; good=0; none=0
for d in $TASKS; do
  msg=""; want=$(for p in $(cat "$d/POTCAR_SPEC"); do title "$p"; done); : > "$d/POTCAR.new"
  if [ -n "${POTDIR:-}" ]; then
    for p in $(cat "$d/POTCAR_SPEC"); do f=$POTDIR/$p/POTCAR; if [ -s "$f" ]; then cat "$f" >> "$d/POTCAR.new"; else msg="$msg 找不到 $f；"; fi; done
    [ -z "$msg" ] && [ "$(titles "$d/POTCAR.new")" != "$want" ] && msg=" 赝势版本与之前的计算不同：$(titles "$d/POTCAR.new" | xargs)；"
  elif [ "$(titles "$d/POTCAR")" = "$want" ]; then cp "$d/POTCAR" "$d/POTCAR.new"         # from a run of this script before
  elif [ -n "${pot[$want]:-}" ]; then cp "${pot[$want]}" "$d/POTCAR.new" || msg=" 没能复制 ${pot[$want]}；"
  elif [ -n "${own[$d]:-}" ]; then msg=" ${own[$d]} 的版本与之前的计算不同：$(titles "${own[$d]}" | xargs)；"
  else msg=" 没有 POTCAR；"; none=$((none + 1)); fi
  for s in $(steps "$d"); do
    [ "$s" = 6_strain ] && continue                    # written by the job itself
    for f in INCAR KPOINTS POSCAR; do [ -s "$d/$s/$f" ] || msg="$msg 缺 $s/$f；"; done
    [ "$(sed -n 6p "$d/$s/POSCAR" | xargs)" = "$(sed 's/_sv//' "$d/POTCAR_SPEC" | xargs)" ] || msg="$msg $s/POSCAR 的元素顺序与 POTCAR 不符；"
  done
  if [ -z "$msg" ]; then mv "$d/POTCAR.new" "$d/POTCAR"; good=$((good + 1)); else ( cd "$d" && rm -f POTCAR.new ); [ "$msg" = " 没有 POTCAR；" ] || echo "$d：有问题 ——$msg"; bad=1; fi
done
if [ $none -gt 0 ]; then
  echo "$none 个任务没有 POTCAR：在 $OLD 里没有找到它们的旧文件夹。旧文件夹在别处时，运行（换成实际路径）："
  echo "    OLD=/放旧文件夹的地方 bash 1_prepare.sh"
  echo "没有旧文件夹、要从头算时："
  echo "    POTDIR=/你的路径/potpaw_PBE bash 1_prepare.sh"
fi

# ---------------------------------------- finished work
catch_up
wait=""; lost=""
for d in $TASKS; do [ -n "$(foreign "$d")" ] || continue; if [ -n "$(old_folder "$d")" ]; then wait="$wait $d"; elif ! large "$d"; then lost="$lost $d"; fi; done
echo
[ -z "$wait" ] || echo "还在旧文件夹里排队或在算的 $(echo $wait | wc -w) 个留着继续：$(numbers $wait)。算完由 2_submit.sh 接过来，在那以前旧文件夹不要删"
[ -z "$lost" ] || echo "这些任务的旧作业还在队列里，但没有找到它们的文件夹：$(numbers $lost)。请运行 OLD=/放旧文件夹的地方 bash 1_prepare.sh"
[ -n "$found" ] || [ $none -gt 0 ] || [ -n "$(find $TASKS \( -name JOBS -o -name OUTCAR \) | head -1)" ] || echo "在 $OLD 里没有找到旧文件夹，全部从头算"
if [ $bad = 0 ]; then echo "$good 个任务都准备好了。下一步：bash 2_submit.sh"; else echo "准备好 $good 个，其余先解决上面的问题"; fi
exit $bad
