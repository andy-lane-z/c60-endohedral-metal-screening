#!/bin/bash
# 打包结果到 results/，每个任务一个文件（不含 POTCAR、CHGCAR、WAVECAR；PROCAR 太大，先算成小表）
# 用法：bash 4_collect.sh（有新结果的都打包）      或      bash 4_collect.sh 17 10
. "$(dirname "$0")/common.sh"
chosen=$#; [ $# -gt 0 ] || set -- all
list=$(pick "$@") || exit 1; mkdir -p results; k=0
if [ -s old_folders.txt ]; then queue; catch_up; fi       # finished in an older folder, but not copied yet
for d in $list; do
  z=results/$d.tar.gz
  [ -n "$(find "$d" -name OUTCAR | head -1)" ] || { [ $chosen -gt 0 ] && echo "$d：$([ -n "$(old_folder "$d")" ] && echo "还在旧文件夹里算，算完再打包" || echo "还没有结果")"; continue; }
  [ $chosen = 0 ] && [ -s "$z" ] && [ -z "$(find "$d" -name OUTCAR -newer "$z" | head -1)" ] && continue            # packed before, nothing new
  task_ok "$d" && st=算完 || st="还没有全部算完，先打包已有的部分"
  p=$(find "$d" \( -path '*/3_dense/PROCAR' -o -path '*/3_hse/PROCAR' \) -size +0 -exec dirname {} \; | sort)
  large "$d" && step_ok "$d/2_scf" && [ -s "$d/2_scf/PROCAR" ] && p=$d/2_scf             # large cells: no PROCAR of the dense mesh, it needs too much memory
  if [ -n "$p" ]; then if command -v python3 > /dev/null; then python3 -B cage_weights.py $p; else echo "$d：没有 python3，PROCAR 没有处理，请保留"; fi; fi
  find "$d" -type f \( -name 'INCAR*' -o -name KPOINTS -o -name POSCAR -o -name CONTCAR -o -name OSZICAR -o -name OUTCAR -o -name EIGENVAL -o -name IBZKPT -o -name vasp.log \
    -o -name run.slurm -o -name POTCAR_SPEC -o -name '*.txt' -o -name '*.out' -o -name '*.err' -o -name minimiser -o -name failed -o -name SKIP -o -name NOT_NEEDED -o -name JOBS -o -name setting -o -name CONTCAR.sound \) -print0 \
    | tar --null -czf "$z" -T - && { echo "$z  $(du -h "$z" | cut -f1)  $st"; k=$((k + 1)); }
done
[ $k = 0 ] && echo "没有新结果要打包"; exit 0
