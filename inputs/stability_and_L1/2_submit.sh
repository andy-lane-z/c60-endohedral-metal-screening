#!/bin/bash
# 提交任务。用法：bash 2_submit.sh 17 10      或      bash 2_submit.sh all
. "$(dirname "$0")/common.sh"
[ $# -gt 0 ] || { echo "用法：bash 2_submit.sh 17 10   或   bash 2_submit.sh all"; echo "$TASKS"; exit 1; }
list=$(pick "$@") || exit 1; bad=0
for d in $list; do
  if [ ! -s "$d/POTCAR" ]; then echo "$d：没有 POTCAR，先运行 1_prepare.sh"; bad=1; continue; fi
  if task_ok "$d"; then echo "$d：已经算完，不重复提交"; continue; fi
  if queued "$d"; then echo "$d：同名作业 $(job_name "$d") 已在队列中，不重复提交"; continue; fi
  if [ -s "$d/WAIT" ] && ! step_ok "$d/3_dense"; then echo "$d：$(cat "$d/WAIT")"; continue; fi
  if id=$(cd "$d" && sbatch --parsable run.slurm); then echo "${id%%;*}" > "$d/JOBID"; echo "$d：已提交，作业 ${id%%;*}"; else echo "$d：sbatch 失败"; bad=1; fi
done
exit $bad
