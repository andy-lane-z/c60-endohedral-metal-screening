#!/bin/bash
# 第二步：提交。用法：bash 2_submit.sh
# 不用写任务号，它自己判断哪些现在该交。每天运行一次：旧文件夹里算完的接过来，到时间中断的接着算，直到全部算完
# （只想交某几个时：bash 2_submit.sh 17 10）
. "$(dirname "$0")/common.sh"
queue; catch_up
if [ $# -gt 0 ]; then list=$(pick "$@") || exit 1; chosen=yes
else list=$(for n in $ORDER; do echo "$TASKS" | grep "^${n}_"; done); list="$list $(echo "$TASKS" | grep -vxF "$list")"; chosen=no; fi
nodes=$(sort -u bad_nodes.txt 2>/dev/null); [ "$(echo "$nodes" | wc -l)" -gt 12 ] && { echo "有 12 个以上的节点启动 VASP 时出过 MPI 错误，多半不是节点的问题。把最新的 .out 和 vasp.log 发给我"; nodes=""; }

total=0; fin=0; run=0; new=0; rest=0; away=0; old=""; bad=""; full=no
for d in $list; do
  total=$((total + 1))
  if task_ok "$d"; then fin=$((fin + 1)); [ $chosen = yes ] && echo "$d：已经算完"; continue; fi
  if [ -n "$(foreign "$d")" ]; then
    if large "$d" && [ -z "$(old_folder "$d")" ]; then old="$old $d"; else away=$((away + 1)); [ $chosen = yes ] && echo "$d：还在旧文件夹里排队或在算，算完会接过来"; fi
    continue
  fi
  [ -s "$d/POTCAR" ] || { echo "$d：还没有 POTCAR。先运行 bash 1_prepare.sh"; exit 1; }
  if queued "$d"; then run=$((run + 1)); [ $chosen = yes ] && echo "$d：已经在队列里"; continue; fi
  if [ $chosen = no ] && gave_up "$d"; then bad="$bad $d"; continue; fi
  if [ $full = yes ] || [ -n "$(old_folder "$d")" ]; then rest=$((rest + 1)); continue; fi         # no room in the queue, or its older results could not be copied
  # strained cells that could not be written on a compute node without python3
  if grep -qx 6_strain "$d/steps.txt" && [ ! -s "$d/6_strain/points.txt" ] && [ ! -e "$d/6_strain/SKIP" ] && step_ok "$d/3_dense" && command -v python3 > /dev/null; then python3 -B strain.py "$d"; fi
  skip=$( { sed -n 's/^#SBATCH --exclude=//p' "$d/run.slurm" | tr ',' '\n'; echo "$nodes"; } | grep . | sort -u | paste -sd, -)
  if id=$(cd "$d" && sbatch --parsable ${skip:+--exclude="$skip"} run.slurm 2> sbatch.err); then
    id=${id%%;*}; echo "$(date '+%F %T') $id" >> "$d/JOBS"; k=$(wc -l < "$d/JOBS"); new=$((new + 1)); echo "$d：已提交，作业 $id$([ "$k" -gt 1 ] && echo "（第 $k 次，接着上次算）")"
  else full=yes; rest=$((rest + 1)); echo "$d：sbatch 没有接受：$(grep . "$d/sbatch.err" | tail -1)"; fi
done

echo "----------"
echo "共 $total 个：算完 $fin，在排队或在算 $((run + new + away))$([ $away -gt 0 ] && echo "（其中 $away 个在旧文件夹里，算完会接过来）")$([ $rest -gt 0 ] && echo "，没交上 $rest")$([ -n "$old" ] && echo "，要先停掉的旧作业 $(echo $old | wc -w)")$([ -n "$bad" ] && echo "，出错 $(echo $bad | wc -w)")"
[ -n "$old" ] && echo "$(numbers $old) 在队列里的是旧文件夹的作业，用 2 个节点算，受力不可靠。运行一次 bash 1_prepare.sh 会停掉它们，然后再运行 bash 2_submit.sh"
[ $rest -gt 0 ] && echo "没交上的 $rest 个：如果是作业数到了上限，等有作业算完再运行一次 bash 2_submit.sh；如果是别的原因，把上面那行发给我。"
[ -n "$bad" ] && echo "出错的不会再交。运行 bash 4_collect.sh $(numbers $bad)，把 results/ 里对应的文件发给我。"
if [ $fin = $total ]; then echo "全部算完。运行 bash 4_collect.sh，把 results/ 里的文件传回来。"
elif [ $((run + new + rest + away)) -gt 0 ] && [ $chosen = no ]; then echo "明天再运行一次：bash 2_submit.sh"; fi
exit 0
