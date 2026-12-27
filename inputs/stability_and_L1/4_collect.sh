#!/bin/bash
# 把结果打包到 results/（不含 POTCAR、CHGCAR、WAVECAR；PROCAR 太大，先算成小表）。用法：bash 4_collect.sh [17 10 ...]
. "$(dirname "$0")/common.sh"
[ $# -gt 0 ] || set -- all
list=$(pick "$@") || exit 1; mkdir -p results
for d in $list; do
  [ -n "$(find "$d" -name OUTCAR | head -1)" ] || continue
  task_ok "$d" || echo "$d：还没有全部算完，先打包已有的部分"
  p=$(find "$d" \( -path '*/3_dense/PROCAR' -o -path '*/3_hse/PROCAR' \) -size +0 -exec dirname {} \; | sort)
  if [ -n "$p" ]; then if command -v python3 > /dev/null; then python3 -B cage_weights.py $p; else echo "$d：没有 python3，PROCAR 没有处理，请保留"; fi; fi
  find "$d" -type f \( -name 'INCAR*' -o -name KPOINTS -o -name POSCAR -o -name CONTCAR -o -name OSZICAR -o -name OUTCAR -o -name EIGENVAL -o -name IBZKPT -o -name vasp.log \
    -o -name run.slurm -o -name POTCAR_SPEC -o -name '*.txt' -o -name '*.out' -o -name '*.err' -o -name minimiser -o -name failed -o -name SKIP -o -name NOT_NEEDED \) -print0 \
    | tar --null -czf "results/$d.tar.gz" -T - && echo "results/$d.tar.gz  $(du -h "results/$d.tar.gz" | cut -f1)"
done
