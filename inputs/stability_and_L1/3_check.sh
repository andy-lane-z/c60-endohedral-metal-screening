#!/bin/bash
# 看进度。用法：bash 3_check.sh（每个任务一行）      或      bash 3_check.sh 17 10（列出每一步的能量、带隙、频率）
. "$(dirname "$0")/common.sh"
detail=$#; [ $# -gt 0 ] || set -- all
list=$(pick "$@") || exit 1; queue; catch_up
for d in $list; do
  w=$d; away=no                                         # w = the folder where the task is calculated: here, or still in an older package
  if [ -n "$(foreign "$d")" ]; then away=yes; w=$(old_folder "$d"); [ -n "$w" ] && [ -s "$w/steps.txt" ] || w=$d; fi
  n=0; ok=0; todo=""; have=""
  for s in $(steps "$w"); do
    n=$((n + 1))
    if step_ok "$w/$s"; then ok=$((ok + 1)); have="$have $w/$s"; elif finished "$w/$s"; then todo="$todo $s（未收敛）"; elif [ -e "$w/$s/OUTCAR" ]; then todo="$todo $s（未算完）"; fi
  done
  if [ $ok = $n ]; then st="完成"
  elif [ $away = yes ] && large "$d" && [ "$w" = "$d" ]; then st="在队列里的是旧文件夹的作业，受力不可靠：运行 bash 1_prepare.sh 停掉它"
  elif [ $away = yes ]; then st="还在旧文件夹里排队或在算"
  elif queued "$d"; then st="排队或在算"; elif gave_up "$d"; then st="出错，发给我"; elif [ -s "$d/JOBS" ]; then st="停了，再运行 2_submit.sh 会接着算"; else st="还没交"; fi
  echo "$d：$st，$ok/$n 步$todo$([ -e "$w/NOT_NEEDED" ] && echo "；金属留不住，后面的步骤不用算")"
  case $st in 停了* | 出错*) l=$(last_line "$d"); [ -n "$l" ] && echo "      $l";; esac
  if tested "$w"; then k=$(cat "$w"/*/repeats_*.txt "$w"/6_strain/*/*/repeats_*.txt 2>/dev/null | wc -l)
    echo "      重复测试已通过，设置 $(cat "$w/0_repeat/setting")，每个电子步 $(tail -1 "$w/0_repeat/result.txt" | sed 's/.*runs, //; s/ s per.*//') 秒$([ "$k" -gt 0 ] && echo "；之后有 $k 次出错，已自动重算")"
  elif [ -d "$w/0_repeat" ]; then f=$(cut -d: -f1 "$w/0_repeat/result.txt" 2>/dev/null | uniq | xargs); echo "      重复测试还没有通过$([ -n "$f" ] && echo "，不行的设置：$f")"; fi
  if [ $detail -gt 0 ]; then
    [ -s "$w/binding.txt" ] && echo "      结合能 $(cut -d' ' -f1 "$w/binding.txt") eV/金属原子"
    [ -e "$w/1_relax/OUTCAR" ] && ! step_ok "$w/1_relax" && have="$w/1_relax $have"         # how far the relaxation has come
    [ -n "$have" ] && command -v python3 > /dev/null && python3 -B summary.py $have
  fi
done
