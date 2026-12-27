#!/usr/bin/env python3
"""Build calculations/CALCULATION_INDEX.csv: one row per VASP calculation folder (a folder with an INCAR).

usage:  python3 calculations/build_index.py
Re-run it after adding a new round.  Columns:
  stage, path (relative to calculations/), metal, host, task, filling_pct, spin, nsw, functional,
  outputs present, normal_end, n_ionic, last_scf_steps, nelm, scf_at_nelm, fmax_eVA, E0_eV, mag_uB, status
status: ok = finished normally, last SCF below NELM and (for relaxations) Fmax <= 0.02 eV/A;
        check = finished but SCF hit NELM or force above 0.02; failed = no normal end;
        no_outcar = OUTCAR not in the repository (see the stage README: some raw files are in GitHub Releases).
"""
import csv, gzip, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
EL = ['Li', 'Na', 'K', 'Rb', 'Cs', 'Be', 'Mg', 'Ca', 'Sr', 'Ba', 'Sc', 'Ti', 'V', 'Cr', 'Mn', 'Fe', 'Co', 'Ni', 'Cu',
      'Zn', 'Y', 'Zr', 'Nb', 'Mo', 'Tc', 'Ru', 'Rh', 'Pd', 'Ag', 'Cd', 'Al', 'Ga', 'In', 'Sn']
OUTS = ['OUTCAR', 'OSZICAR', 'CONTCAR', 'EIGENVAL', 'DOSCAR', 'PROCAR', 'vasprun.xml', 'LOCPOT', 'XDATCAR']


def read(p):
    for q in (p, p + '.gz'):
        if os.path.exists(q):
            return gzip.open(q, 'rt', errors='replace').read() if q.endswith('.gz') else open(q, errors='replace').read()
    return None


def incar(d):
    t = read(f'{d}/INCAR') or ''
    kv = {}
    for l in t.split('\n'):
        l = l.split('!')[0].split('#')[0]
        for part in l.split(';'):
            if '=' in part:
                k, v = part.split('=', 1); kv[k.strip().upper()] = v.strip()
    return kv


SHORT = {'06_Ba50_zigzag': '06_Ba_qHP_50pct_zigzag', '07_Ba50_double': '07_Ba_qHP_50pct_double_rows', '17_Ba25': '17_Ba_qHP_25pct'}     # folder names of round 9


def classify(rel, kv):
    p = rel.replace('-', '_')
    for a, b in SHORT.items(): p = p.replace(a, b)
    p = re.sub(r'/run_\d+$', '', p); toks = re.split(r'[/_]', p)
    metal = next((t for t in toks if t in EL), '')
    if 'pristine' in p or 'no_metal' in p or ('REF' in p and ('C60' in p or 'network' in p)):
        metal = ''
    host = 'bulk' if 'bulk' in p else 'qTP2' if 'qTP2' in p else 'qHP' if 'qHP' in p else \
        'isolated' if ('isolated' in p or 'center' in p or 'C60' in p) else ''
    if 'round0' in p:
        host = 'isolated (centre start)'
    f = re.search(r'_(25|50|75)pct', p)
    filling = f.group(1) if f else ('100' if metal and host in ('qHP', 'qTP2') else '0' if host in ('qHP', 'qTP2') else '')
    if 'adp_strain' in p or re.search(r'/(eps_0|[xy]_[mp]\d\.\dpct)(/|$)', p):
        task = 'ADP strain ' + ('relax' if '1_relax' in p else 'static')
    elif kv.get('LHFCALC', '').upper().startswith(('.T', 'T')):
        task = 'HSE06 static'
    elif 'dense' in p or p.endswith('/2_dos'):
        task = 'dense-mesh DOS / BoltzTraP'
    elif kv.get('ICHARG') == '11' or 'bands' in p:
        task = 'band path (non-SCF)'
    elif 'hessian' in p or 'vibration' in p or kv.get('IBRION') in ('5', '6', '7', '8'):
        task = 'metal Hessian (finite differences)'
    elif kv.get('NSW', '0') in ('0', ''):
        task = 'static SCF'
    else:
        task = 'structure relaxation'
    spin = kv.get('NUPDOWN', '') and f"NUPDOWN={kv['NUPDOWN']}" or ('ISPIN=' + kv.get('ISPIN', '1'))
    return metal, host, task, filling, spin


