#!/bin/bash
# 生成每个任务的 POTCAR 并检查输入。用法：POTDIR=/你的/PBE赝势库 bash 1_prepare.sh
. "$(dirname "$0")/common.sh"
if [ -z "${POTDIR:-}" ] || [ ! -d "$POTDIR" ]; then echo "请给出 PBE 赝势库路径，例如：POTDIR=/你的路径/potpaw_PBE bash 1_prepare.sh"; exit 1; fi
title() { case $1 in                                    # the potentials of the finished calculations
  C) echo "PAW_PBE C 08Apr2002";;          Li) echo "PAW_PBE Li 17Jan2003";;        Na) echo "PAW_PBE Na 08Apr2002";;
  K_sv) echo "PAW_PBE K_sv 06Sep2000";;    Rb_sv) echo "PAW_PBE Rb_sv 06Sep2000";;  Cs_sv) echo "PAW_PBE Cs_sv 08Apr2002";;
  Ca_sv) echo "PAW_PBE Ca_sv 06Sep2000";;  Sr_sv) echo "PAW_PBE Sr_sv 07Sep2000";;  Ba_sv) echo "PAW_PBE Ba_sv 06Sep2000";;
  Sc_sv) echo "PAW_PBE Sc_sv 07Sep2000";;  Y_sv) echo "PAW_PBE Y_sv 25May2007";;    esac; }
bad=0
for d in $TASKS; do
  msg=""; : > "$d/POTCAR.new"; want=""
  for p in $(cat "$d/POTCAR_SPEC"); do
    f=$POTDIR/$p/POTCAR; if [ -s "$f" ]; then cat "$f" >> "$d/POTCAR.new"; else msg="$msg 找不到 $f；"; fi
    want="$want$(title "$p")
"; done
  have=$(grep -a "TITEL" "$d/POTCAR.new" | sed 's/.*= *//;s/ *$//')
  [ -z "$msg" ] && [ "$have" != "${want%?}" ] && msg=" 赝势版本与之前的计算不同：$(echo $have)；"
  for s in $(steps "$d"); do
    [ "$s" = 6_strain ] && continue                    # written by the job itself
    for f in INCAR KPOINTS POSCAR; do [ -s "$d/$s/$f" ] || msg="$msg 缺 $s/$f；"; done
    [ "$(sed -n 6p "$d/$s/POSCAR" | xargs)" = "$(sed 's/_sv//' "$d/POTCAR_SPEC" | xargs)" ] || msg="$msg $s/POSCAR 的元素顺序与 POTCAR 不符；"
  done
  if [ -z "$msg" ]; then mv "$d/POTCAR.new" "$d/POTCAR"; echo "$d：可以提交"; else ( cd "$d" && rm -f POTCAR.new ); echo "$d：有问题 ——$msg"; bad=1; fi
done
exit $bad
