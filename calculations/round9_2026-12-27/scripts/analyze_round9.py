#!/usr/bin/env python3
"""
analyze_round9.py - round 9 (deliveries 2026-12-27):
  (a) failure records of tasks 06, 07 and 17 (EDWAV in rot.F:805 at DAV step 5/6)
  (b) cage weights from the delivered PROCAR small tables (Ca@qHP 50%, Ba@qHP 50%, Na@qHP 100%)

Reads the curated raw logs in calculations/failed/ and the delivered CSVs in
calculations/cage_weights/, recomputes every number of the delivered summary and writes:
  data/failed_jobs.csv        one row per failed job (settings, last SCF step/energy, EDWAV value)
  data/failed_scf_steps.csv   the DAV trace of the failed SCF runs (energy, dE, rms)
  data/cage_weights_bands.csv VBM/CBM: band width and projected weights (normalised)
  data/cage_weights_all_bands.csv  the 20 bands around the gap: share on the metal cage vs band
  data/cage_weights_k.csv     per-k energy and weights of the VBM/CBM
  data/task_status_2026-12-27.csv  status/recommendation of tasks 06-18
  data/verification.csv       recomputed vs delivered summary (18 values) and failure checks
"""
import csv, gzip, json, re
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve()
ROUND = HERE.parent.parent
CALC = ROUND / 'calculations'
D = ROUND / 'data'
D.mkdir(exist_ok=True)
FAIL = CALC / 'failed'
CAGE = CALC / 'cage_weights'
A = ROUND / 'audit'

SYSTEMS = {
    'Ca_qHP_50pct': dict(csv='cage_weights__transport_stage4_inputs__2_bands_Ca_qHP_50pct.csv', label='Ca@qHP 50%',
                         metal='Ca', network='qHP', filling=50, cages=['cage1'], empty=True, second='empty'),
    'Ba_qHP_50pct': dict(csv='cage_weights__bands_retry_mem180G__Ba_qHP_50pct.csv', label='Ba@qHP 50%',
                         metal='Ba', network='qHP', filling=50, cages=['cage1'], empty=True, second='empty'),
    'Na_qHP_100pct': dict(csv='cage_weights__Na_qHP__2_bands.csv', label='Na@qHP 100%',
                          metal='Na', network='qHP', filling=100, cages=['cage1', 'cage2'], empty=False, second='cage2'),
}


def read_rows(p):
    return list(csv.DictReader(open(p)))


def read_maybe_gz(p):
    p = Path(p)
    if p.exists():
        return p.read_text(errors='ignore')
    g = p.with_name(p.name + '.gz')
    if g.exists():
        with gzip.open(g, 'rt', errors='ignore') as fh:
            return fh.read()
    return ''


def incar(p):
    kv = {}
    for l in read_maybe_gz(p).splitlines():
        l = l.split('!')[0].split('#')[0]
        for part in l.split(';'):
            if '=' in part:
                k, v = part.split('=', 1); kv[k.strip().upper()] = v.strip()
    return kv


