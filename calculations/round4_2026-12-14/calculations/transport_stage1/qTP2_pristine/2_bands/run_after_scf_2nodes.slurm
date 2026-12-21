#!/bin/bash
#SBATCH -N 2
#SBATCH --ntasks=64
#SBATCH --ntasks-per-node=32
#SBATCH --cpus-per-task=1
#SBATCH --mem=118336M
#SBATCH -J qTP2_pristine_2_band
#SBATCH -p hfacexclu08
#SBATCH -o %j.out
#SBATCH -e %j.err
set -e

# Check the upstream static result before running the supplied task.
python - <<'SCF_CHECK'
from pathlib import Path
d = Path('../1_scf')
out = d / 'OUTCAR'
charge = d / 'CHGCAR'
if not out.is_file() or not charge.is_file() or charge.stat().st_size == 0:
    raise SystemExit('Upstream SCF output or CHGCAR is missing. No VASP started.')
t = out.read_text(errors='replace')
if 'General timing' not in t or 'electronic self-consistency was not achieved' in t or 'I REFUSE TO CONTINUE' in t:
    raise SystemExit('Upstream SCF requires review. No VASP started.')
for name in ['POSCAR', 'POTCAR']:
    a, b = d / name, Path(name)
    if name == 'POSCAR':
        same = (' '.join(a.read_text().splitlines()[1:]).split() ==
                ' '.join(b.read_text().splitlines()[1:]).split())
    else:
        same = a.read_bytes() == b.read_bytes()
    if not same:
        raise SystemExit('Upstream/downstream input mismatch: ' + name)
print('Upstream static result checked. Starting supplied task.')
SCF_CHECK

export OMP_NUM_THREADS=1
export MKL_NUM_THREADS=1
module purge
module load compiler/intel/2021.3.0
module load mpi/intelmpi/2021.3.0
export MKL_DEBUG_CPU_TYPE=5
export MKL_CBWR=AVX2
cp ../1_scf/CHGCAR .
mpirun -np 64 /public/home/xinyuez2025/vasp6.4.3/vasp.6.4.3/bin/vasp_std > vasp.log 2>&1
