#!/bin/bash
# 第一步：生成 POTCAR，检查输入，并把旧任务包里已经算完的步骤接过来（不重算，旧文件夹不改动）
# 用法：POTDIR=/你的/PBE赝势库 bash 1_prepare.sh
# 旧包默认在放这个包的文件夹里找；在别处时加上  OLD=/旧包所在的文件夹 。可以重复运行
. "$(dirname "$0")/common.sh"
if [ -z "${POTDIR:-}" ] || [ ! -d "$POTDIR" ]; then echo "请给出 PBE 赝势库路径，例如：POTDIR=/你的路径/potpaw_PBE bash 1_prepare.sh"; exit 1; fi

# ---------------------------------------- POTCAR and inputs
title() { case $1 in                                    # the potentials of the finished calculations
  C) echo "PAW_PBE C 08Apr2002";;          Li) echo "PAW_PBE Li 17Jan2003";;        Na) echo "PAW_PBE Na 08Apr2002";;
  K_sv) echo "PAW_PBE K_sv 06Sep2000";;    Rb_sv) echo "PAW_PBE Rb_sv 06Sep2000";;  Cs_sv) echo "PAW_PBE Cs_sv 08Apr2002";;
  Ca_sv) echo "PAW_PBE Ca_sv 06Sep2000";;  Sr_sv) echo "PAW_PBE Sr_sv 07Sep2000";;  Ba_sv) echo "PAW_PBE Ba_sv 06Sep2000";;
  Sc_sv) echo "PAW_PBE Sc_sv 07Sep2000";;  Y_sv) echo "PAW_PBE Y_sv 25May2007";;    esac; }
bad=0; good=0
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
  if [ -z "$msg" ]; then mv "$d/POTCAR.new" "$d/POTCAR"; good=$((good + 1)); else ( cd "$d" && rm -f POTCAR.new ); echo "$d：有问题 ——$msg"; bad=1; fi
done

# ---------------------------------------- finished steps of the stopped jobs
bring() { local f; mkdir -p "$2"; for f in "$1"/*; do case ${f##*/} in POTCAR* | STOPCAR) ;; *) [ -f "$f" ] && cp -p "$f" "$2/";; esac; done; }        # $1 -> $2
whole() { [ -s "$1" ] && ! grep -aqiE '\*|nan' "$1" && [ "$(sed -n 6,7p "$1" | xargs)" = "$(sed -n 6,7p "$2" | xargs)" ] &&
  [ "$(awk 'NR == 7 {for (i = 1; i <= NF; i++) n += $i} NR > 8 && NR <= 8 + n && NF >= 3 {k++} END {print (k == n)}' "$1")" = 1 ]; }      # complete, same atoms as $2
take() {       # old folder $1 -> task $2
  local o=$1 d=$2 s p from n got=""
  for s in '1_relax:1_relax' '1b_spin:1b_spin' '2_scf:2_scf' '[34]_dense*:3_dense' '4_vibration:4_vibration' '[45]_hse*:5_hse_gap'; do
    from=$(ls -d "$o"/${s%:*} 2>/dev/null | head -1); s=${s#*:}
    [ -d "$d/$s" ] && [ -n "$from" ] && step_ok "$from" && ! step_ok "$d/$s" || continue
    [ "$s" = 1_relax ] || [ ! -d "$d/1_relax" ] || cmp -s "$o/1_relax/CONTCAR" "$d/1_relax/CONTCAR" || continue      # belongs to another relaxed structure
    bring "$from" "$d/$s" && got="$got $s"
  done
  if [ -d "$d/1_relax" ] && [ ! -e "$d/1_relax/OUTCAR" ]; then                         # not finished, but sound: go on from the last structure
    n=$(ionic "$o/1_relax"); p=$(cut -d' ' -f1 "$d/1_relax/start_from.txt" 2>/dev/null)
    if [ "$n" -gt "${p:-0}" ] && electrons_ok "$o/1_relax" && whole "$o/1_relax/CONTCAR" "$d/1_relax/POSCAR"; then
      cp "$o/1_relax/CONTCAR" "$d/1_relax/POSCAR"; echo "$n ionic steps in $o/1_relax" > "$d/1_relax/start_from.txt"
      [ -e "$o/1_relax/minimiser" ] && [ "$n" -ge 3 ] && : > "$d/1_relax/WORKED"        # with the driver of this package: the large cells need not wait
      got="$got 1_relax（算了 $n 步，从最后的结构继续）"; fi
  fi
  if [ -s "$d/6_strain/points.txt" ]; then
    n=0; p=$o; [ -d "$o/6_strain" ] && p=$o/6_strain
    for from in "$p"/eps_0 "$p"/[xy]_[mp]*pct; do
      s=6_strain/${from##*/}; step_ok "$from/1_relax" && ! step_ok "$d/$s/2_static" || continue
      if step_ok "$from/2_static"; then bring "$from/1_relax" "$d/$s/1_relax"; bring "$from/2_static" "$d/$s/2_static"; n=$((n + 1)); grep -qx "${from##*/}" "$d/6_strain/points.txt" || echo "${from##*/}" >> "$d/6_strain/points.txt"
      elif [ -d "$d/$s" ] && ! step_ok "$d/$s/1_relax"; then bring "$from/1_relax" "$d/$s/1_relax"; fi
    done
    [ $n -gt 0 ] && got="$got $n 个应变点"
  fi
  [ -n "$got" ] && { echo "$d：接过来$got"; taken=$((taken + 1)); }; }
OLD=${OLD:-..}; taken=0; names=$(for d in $TASKS; do echo "$(job_name "$d") $d"; done; echo "C60_Ba_qHP_50pct $(echo "$TASKS" | grep Ba_qHP_50pct)")
echo "在 $(cd "$OLD" && pwd) 里找旧包算完的部分……"
while read -r f; do
  o=${f%/run.slurm}; d=$(echo "$names" | awk -v n="$(job_name "$o")" '$1 == n {print $2; exit}'); [ -n "$d" ] && [ ! -e "$d/JOBS" ] && [ -n "$(find "$o" -name OUTCAR 2>/dev/null | head -1)" ] && take "$o" "$d"      # never into a task that is running
done < <(timeout 600 find "$OLD" -maxdepth 4 -name run.slurm -not -path "*/${PWD##*/}/*" 2>/dev/null | sort)
if [ $taken = 0 ]; then
  if [ -n "$(find $TASKS -name OUTCAR | head -1)" ]; then echo "没有更多可以接的，以前接过来的还在"
  else echo "没有找到，全部从头算。旧包在别处时：OLD=/旧包所在的文件夹 POTDIR=$POTDIR bash 1_prepare.sh"; fi
fi

echo; if [ $bad = 0 ]; then echo "$good 个任务都可以提交。下一步：bash 2_submit.sh"; else echo "$good 个可以提交，其余先解决上面的问题"; fi
exit $bad
