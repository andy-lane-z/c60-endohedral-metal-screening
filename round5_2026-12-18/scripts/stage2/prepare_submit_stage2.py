"""Run on HPC from transport_stage2. Default prepares only; --submit submits DAG."""
from pathlib import Path
import subprocess,re,gzip,sys,json,shutil
from datetime import datetime
root=Path.cwd()
lib=Path('/public/home/xinyuez2025/vasp/pmg_potcars/POT_GGA_PAW_PBE')
tasks=sorted(p.parent for p in root.rglob('INCAR') if not any(x.startswith('backup_') for x in p.relative_to(root).parts))
if len(tasks)!=46: raise SystemExit('Expected 46 INCAR, found '+str(len(tasks)))
submit='--submit' in sys.argv
stamp=datetime.now().strftime('%Y%m%d_%H%M%S')
queue=subprocess.check_output(['squeue','-h','-u',str(__import__('os').getuid()),'-o','%Z'],text=True)
active={str(Path(x).resolve()) for x in queue.splitlines() if x.strip()}
oldfile=root/'stage2_job_ids.json'
jobs=json.loads(oldfile.read_text()) if oldfile.exists() else {}
def done(d):
 p=d/'OUTCAR'
 if not p.exists(): return False
 t=p.read_text(errors='replace')
 if 'General timing' not in t or any(x in t for x in ['I REFUSE','electronic self-consistency was not achieved','VERY BAD NEWS']): return False
 inc=(d/'INCAR').read_text()
 n=re.search(r'(?mi)^\s*NSW\s*=\s*(\d+)',inc)
 return bool(n and (int(n[1])==0 or 'reached required accuracy' in t))
def parents(d):
 if d.name in ['2_static','2_scf']: return [d.parent/'1_relax']
 if d.name=='3_dense_dos_boltztrap': return [d.parent/'1_relax',d.parent/'2_scf']
 return []
# Check all exact datasets before changing any inputs.
pots={}
for d in tasks:
 species=(d/'POTCAR_SPEC').read_text().split()
 blocks=[]
 for s in species:
  hits=[p for p in [lib/('POTCAR.'+s),lib/('POTCAR.'+s+'.gz'),lib/s/'POTCAR',lib/s/'POTCAR.gz'] if p.is_file()]
  if not hits: raise SystemExit('Missing exact potential: '+s)
  p=hits[0]; b=gzip.open(p,'rb').read() if p.suffix=='.gz' else p.read_bytes()
  if b'TITEL' not in b: raise SystemExit('Invalid potential: '+str(p))
  blocks.append(b.rstrip()+b'\n')
 pots[d]=b''.join(blocks)
for d in sorted(tasks,key=lambda x:(len(parents(x)),str(x))):
 key=str(d.relative_to(root))
 if done(d) or str(d.resolve()) in active:
  print('SKIP complete/active:',key); continue
 if key in jobs:
  print('SKIP previously submitted (review ID before retry):',key,jobs[key]); continue
 backup=d/('backup_'+stamp); backup.mkdir(exist_ok=True)
 for name in ['INCAR','run.slurm','POTCAR']:
  p=d/name
  if p.exists(): shutil.copy2(p,backup/name)
 (d/'POTCAR').write_bytes(pots[d])
 inc=(d/'INCAR').read_text()
 inc=re.sub(r'(?mi)^\s*(KPAR|NCORE|NPAR)\s*=.*$','',inc)
 (d/'INCAR').write_text(inc+'\nKPAR = 1\nNCORE = 8\n')
 text=(d/'run.slurm').read_text()
 lines=[x for x in text.splitlines() if not re.match(r'^#SBATCH\s+(?:-N\b|--nodes\b|--ntasks\b|--ntasks-per-node\b|--mem\b|--mem-per-cpu\b)',x)]
 lines[1:1]=['#SBATCH -N 2','#SBATCH --ntasks=64','#SBATCH --ntasks-per-node=32','#SBATCH --mem=118336M']
 checks=[]
 for up in parents(d):
  rel=__import__('os').path.relpath(up,d)
  checks.append("p=Path(%r); t=(p/'OUTCAR').read_text(errors='replace'); assert 'General timing' in t and 'I REFUSE' not in t and 'electronic self-consistency was not achieved' not in t, 'Upstream failed: '+str(p)"%rel)
  if up.name=='1_relax': checks.append("assert 'reached required accuracy' in t, 'Relaxation not converged'")
 guard="\npython - <<'CHECK_STAGE2'\nfrom pathlib import Path\n"+'\n'.join(checks)+"\nCHECK_STAGE2\n"
 text='\n'.join(lines)+'\n'
 text=text.replace('module purge',guard+'export OMP_NUM_THREADS=1\nexport MKL_NUM_THREADS=1\nmodule purge',1)
 dest=d/'run_safe_2nodes.slurm'; dest.write_text(text)
 if submit:
  deps=[]
  for up in parents(d):
   k=str(up.relative_to(root))
   if done(up): continue
   if k not in jobs: raise SystemExit('Missing upstream job ID: '+k)
   deps.append(jobs[k])
  cmd=['sbatch','--parsable']
  if deps: cmd+=['--dependency=afterok:'+':'.join(deps)]
  job=subprocess.check_output(cmd+[dest.name],cwd=d,text=True).strip().split(';')[0]
  jobs[key]=job; oldfile.write_text(json.dumps(jobs,indent=2))
  print('SUBMITTED',job,key)
 else: print('PREPARED',key)
print('Prepared only. Run with --submit to submit dependencies.' if not submit else 'Submission IDs saved in stage2_job_ids.json')
