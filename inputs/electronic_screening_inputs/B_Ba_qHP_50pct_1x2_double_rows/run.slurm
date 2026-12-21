#!/bin/bash
#SBATCH -J Ba50_1x2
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
run 1_relax
grep -q "reached required accuracy" 1_relax/OUTCAR || { echo "1_relax not converged: resubmit after cp 1_relax/CONTCAR 1_relax/POSCAR"; exit 1; }
cp 1_relax/CONTCAR 2_scf/POSCAR;  cp 1_relax/CONTCAR 3_dos/POSCAR
run 2_scf
cp 2_scf/CHGCAR 3_dos/;  run 3_dos
rm -f 3_dos/CHGCAR
