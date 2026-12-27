#!/bin/bash
# 看进度。用法：bash 3_check.sh（每个任务一行）      或      bash 3_check.sh 17 10（列出每一步的能量、带隙、频率）
. "$(dirname "$0")/common.sh"
detail=$#; [ $# -gt 0 ] || set -- all
list=$(pick "$@") || exit 1; queue
for d in $list; do
  n=0; ok=0; todo=""; have=""
  for s in $(steps "$d"); do
    n=$((n + 1))
    if step_ok "$d/$s"; then ok=$((ok + 1)); have="$have $d/$s"; elif finished "$d/$s"; then todo="$todo $s（未收敛）"; elif [ -e "$d/$s/OUTCAR" ]; then todo="$todo $s（未算完）"; fi
  done
  if [ $ok = $n ]; then st="完成"; elif queued "$d"; then st="排队或在算"; elif gave_up "$d"; then st="出错，发给我"; elif [ -s "$d/JOBS" ]; then st="停了，再运行 2_submit.sh 会接着算"; else st="还没交"; fi
  echo "$d：$st，$ok/$n 步$todo$([ -e "$d/NOT_NEEDED" ] && echo "；金属留不住，后面的步骤不用算")"
  case $st in 停了* | 出错*) l=$(last_line "$d"); [ -n "$l" ] && echo "      $l";; esac
  if [ $detail -gt 0 ]; then
    [ -s "$d/binding.txt" ] && echo "      结合能 $(cut -d' ' -f1 "$d/binding.txt") eV/金属原子"
    [ -n "$have" ] && command -v python3 > /dev/null && python3 -B summary.py $have
  fi
done
