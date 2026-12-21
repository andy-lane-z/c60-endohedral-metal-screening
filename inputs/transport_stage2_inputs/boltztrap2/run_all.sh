#!/usr/bin/env bash
# BoltzTraP2 for all stage-1 systems (and the 25% filling runs once they exist).
# usage: ./run_all.sh /path/to/transport_stage1 [/path/to/partial_filling_25pct]
# needs: pip install BoltzTraP2   (tested with BoltzTraP2 25.x)
set -uo pipefail
HERE=$(cd "$(dirname "$0")" && pwd)
mkdir -p results
for root in "$@"; do
  for d in "$root"/*/3_dense_dos_boltztrap; do
    [ -f "$d/vasprun.xml" ] || { echo "skip $d (no vasprun.xml)"; continue; }
    sys=$(basename "$(dirname "$d")")
    # pristine networks: E_F sits at the VBM, so scan far enough to reach the conduction band
    case "$sys" in *pristine*) R=1.4;; *) R=0.6;; esac
    python3 "$HERE/run_btp2.py" "$d" --name "$sys" --murange $R --out "results/btp2_${sys}.csv" > "results/btp2_${sys}.log" 2>&1 \
      && tail -n 13 "results/btp2_${sys}.log" || echo "FAILED $sys (see results/btp2_${sys}.log)"
  done
done
