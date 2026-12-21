from pathlib import Path
import re,json,csv
import numpy as np
O=Path(__file__).resolve().parent.parent;D=O/'计算数据'
def eigen(p):
 with p.open() as f:
  for _ in range(5):f.readline()
  ne,nk,nb=map(int,f.readline().split());ener=[];occs=[];ks=[]
  for _ in range(nk):
   line=f.readline()
   while not line.strip():line=f.readline()
   ks.append(list(map(float,line.split()[:3])));ee=[];oo=[]
   for _ in range(nb):
    row=f.readline().split();ee.append(float(row[1]));oo.append(float(row[2]))
   ener.append(ee);occs.append(oo)
 e=np.array(ener);oc=np.array(occs);iv=ne//2-1;ic=iv+1
 v=e[:,iv];c=e[:,ic];vi=int(v.argmax());ci=int(c.argmin())
 return {'nelect':ne,'nkpts':nk,'nbands':nb,'VBM_eV':float(v[vi]),'CBM_eV':float(c[ci]),'gap_eV':float(c.min()-v.max()),'minimum_direct_gap_eV':float((c-v).min()),'VBM_k':ks[vi],'CBM_k':ks[ci],'VBM_occupation':float(oc[vi,iv]),'CBM_occupation':float(oc[ci,ic])}
status=[];bands=[]
for p in sorted(D.rglob('OUTCAR')):
 t=p.read_text(errors='replace');folder=p.parent;normal='General timing' in t;scf='aborting loop because EDIFF is reached' in t;ionic='reached required accuracy' in t
 warnings=t.count('electronic self-consistency was not achieved');osz=folder/'OSZICAR';steps=len(re.findall(r'^\s*\d+\s+F=',osz.read_text(errors='replace'),re.M)) if osz.exists() else 0
 r={'path':str(folder.relative_to(D)).replace('\\','/'),'normal_end':normal,'electronic_convergence_marker':scf,'ionic_converged':ionic,'SCF_warnings':warnings,'ionic_summaries':steps}
 status.append(r)
 if normal and scf and (folder/'EIGENVAL').exists():
  try:
   b=eigen(folder/'EIGENVAL');b.update(r);bands.append(b)
  except Exception as exc:print('EIGENVAL_PARSE',r['path'],exc)
(O/'运行状态核查.json').write_text(json.dumps(status,ensure_ascii=False,indent=2),encoding='utf-8')
(O/'能级复算.json').write_text(json.dumps(bands,ensure_ascii=False,indent=2),encoding='utf-8')
for name,rows in [('运行状态核查.csv',status),('带隙与带边核查.csv',bands)]:
 if rows:
  with (O/name).open('w',encoding='utf-8-sig',newline='') as f:
   w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
print('Normal',sum(x['normal_end'] for x in status),'OUTCAR',len(status))
for b in bands:
 if '/hse_gap/' in b['path'] or 'bands_retry' in b['path'] or '/3_dense_dos_boltztrap' in b['path']:
  print(b['path'],{k:b[k] for k in ['gap_eV','VBM_k','CBM_k','nelect','nkpts','nbands','SCF_warnings']})

from pathlib import Path
import json,re,csv
import numpy as np
O=Path(__file__).resolve().parent.parent;D=O/'计算数据'
bands=json.loads((O/'能级复算.json').read_text(encoding='utf-8'));vac={r['path'].rsplit('/',1)[0]:r for r in json.loads((O/'静电势复算.json').read_text())};points=[];fits=[]
for b in bands:
 path=b['path']
 if '/adp_strain/' not in path or not path.endswith('/2_static'):continue
 d=D/path;parts=Path(path).parts;system=parts[-3];tag=parts[-2]
 strain=0.0 if tag=='eps_0' else float(tag.split('_')[1][1:-3])/100*(-1 if '_m' in tag else 1)
 t=(d/'OUTCAR').read_text(errors='replace');matches=re.findall(r'energy\(sigma->0\)\s*=\s*([-+\d.Ee]+)',t)
 if not matches:raise RuntimeError('No energy '+path)
 lines=(d/'POSCAR').read_text().splitlines();lat=np.array([[float(x) for x in s.split()] for s in lines[2:5]])*float(lines[1]);area=float(np.linalg.norm(np.cross(lat[0],lat[1])))
 v=vac[path];points.append({'system':system,'strain_tag':tag,'strain':strain,'energy_sigma0_eV':float(matches[-1]),'area_A2':area,'VBM_vac_eV':b['VBM_eV']-v['vacuum_max_eV'],'CBM_vac_eV':b['CBM_eV']-v['vacuum_max_eV'],'vacuum_max_eV':v['vacuum_max_eV'],'boundary_range_eV':v['boundary_range_eV']})
for system in ['Ba_qHP','Ca_qHP']:
 subset=[p for p in points if p['system']==system];zero=next(p for p in subset if p['strain_tag']=='eps_0')
 for axis in ['x','y']:
  pp=sorted([p for p in subset if p['strain_tag']=='eps_0' or p['strain_tag'].startswith(axis+'_')],key=lambda p:p['strain'])
  if len(pp)!=5:
   fits.append({'system':system,'axis':axis,'status':'INCOMPLETE: '+str(len(pp))+'/5 static points; no final fit'});continue
  x=np.array([p['strain'] for p in pp]);en=np.array([p['energy_sigma0_eV'] for p in pp]);c=np.polyfit(x,en-en.mean(),2)
  r={'system':system,'axis':axis,'status':'preliminary fit; effective mass and applicability not evaluated','C2D_N_m':float(2*c[0]/zero['area_A2']*16.02176634),'energy_R2':float(1-np.sum((en-en.mean()-np.polyval(c,x))**2)/np.sum((en-en.mean())**2))}
  for field,label in [('VBM_vac_eV','hole'),('CBM_vac_eV','electron')]:
   y=np.array([p[field] for p in pp]);q=np.polyfit(x,y,1);r[label+'_E1_eV']=float(q[0]);r[label+'_R2']=float(1-np.sum((y-np.polyval(q,x))**2)/np.sum((y-y.mean())**2))
  fits.append(r)
(O/'应变数据与初步拟合.json').write_text(json.dumps({'points':points,'fits':fits},ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(fits,indent=2))
# Include every input directory in task audit, even those with no OUTCAR.
status=json.loads((O/'运行状态核查.json').read_text(encoding='utf-8'));known={r['path'] for r in status}
for run in D.rglob('run.slurm'):
 key=str(run.parent.relative_to(D)).replace('\\','/')
 if key not in known:status.append({'path':key,'normal_end':False,'electronic_convergence_marker':False,'ionic_converged':False,'SCF_warnings':None,'ionic_summaries':0,'note':'OUTCAR missing; see JOBS.txt for unsubmitted/cancelled/startup failure'})
fields=sorted({k for r in status for k in r})
with (O/'运行状态核查.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(status)
(O/'运行状态核查.json').write_text(json.dumps(status,ensure_ascii=False,indent=2),encoding='utf-8')
