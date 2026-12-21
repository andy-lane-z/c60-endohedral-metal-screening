#!/usr/bin/env bash
# BoltzTraP2 (with HSE scissor) + absolute transport for all systems.
#
# usage: ./run_transport_all.sh STAGE1_DIR FILLING50_DIR [ADP_DIR]
#   STAGE1_DIR     folder with <system>/3_dense_dos_boltztrap/vasprun.xml (transport stage 1)
#   FILLING50_DIR  folder with <M>_qHP_50pct/3_dense_dos_boltztrap/vasprun.xml (round 5)
#   ADP_DIR        optional: folder with adp_Ca_qHP.json, adp_Ba_qHP.json (from adp_analysis.py)
# needs: pip install BoltzTraP2
#
# Scissor = HSE gap - PBE gap (eV), so that BoltzTraP2 sees the HSE gap. HSE gaps are from a
# 4x3x1 mesh (round 5/6); metals (Na, Cs) get no scissor.
set -uo pipefail
HERE=$(cd "$(dirname "$0")" && pwd)
S1=${1:?STAGE1_DIR}; F50=${2:?FILLING50_DIR}; ADP=${3:-}
mkdir -p results && cd results

run() {   # name  vasprun-dir  scissor  murange
  local name=$1 dir=$2 sc=$3 mr=$4
  [ -f "$dir/vasprun.xml" ] || { echo "skip $name: no $dir/vasprun.xml"; return; }
  python3 "$HERE/run_btp2.py" "$dir" --name "$name" --scissor "$sc" --murange "$mr" \
      --out "btp2_${name}.csv" > "btp2_${name}.log" 2>&1 || { echo "FAILED $name (btp2_${name}.log)"; return; }
  tail -n 12 "btp2_${name}.log"
  for tau in 1e-15 1e-14; do
    python3 "$HERE/combine_btp2_adp.py" "btp2_${name}.csv" --tau $tau > "abs_${name}_tau${tau}.log" 2>&1
  done
}

#    name            vasprun folder                                  scissor  mu range (eV)
run qHP_pristine   "$S1/qHP_pristine/3_dense_dos_boltztrap"           0.5695   1.4
run qTP2_pristine  "$S1/qTP2_pristine/3_dense_dos_boltztrap"          0.559    1.4
run Ca_qHP         "$S1/Ca_qHP/3_dense_dos_boltztrap"                 0.2879   0.6
run Sr_qHP         "$S1/Sr_qHP/3_dense_dos_boltztrap"                 0.2461   0.6
run Ba_qHP         "$S1/Ba_qHP/3_dense_dos_boltztrap"                 0.2017   0.6
run Na_qHP         "$S1/Na_qHP/3_dense_dos_boltztrap"                 0        0.6
run Cs_qHP         "$S1/Cs_qHP/3_dense_dos_boltztrap"                 0        0.6
run Ca_qHP_50pct   "$F50/Ca_qHP_50pct/3_dense_dos_boltztrap"          0.3144   0.8
run Ba_qHP_50pct   "$F50/Ba_qHP_50pct/3_dense_dos_boltztrap"          0.2825   0.8

# ADP relaxation times (upper bound: acoustic scattering only) for the two candidates
if [ -n "$ADP" ]; then
  for M in Ca Ba; do
    [ -f "$ADP/adp_${M}_qHP.json" ] && [ -f "btp2_${M}_qHP.csv" ] && \
      python3 "$HERE/combine_btp2_adp.py" "btp2_${M}_qHP.csv" "$ADP/adp_${M}_qHP.json" \
        --out "abs_${M}_qHP_ADP.csv" > "abs_${M}_qHP_ADP.log" 2>&1
  done
fi
echo "done: results/btp2_*.csv (per tau), results/abs_*_tau*.csv (constant tau), results/abs_*_ADP.csv"
