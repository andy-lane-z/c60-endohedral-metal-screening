"""Prepare/check/submit the six supplied filling-series workflows. Python 3 standard library."""
from pathlib import Path
import argparse,datetime,gzip,hashlib,json,re,subprocess,sys
ROOT=Path(__file__).resolve().parent
STEPS=['1_relax','2_scf','3_dense_dos_boltztrap']
VASP='/public/home/xinyuez2025/vasp6.4.3/vasp.6.4.3/bin/vasp_std'
def incar_values(path):
 out={}
 for line in path.read_text().splitlines():
  line=re.split('[!#]',line)[0]
  for item in line.split(';'):
   if '=' in item:
    k,v=item.split('=',1);out[k.strip().upper()]=v.strip()
 return out
def check_upstream(stage):
 if stage=='1_relax':return
 src=Path('../1_relax') if stage=='2_scf' else Path('../2_scf')
 text=(src/'OUTCAR').read_text(errors='replace')
 if 'General timing' not in text:raise RuntimeError('Upstream did not end normally: '+str(src))
 if any(s in text for s in ['electronic self-consistency was not achieved','I REFUSE TO CONTINUE','VERY BAD NEWS']):raise RuntimeError('Upstream warnings require review: '+str(src))
 if stage=='2_scf' and 'reached required accuracy' not in text:raise RuntimeError('Relaxation has not converged; refusing downstream calculation')
 if stage=='3_dense_dos_boltztrap' and 'aborting loop because EDIFF is reached' not in text:raise RuntimeError('SCF convergence marker missing; review OUTCAR before proceeding')
 files=[(Path('../1_relax/CONTCAR'),Path('POSCAR'))]
 if stage=='3_dense_dos_boltztrap':files.append((src/'CHGCAR',Path('CHGCAR')))
 for a,b in files:
  if not a.is_file() or a.stat().st_size==0:raise RuntimeError('Missing upstream file: '+str(a))
 # Static CONTCAR is not needed: the geometry comes from the converged relaxation.
 import shutil
 for a,b in files:shutil.copy2(a,b)