R3B = {r['path']: r for r in csv.DictReader(open(f'{HERE}/round3b_2026-12-04/data/round3b_cases.csv'))}
rows = []
for dp, dn, fn in os.walk(HERE):
    dn.sort()
    if 'INCAR' not in fn:
        continue
    rel = os.path.relpath(dp, HERE); stage = rel.split('/')[0]; kv = incar(dp)
    metal, host, task, filling, spin = classify(rel, kv)
    present = [o for o in OUTS if os.path.exists(f'{dp}/{o}') or os.path.exists(f'{dp}/{o}.gz')]
    osz = read(f'{dp}/OSZICAR') or ''; out = read(f'{dp}/OUTCAR')
    F = re.findall(r'^\s*\d+ F=.*$', osz, re.M); n_ionic = len(F)
    E0 = re.findall(r'E0=\s*(-?[\d.E+-]+)', F[-1]) if F else []
    mag = re.findall(r'mag=\s*(-?[\d.E+-]+)', F[-1]) if F else []
    blocks = re.split(r'^\s*\d+ F=.*$', osz, flags=re.M)
    last = blocks[-2] if len(blocks) > 1 else blocks[-1]
    last_scf = len(re.findall(r'^(DAV|RMM|CG |SDA|DMP)', last, re.M)) or ''
    nelm = int(kv.get('NELM', '60').split()[0]) if kv.get('NELM', '60').split()[0].isdigit() else 60
    fmax = ''
    if out is not None:
        normal = 'General timing' in out
        i = out.rfind('TOTAL-FORCE')
        if i > 0:
            seg = out[i:].split('\n')[2:]
            fr = []
            for l in seg:
                if l.startswith(' ---'):
                    break
                v = l.split()
                if len(v) >= 6:
                    fr.append(sum(float(x) ** 2 for x in v[3:6]) ** 0.5)
            fmax = round(max(fr), 4) if fr else ''
        if not E0:
            E = re.findall(r'energy\(sigma->0\) =\s*(-?\d+\.\d+)', out); E0 = E[-1:]
    else:
        normal = None
    relax = task.endswith('relaxation') or task == 'ADP strain relax'
    if normal is None and stage == 'round3b_2026-12-04':   # OUTCARs are in the Release; use the round's own check
        c = R3B.get(os.path.relpath(dp, f'{HERE}/round3b_2026-12-04/calculations'), {})
        normal = c.get('normal_end') == 'True'; fmax = round(float(c['fmax']), 4) if c.get('fmax') else ''
        status = 'ok' if c.get('usable') == 'True' else 'failed' if not normal else 'check'
    elif normal is None:
        status = 'no_outcar'
    elif not normal:
        status = 'failed'
    elif (last_scf and last_scf >= nelm) or (relax and fmax != '' and fmax > 0.02):
        status = 'check'
    else:
        status = 'ok'
    rows.append(dict(stage=stage, path=rel, metal=metal, host=host, task=task, filling_pct=filling, spin=spin,
                     nsw=kv.get('NSW', ''), functional='HSE06' if task.startswith('HSE') else
                     ('PBE+D3' if kv.get('IVDW') in ('11', '12') else 'PBE'),
                     outputs=' '.join(present), normal_end='' if normal is None else normal, n_ionic=n_ionic,
                     last_scf_steps=last_scf, nelm=nelm, scf_at_nelm=bool(last_scf and last_scf >= nelm),
                     fmax_eVA=fmax, E0_eV=E0[-1] if E0 else '', mag_uB=mag[-1] if mag else '', status=status))
rows.sort(key=lambda r: r['path'])
with open(f'{HERE}/CALCULATION_INDEX.csv', 'w', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
from collections import Counter
print(len(rows), 'calculations'); print(Counter((r['stage'], r['status']) for r in rows))
