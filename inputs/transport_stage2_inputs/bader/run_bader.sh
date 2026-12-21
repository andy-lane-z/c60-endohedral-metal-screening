#!/usr/bin/env bash
# Bader charges for the transport stage-1 runs (no new VASP run needed).
# usage: ./run_bader.sh /path/to/transport_stage1   (folder holding <system>/1_scf with CHGCAR, AECCAR0, AECCAR2, POTCAR)
# needs: bader and chgsum.pl (VTST tools) in PATH
set -euo pipefail
ROOT=${1:?give the transport_stage1 folder}
HERE=$(cd "$(dirname "$0")" && pwd)
for d in "$ROOT"/*/1_scf; do
  [ -f "$d/AECCAR0" ] && [ -f "$d/AECCAR2" ] || { echo "skip $d (AECCAR0/2 missing)"; continue; }
  (cd "$d" && chgsum.pl AECCAR0 AECCAR2 >/dev/null && bader CHGCAR -ref CHGCAR_sum >/dev/null)
  python3 "$HERE/bader_summary.py" "$d"
done | tee bader_summary.txt
