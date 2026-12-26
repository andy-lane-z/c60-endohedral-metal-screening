#!/bin/bash
# 查看每个任务算到哪一步。用法：bash 3_check.sh [01 02 ...]
. "$(dirname "$0")/common.sh"
[ $# -gt 0 ] || set -- all
list=$(pick "$@") || exit 1
for d in $list; do
  n=0; ok=0; todo=""
  for s in $(steps "$d"); do n=$((n+1)); if step_ok "$d/$s"; then ok=$((ok+1)); elif finished "$d/$s"; then todo="$todo $s(未收敛)"; elif [ -e "$d/$s/OUTCAR" ]; then todo="$todo $s(未算完)"; fi; done
  if [ $ok = $n ]; then st="完成"; elif queued "$d"; then st="排队或运行中"; elif [ -s "$d/JOBID" ]; then st="已停止，需要处理"; else st="未提交"; fi
  echo "$d：$st，$ok/$n 步$todo"
  case $d in
    *_hessian_*) [ $ok = $n ] && grep -aE '^ *[0-9]+ f(/i|  )=' "$d/vasp/OUTCAR" | sed 's/^/      /';;
    *_SCF_DOS_*) [ $ok -ge 1 ] && { s=1_scf; grep -aqs "aborting loop because EDIFF is reached" "$d/1_scf/OUTCAR" || s=1b_scf_algo_all; echo "      $s: $(tail -1 "$d/$s/OSZICAR")"; };;
  esac
  case $d in *_DPT_*) continue;; esac                                   # strain points: nothing to read yet
  if [ -s "$d/steps.txt" ] && command -v python3 > /dev/null; then      # energy, gap and spin of the finished steps
    list2=$(for s in $(steps "$d"); do case $s in *_start) ;; *) finished "$d/$s" && echo "$d/$s";; esac; done)
    [ -n "$list2" ] && python3 -B summary.py $list2
  fi
done
