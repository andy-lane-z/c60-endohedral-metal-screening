#!/bin/bash
#SBATCH -J SrqTP2_scr
#SBATCH -N 1
#SBATCH --ntasks-per-node=64
#SBATCH -p hfacexclu08
#SBATCH -o %j.out
#SBATCH -e %j.err
set -e
module purge
module load compiler/intel/2021.3.0
module load mpi/intelmpi/2021.3.0
export MKL_DEBUG_CPU_TYPE=5
export MKL_CBWR=AVX2
VASP=/public/home/xinyuez2025/vasp6.4.3/vasp.6.4.3/bin/vasp_std
[ -f POTCAR ] || { echo "POTCAR missing: build it from POTCAR_SPEC in this folder"; exit 1; }
run() { ( cd "$1" && cp ../POTCAR . && mpirun -np 64 $VASP > vasp.log 2>&1 ); }
run 1_scf
cp 1_scf/CHGCAR 2_bands/;  run 2_bands
cp 1_scf/CHGCAR 3_dense_dos_boltztrap/;  run 3_dense_dos_boltztrap
cp 1_scf/WAVECAR 4_hse_gap/;  run 4_hse_gap
rm -f 1_scf/WAVECAR 4_hse_gap/WAVECAR
rm -f 2_bands/CHGCAR 3_dense_dos_boltztrap/CHGCAR
