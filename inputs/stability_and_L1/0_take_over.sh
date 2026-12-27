#!/bin/bash
# 把旧任务包里已经算好的步骤接过来，不重算。用法：bash 0_take_over.sh /旧包路径/09_fill_Sr_qTP2_50pct [更多旧文件夹]
. "$(dirname "$0")/common.sh"
[ $# -gt 0 ] || { echo "用法：bash 0_take_over.sh /旧包路径/09_fill_Sr_qTP2_50pct"; exit 1; }
bad=0
for old in "$@"; do
  old=${old%/}; new=$(echo "$TASKS" | grep "^$(basename "$old" | cut -c1-2)_"); n=0
  [ -d "$old" ] && [ -n "$new" ] || { echo "$old：没有这个文件夹，或新包里没有同号的任务"; bad=1; continue; }
  [ "$(job_name "$old")" = "$(job_name "$new")" ] || { echo "$old：作业名与 $new 不同，不是同一个结构，没有动"; bad=1; continue; }
  queued "$old" && { echo "$new：旧作业还在队列中，等它结束再接"; bad=1; continue; }
  for pair in '*_relax:1_relax' '*_scf:2_scf' '*dense*:3_dense' '*hse*:5_hse_gap'; do
    s=${pair#*:}; [ -d "$new/$s" ] || continue; step_ok "$new/$s" && continue
    from=$(ls -d "$old"/${pair%:*} 2>/dev/null | head -1); [ -n "$from" ] && [ -s "$from/OUTCAR" ] || continue
    for f in "$from"/*; do case ${f##*/} in POTCAR*) ;; *) [ -f "$f" ] && cp -p "$f" "$new/$s/";; esac; done
    if step_ok "$new/$s"; then n=$((n + 1)); echo "$new：接过来 $s"; else echo "$new：$s 在旧包里没有算完，从已有的地方继续"; fi
  done
  [ $n -gt 0 ] && [ -e "$new/WAIT" ] && mv "$new/WAIT" "$new/WAIT.done"
  [ $n = 0 ] && echo "$new：旧文件夹里没有算完的步骤"
done
exit $bad
