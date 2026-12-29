#!/bin/bash
# 把 12 个大晶胞（超过 200 个原子）换成新的输入。只需运行一次：bash 0_update.sh
# 1. 取消这 12 个里正在排队或在算的作业；2. 旧文件夹整个挪到 old_large_cells/，不删；3. 换上新文件夹。小晶胞的作业和文件都不动
. "$(dirname "$0")/common.sh"
NEW=new_large_cells; OLD=old_large_cells
[ -n "$(ls -d $NEW/[0-9][0-9]_*/ 2>/dev/null)" ] || { echo "已经换过了，没有要换的文件夹。下一步：bash 2_submit.sh"; exit 0; }
queue; ids=""; none=""
for d in $(cd $NEW && ls -d [0-9][0-9]_*/ | tr -d /); do
  j=$(jobs_of "$NEW/$d" | xargs); [ -n "$j" ] && { scancel $j && echo "$d：取消作业 $j"; ids="$ids $j"; }
done
if [ -n "$ids" ]; then           # until the files of the stopped jobs are no longer written
  for i in $(seq 1 60); do queue; left=no; for j in $ids; do echo "$QUEUED" | grep -q "^$j " && left=yes; done; [ $left = no ] && break; sleep "${PAUSE:-5}"; done
  [ $left = yes ] && { echo "作业$ids 还没有退出队列。过几分钟再运行一次 bash 0_update.sh"; exit 1; }
fi
mkdir -p $OLD; k=0
for d in $(cd $NEW && ls -d [0-9][0-9]_*/ | tr -d /); do
  if [ -e "$d" ]; then
    [ -e "$OLD/$d" ] && { echo "$OLD/$d 已经存在，$d 没有换"; continue; }
    mv "$d" "$OLD/" || exit 1
  fi
  mv "$NEW/$d" . || exit 1; k=$((k + 1))
  if [ -s "$OLD/$d/POTCAR" ]; then cp -p "$OLD/$d/POTCAR" "$d/"; else none="$none $d"; fi
done
rmdir $NEW 2>/dev/null
echo "换好 $k 个大晶胞，旧文件夹在 $OLD/"
if [ -n "$none" ]; then echo "这些还没有 POTCAR：$none。下一步：POTDIR=/你的路径/potpaw_PBE bash 1_prepare.sh，然后 bash 2_submit.sh"; else echo "下一步：bash 2_submit.sh"; fi