def failed_jobs():
    info = [
        ('06_Ba50_zigzag', '06', '1b_scf_algo_all', '30654716', '06_Ba50_zigzag/1b_scf_algo_all', 242, 980, -2152.3,
         '1_scf (ALGO=Normal) diverged (earlier run, log not in package); 1b (ALGO=All, random start) stopped at DAV 5',
         'round 7 1_relax reached 24 ionic steps, Fmax 0.025249 eV/A, E0 -2152.29936786 eV'),
        ('07_Ba50_double', '07', '1b_scf_algo_all', '30654717', '07_Ba50_double/1b_scf_algo_all', 242, 980, -2152.3,
         '1_scf (ALGO=Normal) diverged (earlier run, log not in package); 1b (ALGO=All, random start) stopped at DAV 5',
         'round 7 1_relax reached 32 ionic steps, Fmax 0.031028 eV/A, E0 -2152.28617981 eV'),
        ('17_Ba25', '17', '1_relax', '30640976', '17_Ba25/1_relax', 241, 970, -2153.0,
         'third restart of 1_relax: DAV 5 then EDWAV; no ionic step finished in this run',
         'per collaborator: run 1 finished 8 ionic steps, run 2 finished 5; run_1/run_2 logs not in package'),
    ]
    rows, steps = [], []
    for name, task, sub, job, rel, atoms, nelect, ref, what, hist in info:
        d = FAIL / rel
        osz = read_maybe_gz(d / 'OSZICAR')
        traj = []
        for line in osz.splitlines():
            m = re.match(r'^\s*(DAV|CG|RMM):\s+(\d+)\s+(\S+)\s+(\S+)\s+(\S+)\s+(\S+)', line)
            if m:
                traj.append((int(m.group(2)), float(m.group(3)), float(m.group(4)), float(m.group(5)), float(m.group(6)), m.group(1)))
        for st, en, de, deps, rms, algo in traj:
            steps.append(dict(system=name, task=task, run=sub, algo_line=algo, step=st, energy_eV=en, dE_eV=de, rms=rms))
        log = read_maybe_gz(d / 'vasp.log')
        els = [x.strip().strip('|').strip() for x in re.findall(r'EDWAV:[^\n]*', log)]
        edwav = els[-1] if els else ''
        edwav_n = len(els)
        edwav_values = '; '.join(sorted(set(e.split()[-1] for e in els)))
        rotline = 'internal error in: rot.F  at line: 805' in log
        kv = incar(d / 'INCAR')
        kp = [l.split() for l in read_maybe_gz(d / 'KPOINTS').splitlines() if l.strip()]
        kmesh = 'x'.join(kp[3][:2]) + 'x1' if len(kp) > 3 else ''
        rows.append(dict(system=name, task=task, run=sub, jobid=job, atoms=atoms, nelect=nelect,
                         algo=kv.get('ALGO', ''), time=kv.get('TIME', ''), nelm=kv.get('NELM', ''),
                         sigma=kv.get('SIGMA', ''), ismear=kv.get('ISMEAR', ''), ncore=kv.get('NCORE', ''),
                         kpar=kv.get('KPAR', ''), kmesh=kmesh, lwave=kv.get('LWAVE', ''), lcharg=kv.get('LCHARG', ''),
                         last_dav=traj[-1][0] if traj else '', last_energy_eV=traj[-1][1] if traj else '',
                         reference_eV=ref, edwav=edwav, edwav_lines=edwav_n, edwav_values=edwav_values,
                         rot_F_805=rotline, what=what, history=hist))
    with open(D / 'failed_jobs.csv', 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
    with open(D / 'failed_scf_steps.csv', 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=list(steps[0].keys())); w.writeheader(); w.writerows(steps)
    return rows, steps


def band_tables():
    bands, allb, krows, ver = [], [], [], []
    delivered = {}
    for line in (A / 'cage_weights_summary.txt').read_text().splitlines():
        m = re.search(r'^(\S+?)(?:__| ->).*?\n?', line)
        if '->' in line:
            key = line.split(' -> ')[0]
            delivered[key] = []
        if '第 ' in line and '带' in line:
            delivered[list(delivered)[-1]].append(line)
    for key, meta in SYSTEMS.items():
        rows = read_rows(CAGE / meta['csv'])
        groups = ['cage1'] + (['cage2'] if 'cage2' in rows[0] else []) + (['empty'] if 'empty' in rows[0] else []) + ['metal']
        maxocc = max(float(r['occupation']) for r in rows)
        mean_occ = {}
        for b in sorted(set(int(r['band']) for r in rows)):
            br = [r for r in rows if int(r['band']) == b]
            mean_occ[b] = sum(float(r['kweight']) * float(r['occupation']) for r in br)
        top = max([b for b, o in mean_occ.items() if o > 0.5 * maxocc] or [min(mean_occ)])
        roles = {top: 'VBM', top + 1: 'CBM'}
        for b in sorted(mean_occ):
            br = [r for r in rows if int(r['band']) == b]
            E = np.array([float(r['energy_eV']) for r in br]); kw = np.array([float(r['kweight']) for r in br])
            W = {g: float((kw * np.array([float(r[g]) for r in br])).sum()) for g in groups}
            tot = sum(W.values()) or 1.0
            pct = {g: 100 * W[g] / tot for g in groups}
            mc = sum(pct[g] for g in meta['cages'])
            rec = dict(system=key, label=meta['label'], network=meta['network'], metal=meta['metal'],
                       filling_pct=meta['filling'], band=b, band_offset=b - top, role=roles.get(b, 'other'),
                       energy_min_eV=float(E.min()), energy_max_eV=float(E.max()), width_meV=1000 * float(E.max() - E.min()),
                       metal_cage_pct=mc, cage1_pct=pct['cage1'],
                       cage2_pct=pct.get('cage2', ''), empty_cage_pct=pct.get('empty', ''),
                       metal_atom_pct=pct['metal'], projection_sum=tot)
            allb.append(rec)
            if b in roles:
                bands.append(rec)
                for r in br:
                    w = {g: float(r[g]) for g in groups}; tt = sum(w.values()) or 1.0
                    krows.append(dict(system=key, band=b, role=roles[b], k=int(r['k']), kx=float(r['kx']), ky=float(r['ky']),
                                      energy_eV=float(r['energy_eV']),
                                      metal_cage_frac=sum(w[g] for g in meta['cages']) / tt,
                                      empty_frac=w.get('empty', 0) / tt, metal_frac=w['metal'] / tt))
                # verification against delivered summary
                pref = meta['csv'][len('cage_weights__'):-4]
                txt = delivered[pref][len([x for x in bands if x['system'] == key]) - 1]
                want = dict(re.findall(r'(笼 \d|空笼|金属) (\d+) %', txt))
                got = {'笼 1': round(pct['cage1']), '金属': round(pct['metal'])}
                if 'cage2' in pct:
                    got['笼 2'] = round(pct['cage2'])
                if 'empty' in pct:
                    got['空笼'] = round(pct['empty'])
                ok = all(abs(got.get(k, -1) - int(v)) == 0 for k, v in want.items())
                ver.append(dict(check=f'cage weights {key} band {b} ({roles[b]})', value='; '.join(f'{g} {pct[g]:.1f}%' for g in groups),
                                expected=txt.strip(), match=ok))
    with open(D / 'cage_weights_bands.csv', 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=list(bands[0].keys())); w.writeheader(); w.writerows(bands)
    with open(D / 'cage_weights_all_bands.csv', 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=list(allb[0].keys())); w.writeheader(); w.writerows(allb)
    with open(D / 'cage_weights_k.csv', 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=list(krows[0].keys())); w.writeheader(); w.writerows(krows)
    return bands, allb, krows, ver


def main():
    fj, steps = failed_jobs()
    bands, allb, krows, ver_band = band_tables()
    # task status / scheduling
    sched = [
        ('06', 'Ba@qHP 50% zigzag SCF+DOS', 'failed (EDWAV at DAV 5 in 1b ALGO=All; 1_scf ALGO=Normal diverged)', 'hold; retry with a converged starting guess / smaller TIME (see report)'),
        ('07', 'Ba@qHP 50% double-rows SCF+DOS', 'failed (EDWAV at DAV 5 in 1b ALGO=All; 1_scf ALGO=Normal diverged)', 'hold; retry with a converged starting guess / smaller TIME'),
        ('08', 'Ba@qHP 50% DPT', 'running: 14/18 (per collaborator)', 'let it finish'),
        ('09', 'Sr@qTP2 50%', 'relax + SCF done; dense mesh running (per collaborator)', 'continue; HSE after dense'),
        ('10', 'Ca@qTP2 50%', 'not started', 'submit now (121-atom cell, same as 09; lowest risk)'),
        ('11', 'Sr@qTP2 25%', 'not started', 'submit now (241 atoms, qTP2; watch first 1-2 h)'),
        ('12', 'Sr@qTP2 75%', 'not started', 'submit now (241 atoms, qTP2; watch first 1-2 h)'),
        ('13', 'Ca@qTP2 25%', 'not started', 'submit now (241 atoms, qTP2; watch first 1-2 h)'),
        ('14', 'Ca@qTP2 75%', 'not started', 'submit now (241 atoms, qTP2; watch first 1-2 h)'),
        ('15', 'Ca@qHP 25%', 'not started', 'hold until 17 is fixed (same qHP 25/75% family)'),
        ('16', 'Ca@qHP 75%', 'not started', 'hold until 17 is fixed'),
        ('17', 'Ba@qHP 25%', 'failed: run 1 8 ionic steps, run 2 5 ionic steps, run 3 EDWAV at DAV 5', 'hold; retry with a converged starting guess / smaller TIME'),
        ('18', 'Ba@qHP 75%', 'not started', 'hold until 17 is fixed'),
    ]
    with open(D / 'task_status_2026-12-27.csv', 'w', newline='') as fh:
        w = csv.writer(fh); w.writerow(['task', 'system', 'status_2026-12-27', 'recommendation']); w.writerows(sched)
    # verification summary
    ver = [dict(check='failed jobs: EDWAV at rot.F:805 (gradient not orthogonal)', value=sum(bool(r['rot_F_805']) and 'gradient is not orthogonal' in r['edwav'] for r in fj), expected='3/3', match=all(bool(r['rot_F_805']) and 'gradient is not orthogonal' in r['edwav'] for r in fj)),
           dict(check='failed jobs: last DAV step', value='; '.join(f"{r['system']}={r['last_dav']}" for r in fj), expected='5 for all three', match=all(r['last_dav'] == 5 for r in fj))]
    ver += [{k: x.get(k, '') for k in ('check', 'value', 'expected', 'match')} for x in ver_band]
    with open(D / 'verification.csv', 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=['check', 'value', 'expected', 'match']); w.writeheader(); w.writerows(ver)
    print('=== failed jobs ===')
    for r in fj:
        print(r['system'], 'DAV', r['last_dav'], 'E', r['last_energy_eV'], '|', r['edwav'])
    print('=== cage bands ===')
    for r in bands:
        print(r['label'], r['role'], 'band', r['band'], 'width %.1f meV' % r['width_meV'],
              'metal_cage %.1f%%' % r['metal_cage_pct'], 'cage1 %.1f%%' % r['cage1_pct'],
              ('cage2 %.1f%%' % r['cage2_pct']) if r['cage2_pct'] != '' else ('empty %.1f%%' % r['empty_cage_pct']),
              'metal %.1f%%' % r['metal_atom_pct'])
    print('=== all-band max metal atom % ===')
    for key in SYSTEMS:
        q = [r for r in allb if r['system'] == key]
        mx = max(q, key=lambda r: float(r['metal_atom_pct']))
        print(key, 'max metal atom %.1f%% (band %d)' % (float(mx['metal_atom_pct']), mx['band']))
    print('=== verification ===')
    for x in ver:
        print(x['check'], 'match', x.get('match'))
    print('rows:', len(fj), len(steps), len(bands), len(allb), len(krows))


if __name__ == '__main__':
    main()
