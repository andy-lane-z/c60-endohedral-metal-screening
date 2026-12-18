#!/bin/bash
#SBATCH -J C60_btp2_test
#SBATCH -N 1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=4
#SBATCH --mem=16G
#SBATCH -p hfacexclu08
#SBATCH -o btp2_test_%j.out
#SBATCH -e btp2_test_%j.err
set -e

export OMP_NUM_THREADS=1
export MKL_NUM_THREADS=1
export OPENBLAS_NUM_THREADS=1

boltzpy=/public/home/xinyuez2025/LINUXDESKTOP/ENTER/envs/boltz/bin/python
stage1=/public/home/xinyuez2025/C60/1207/transport_stage1_inputs

cd "$SLURM_SUBMIT_DIR/boltztrap2"
mkdir -p results

"$boltzpy" -u run_btp2.py \
  "$stage1/qHP_pristine/3_dense_dos_boltztrap" \
  --name qHP_pristine \
  --murange 1.4 \
  --out results/btp2_qHP_pristine_test.csv \
  > results/btp2_qHP_pristine_test.log 2>&1
