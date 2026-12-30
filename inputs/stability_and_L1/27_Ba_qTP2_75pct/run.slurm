#!/bin/bash
#SBATCH -J fill_Ba_qTP2_75pct
#SBATCH -N 1
#SBATCH --ntasks-per-node=64
#SBATCH --cpus-per-task=1
#SBATCH --mem=180G
#SBATCH --time=4-00:00:00
#SBATCH -p hfacexclu08
#SBATCH --exclude=node909
#SBATCH -o %j.out
#SBATCH -e %j.err
# steps: steps.txt; what happens in them, modules and the path of VASP: ../driver.sh.  Finished steps are skipped: submit again after a time limit
cd "$SLURM_SUBMIT_DIR" && . ../driver.sh && main