def potential(lib,symbol):
 for p in [lib/('POTCAR.'+symbol),lib/('POTCAR.'+symbol+'.gz'),lib/symbol/'POTCAR',lib/symbol/'POTCAR.gz']:
  if p.is_file():
   blob=gzip.open(p,'rb').read() if p.suffix=='.gz' else p.read_bytes()
   if b'TITEL' not in blob or b'End of Dataset' not in blob:raise RuntimeError('Invalid PAW file: '+str(p))
   return blob if blob.endswith(b'\n') else blob+b'\n'
 raise RuntimeError('Missing exact potential: '+symbol+' in '+str(lib))
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--submit',action='store_true');ap.add_argument('--library',default='/public/home/xinyuez2025/vasp/pmg_potcars/POT_GGA_PAW_PBE');ap.add_argument('--before-run',choices=STEPS);args=ap.parse_args()
 if args.before_run:check_upstream(args.before_run);return
 ledger=ROOT/'submitted_jobs.json'
 if ledger.exists():raise RuntimeError('Submission record already exists. Review it before any repeat submission: '+str(ledger))
 cases=[ROOT/'transport_stage2'/('partial_filling_'+pct+'pct')/(m+'_qHP_'+pct+'pct') for pct in ['25','50','75'] for m in ['Ca','Ba']]
 potentials={};planned=[]
 for case in cases:
  for step in STEPS:
   d=case/step
   for name in ['INCAR','POSCAR','KPOINTS','POTCAR_SPEC']:
    if not (d/name).is_file():raise RuntimeError('Missing input: '+str(d/name))
   if any((d/n).exists() for n in ['OUTCAR','OSZICAR','vasprun.xml']):raise RuntimeError('Existing calculation outputs found. Use an untouched package: '+str(d))
   spec=(d/'POTCAR_SPEC').read_text().split()
   vals=incar_values(d/'INCAR');expected='2' if step=='1_relax' else '-1'
   if vals.get('IBRION')!=expected:raise RuntimeError('Unexpected workflow settings: '+str(d))
   pos=(d/'POSCAR').read_text().splitlines();els=pos[5].split();counts=list(map(int,pos[6].split()));pct=case.parent.name.split('_')[-1].replace('pct','');metal=case.name.split('_')[0]
   if els!=['C',metal] or counts!={'25':[240,1],'50':[120,1],'75':[240,3]}[pct]:raise RuntimeError('Unexpected composition: '+str(d))
   for s in spec:
    if s not in potentials:potentials[s]=potential(Path(args.library),s)
   planned.append((case,step,d,spec))
 for case,step,d,spec in planned:
  (d/'POTCAR').write_bytes(b''.join(potentials[s] for s in spec))
  lines=[]
  for line in (d/'INCAR').read_text().splitlines():
   key=re.split('[!#]',line)[0].split('=',1)[0].strip().upper()
   if key not in ['KPAR','NCORE','NPAR']:lines.append(line)
  (d/'INCAR').write_text('\n'.join(lines)+'\nKPAR = 1\nNCORE = 8\n')
  label=case.name.replace('_qHP_','_')+'_'+step
  script='''#!/bin/bash
#SBATCH -J LABEL
#SBATCH -N 2
#SBATCH --ntasks-per-node=32
#SBATCH --cpus-per-task=1
#SBATCH -p hfacexclu08
#SBATCH -o %j.out
#SBATCH -e %j.err
set -euo pipefail
cd "${SLURM_SUBMIT_DIR}"
python3 "../../../submit_filling_series.py" --before-run STAGE
module purge
module load compiler/intel/2021.3.0
module load mpi/intelmpi/2021.3.0
export MKL_DEBUG_CPU_TYPE=5
export MKL_CBWR=AVX2
export OMP_NUM_THREADS=1
export MKL_NUM_THREADS=1
mpirun -np "${SLURM_NTASKS}" VASPEXEC > vasp.log 2>&1
'''.replace('LABEL',label).replace('STAGE',step).replace('VASPEXEC',VASP)
  # Three directory levels from a step reach transport_stage2; the driver lives one level above it.
  script=script.replace('../../../submit_filling_series.py','../../../../submit_filling_series.py')
  (d/'run_checked.slurm').write_text(script)
 print('Prepared: 6 workflows, 18 jobs. Physics settings retained; parallel settings KPAR=1 NCORE=8, 2 nodes x 32 MPI ranks.')
 print('Current 25% inputs retain the original LDIPOL and mixing settings; electronic convergence is not guaranteed.')
 if not args.submit:print('CHECK ONLY: no jobs submitted. Add --submit to enqueue.');return
 record={'created':datetime.datetime.now().isoformat(),'root':str(ROOT),'jobs':[]}
 # Reserve the record before the first scheduler mutation, to prevent accidental repeat submission.
 with ledger.open('x') as f:json.dump(record,f,indent=2)
 for case in cases:
  previous=None
  for step in STEPS:
   d=case/step;cmd=['sbatch','--parsable']
   if previous:cmd+=['--dependency=afterok:'+previous,'--kill-on-invalid-dep=yes']
   cmd+=['run_checked.slurm']
   p=subprocess.run(cmd,cwd=str(d),stdout=subprocess.PIPE,stderr=subprocess.PIPE,universal_newlines=True)
   if p.returncode:raise RuntimeError('Submission stopped: '+p.stderr+'; review '+str(ledger))
   previous=p.stdout.strip().split(';')[0]
   if not previous.isdigit():raise RuntimeError('Unrecognized sbatch response; inspect queue before resuming: '+p.stdout)
   record['jobs'].append({'system':case.name,'stage':step,'jobid':previous,'directory':str(d)})
   ledger.write_text(json.dumps(record,indent=2)+'\n');print(case.name,step,previous,flush=True)
 print('All 18 jobs queued: 6 independent relaxations; 12 downstream jobs wait for successful upstream steps.')
if __name__=='__main__':main()
