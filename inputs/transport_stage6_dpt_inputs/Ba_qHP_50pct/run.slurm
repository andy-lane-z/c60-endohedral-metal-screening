#!/bin/bash
#SBATCH -J dpt_Ba_qHP_50pct
#SBATCH -N 2
#SBATCH --ntasks-per-node=32
#SBATCH --cpus-per-task=1
#SBATCH --mem=120G
#SBATCH --time=4-00:00:00
#SBATCH -p hfacexclu08
#SBATCH --exclude=node909
#SBATCH -o %j.out
#SBATCH -e %j.err
# all nine strain points one after the other; finished steps are skipped, so a stopped job is simply submitted again
set -uo pipefail
cd "$SLURM_SUBMIT_DIR"; date; scontrol show hostnames "$SLURM_JOB_NODELIST"
module purge
module load compiler/intel/2021.3.0
module load mpi/intelmpi/2021.3.0
export MKL_DEBUG_CPU_TYPE=5 MKL_CBWR=AVX2
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
VASP=/public/home/xinyuez2025/vasp6.4.3/vasp.6.4.3/bin/vasp_std
[ -s POTCAR ] || { echo "POTCAR missing: build it from POTCAR_SPEC in this folder"; exit 1; }
relaxed() { grep -q "reached required accuracy" "$1/OUTCAR" 2>/dev/null && grep -q "General timing" "$1/OUTCAR"; }
scf_ok() { grep -q "aborting loop because EDIFF is reached" "$1/OUTCAR" 2>/dev/null && grep -q "General timing" "$1/OUTCAR"; }
run() { ( cd "$1" && cp "$SLURM_SUBMIT_DIR/POTCAR" . && mpirun -np "$SLURM_NTASKS" $VASP > vasp.log 2>&1 ); rm -f "$1/POTCAR"; }
bad=0
for e in eps_0 x_m1.0pct x_m0.5pct x_p0.5pct x_p1.0pct y_m1.0pct y_m0.5pct y_p0.5pct y_p1.0pct; do
  R=$e/1_relax; S=$e/2_static
  if ! relaxed $R; then
    [ -s $R/CONTCAR ] && cp $R/CONTCAR $R/POSCAR      # continue an interrupted relaxation
    run $R
  fi
  relaxed $R || { echo "$e: relaxation not converged, static step skipped"; bad=1; continue; }
  if ! scf_ok $S; then cp $R/CONTCAR $S/POSCAR; run $S; rm -f $S/LOCPOT; fi
  if scf_ok $S; then echo "$e ok: $(grep 'vacuum level on the upper' $S/OUTCAR | tail -1)"; else echo "$e: static step not converged"; bad=1; fi
done
date; exit $bad
