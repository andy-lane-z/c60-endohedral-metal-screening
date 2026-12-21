#!/usr/bin/env python3
"""
analyze_round6.py - round 6 (delivery 2026-12-21): filling stage 3 verification.

Reads the curated calculations (HSE gaps, Ba50 band path, full-fill Ca/Ba ADP strain runs,
25/75% rerun failures) and the delivered audit tables, verifies the band edges and ADP fits,
and writes the data files used by the report.

Writes:
  data/gap_comparison.csv        0/50/100% PBE-dense, PBE-path and HSE06 gaps
  data/hse_stage3.csv            HSE runs with convergence markers
  data/adp_fits_stage3.csv       C2D and E1 fits (recomputed from the 17 static points)
  data/adp_points_stage3.csv     the 17 strain points
  data/stage3_jobs.csv           s3 jobs from JOBS.txt
  data/status_summary.csv        status counts of the 74 run directories
  data/band_path_Ba50.csv        Ba50 band path (bands near the gap, relative to E_F)
  data/failure_records_stage3.json
"""
import csv, gzip, json, re, sys
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve()
ROUND = HERE.parent.parent
REPO = ROUND.parent
sys.path.insert(0, str(REPO / 'pilot_2026-11-18' / 'scripts'))
import analyze_pilot as ap

C = ROUND / 'calculations'
D = ROUND / 'data'
D.mkdir(exist_ok=True)
A = ROUND / 'audit'


def read_maybe_gz(path):
    p = Path(path)
    if p.exists():
        return p.read_text(errors='ignore')
    g = p.with_name(p.name + '.gz')
    if g.exists():
        with gzip.open(g, 'rt', errors='ignore') as fh:
            return fh.read()
    return None


def eig_full(path):
    txt = read_maybe_gz(path)
    lines = txt.splitlines()
    idx = 0
    for i, l in enumerate(lines[:12]):
        p = l.split()
        if len(p) == 3 and all(x.isdigit() for x in p):
            idx = i
            break
    ne, nk, nb = [int(x) for x in lines[idx].split()]
    no = ne // 2
    ks, es = [], []
    i = idx + 1
    k = 0
    while i < len(lines) and k < nk:
        if not lines[i].strip():
            i += 1
            continue
        p = lines[i].split()
        ks.append([float(x) for x in p[:3]])
        i += 1
        en = []
        for b in range(nb):
            q = lines[i].split()
            en.append(float(q[1]))
            i += 1
        es.append(en)
        k += 1
    return ne, nk, nb, no, np.array(ks), np.array(es)


def band_edges(path):
    ne, nk, nb, no, ks, es = eig_full(path)
    v = es[:, :no]
    c = es[:, no:]
    vi = np.unravel_index(v.argmax(), v.shape)
    ci = np.unravel_index(c.argmin(), c.shape)
    return dict(nelect=ne, nkpts=nk, nbands=nb, nocc=no,
                vbm=float(v[vi]), cbm=float(c[ci]), gap=float(c.min() - v.max()),
                direct=float((c.min(axis=1) - v.max(axis=1)).min()),
                vbm_k=[round(x, 4) for x in ks[vi[0]].tolist()],
                cbm_k=[round(x, 4) for x in ks[ci[0]].tolist()])


def read_ef(txt):
    m = re.search(r'E-fermi\s*:\s*(-?[0-9.]+)', txt or '')
    return float(m.group(1)) if m else None


def outcar_status(txt):
    return dict(normal='General timing' in txt,
                scf='aborting loop because EDIFF is reached' in txt,
                ionic='reached required accuracy' in txt,
                warnings=txt.count('electronic self-consistency was not achieved'))


def main():
    # ---------------- gap comparison ----------------
    rows = []
    # 50% PBE dense from the round-5 table (same numbers verified in the stage-3 CSV)
    r5 = {}
    f5 = REPO / 'round5_2026-12-18' / 'data' / 'filling_series.csv'
    if f5.exists():
        for r in csv.DictReader(open(f5)):
            r5[r['system']] = r
    h5 = {}
    h5f = REPO / 'round5_2026-12-18' / 'data' / 'hse_gaps.csv'
    if h5f.exists():
        for r in csv.DictReader(open(h5f)):
            h5[r['system']] = r
    # PBE dense
    for key5, name, filling in [('qHP_pristine_0pct', 'qHP_pristine_0pct', 0),
                                ('Ca_qHP_50pct', 'Ca_qHP_50pct', 50), ('Ba_qHP_50pct', 'Ba_qHP_50pct', 50),
                                ('Ca_qHP_100pct', 'Ca_qHP_100pct', 100), ('Ba_qHP_100pct', 'Ba_qHP_100pct', 100)]:
        if key5 in r5:
            r = r5[key5]
            rows.append(dict(system=name, filling_pct=filling,
                             method='PBE dense', gap=r.get('dense_gap'), direct=r.get('dense_direct'),
                             vbm=r.get('dense_vbm'), cbm=r.get('dense_cbm'), vbm_k='', cbm_k='',
                             nk=r.get('dense_nk'), ef=r.get('scf_ef'), status='valid'))
    if 'Sr_qHP' in h5 and h5['Sr_qHP'].get('pbe_gap'):
        rows.append(dict(system='Sr_qHP_100pct', filling_pct=100, method='PBE dense',
                         gap=float(h5['Sr_qHP']['pbe_gap']), direct=None,
                         vbm=float(h5['Sr_qHP']['hse_vbm']) if False else None, cbm=None,
                         vbm_k='', cbm_k='', nk=None, ef=None, status='valid (round 5)'))
    # HSE from this round (stage3) and round 5 (100%)
    hse_info = [('qHP_pristine', 'qHP_pristine', 0, 'stage3'),
                ('Ca_qHP_50pct', 'Ca_qHP_50pct', 50, 'stage3'),
                ('Ba_qHP_50pct', 'Ba_qHP_50pct', 50, 'stage3')]
    for folder, name, filling, src in hse_info:
        p = C / 'hse_gap' / folder
        t = read_maybe_gz(p / 'OUTCAR')
        be = band_edges(p / 'EIGENVAL')
        st = outcar_status(t)
        rows.append(dict(system=name.replace('_qHP_pristine', '_pristine'), filling_pct=filling,
                         method='HSE06', gap=be['gap'], direct=be['direct'], vbm=be['vbm'], cbm=be['cbm'],
                         vbm_k=str(be['vbm_k']), cbm_k=str(be['cbm_k']), nk=be['nkpts'],
                         ef=read_ef(t), status='valid' if st['normal'] and st['scf'] else 'invalid'))
    for r5name, name, filling in [('Ca_qHP', 'Ca_qHP_100pct', 100), ('Ba_qHP', 'Ba_qHP_100pct', 100),
                                  ('Sr_qHP', 'Sr_qHP_100pct', 100)]:
        if r5name in h5 and h5[r5name].get('hse_gap'):
            r = h5[r5name]
            rows.append(dict(system=name, filling_pct=filling, method='HSE06',
                             gap=float(r['hse_gap']), direct=float(r['hse_direct']),
                             vbm=float(r['hse_vbm']), cbm=float(r['hse_cbm']),
                             vbm_k='', cbm_k='', nk=r.get('hse_nk'),
                             ef=float(r['hse_ef']) if r.get('hse_ef') else None,
                             status='valid (round 5)'))
    # Ba50 path
    p = C / 'bands' / 'Ba_qHP_50pct'
    t = read_maybe_gz(p / 'OUTCAR')
    be = band_edges(p / 'EIGENVAL')
    st = outcar_status(t)
    rows.append(dict(system='Ba_qHP_50pct', filling_pct=50, method='PBE path', gap=be['gap'],
                     direct=be['direct'], vbm=be['vbm'], cbm=be['cbm'],
                     vbm_k=str(be['vbm_k']), cbm_k=str(be['cbm_k']), nk=be['nkpts'],
                     ef=read_ef(t), status='valid' if st['normal'] and st['scf'] else 'invalid'))
    # Ca50 path: missing (old OOM only)
    rows.append(dict(system='Ca_qHP_50pct', filling_pct=50, method='PBE path', gap=None, direct=None,
                     vbm=None, cbm=None, vbm_k='', cbm_k='', nk=None, ef=None,
                     status='missing (old bands_50pct OOM)'))
    fields = ['system', 'filling_pct', 'method', 'gap', 'direct', 'vbm', 'cbm', 'vbm_k', 'cbm_k', 'nk', 'ef', 'status']
    with open(D / 'gap_comparison.csv', 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        for r in rows:
            w.writerow(r)

    # ---------------- HSE stage3 table ----------------
    hse = []
    for folder, name in [('qHP_pristine', 'qHP_pristine'), ('Ca_qHP_50pct', 'Ca_qHP_50pct'),
                         ('Ba_qHP_50pct', 'Ba_qHP_50pct')]:
        p = C / 'hse_gap' / folder
        t = read_maybe_gz(p / 'OUTCAR')
        be = band_edges(p / 'EIGENVAL')
        st = outcar_status(t)
        osz = read_maybe_gz(p / 'OSZICAR') or ''
        cga = len(re.findall(r'^CGA:', osz, re.M))
        ms = re.findall(r'energy\(sigma->0\)\s*=\s*(-?[0-9.]+)', t)
        hse.append(dict(system=name, gap=be['gap'], direct=be['direct'], vbm=be['vbm'], cbm=be['cbm'],
                        vbm_k=str(be['vbm_k']), cbm_k=str(be['cbm_k']), nk=be['nkpts'], nbands=be['nbands'],
                        ef=read_ef(t), e0=float(ms[-1]) if ms else None, cga=cga,
                        normal=st['normal'], scf_marker=st['scf'], warnings=st['warnings']))
    with open(D / 'hse_stage3.csv', 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=list(hse[0].keys()))
        w.writeheader(); w.writerows(hse)

    # ---------------- ADP fits (recomputed) ----------------
    J = json.loads((A / '应变数据与初步拟合.json').read_text())
    pts = J['points']
    with open(D / 'adp_points_stage3.csv', 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=list(pts[0].keys()))
        w.writeheader(); w.writerows(pts)
    fits = []
    for sysname in ['Ba_qHP', 'Ca_qHP']:
        for axis in ['x', 'y']:
            pp = sorted([p for p in pts if p['system'] == sysname and
                         (p['strain_tag'] == 'eps_0' or p['strain_tag'].startswith(axis + '_'))],
                        key=lambda p: p['strain'])
            zero = next(p for p in pts if p['system'] == sysname and p['strain_tag'] == 'eps_0')
            if len(pp) != 5:
                fits.append(dict(system=sysname, axis=axis, status='INCOMPLETE: %d/5 static points; no final fit' % len(pp),
                                 C2D_N_per_m=None, energy_R2=None, hole_E1_eV=None, hole_R2=None,
                                 electron_E1_eV=None, electron_R2=None, npoints=len(pp)))
                continue
            x = np.array([p['strain'] for p in pp]); en = np.array([p['energy_sigma0_eV'] for p in pp])
            c = np.polyfit(x, en - en.mean(), 2)
            C2D = 2 * c[0] / zero['area_A2'] * 16.02176634
            r2 = 1 - np.sum((en - en.mean() - np.polyval(c, x)) ** 2) / np.sum((en - en.mean()) ** 2)
            rec = dict(system=sysname, axis=axis, status='preliminary; mass/applicability not evaluated',
                       C2D_N_per_m=float(C2D), energy_R2=float(r2), npoints=len(pp))
            for field, label in [('VBM_vac_eV', 'hole'), ('CBM_vac_eV', 'electron')]:
                y = np.array([p[field] for p in pp]); q = np.polyfit(x, y, 1)
                rr = 1 - np.sum((y - np.polyval(q, x)) ** 2) / np.sum((y - y.mean()) ** 2)
                rec[label + '_E1_eV'] = float(q[0]); rec[label + '_R2'] = float(rr)
            fits.append(rec)
    with open(D / 'adp_fits_stage3.csv', 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=list(fits[0].keys()))
        w.writeheader(); w.writerows(fits)

    # ---------------- jobs & status ----------------
    jobs = []
    for line in (A / 'JOBS.txt').read_text().splitlines():
        p = line.split('|')
        if len(p) >= 5 and p[0] != 'JobID':
            jobs.append(dict(jobid=p[0], jobname=p[1], state=p[2], exitcode=p[3], elapsed=p[4]))
    with open(D / 'stage3_jobs.csv', 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=list(jobs[0].keys()))
        w.writeheader(); w.writerows(jobs)
    st_rows = list(csv.DictReader(open(A / '运行状态核查.csv', encoding='utf-8-sig')))
    from collections import Counter
    summary = []
    for key in ['normal_end', 'electronic_convergence_marker', 'ionic_converged', 'SCF_warnings']:
        for val, n in Counter(str(r.get(key, '')) for r in st_rows).items():
            summary.append(dict(field=key, value=val, count=n))
    summary.append(dict(field='rows', value='all', count=len(st_rows)))
    with open(D / 'status_summary.csv', 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=['field', 'value', 'count'])
        w.writeheader(); w.writerows(summary)

    # ---------------- Ba50 band path ----------------
    p = C / 'bands' / 'Ba_qHP_50pct'
    ne, nk, nb, no, ks, es = eig_full(p / 'EIGENVAL')
    ef = read_ef(read_maybe_gz(p / 'OUTCAR'))
    band_rows = []
    lo = max(0, no - 6); hi = min(nb, no + 8)
    for k in range(nk):
        for b in range(lo, hi):
            band_rows.append(dict(k_index=k, kx=round(float(ks[k, 0]), 5), ky=round(float(ks[k, 1]), 5),
                                  band=b + 1, energy_rel_ef=float(es[k, b] - ef)))
    with open(D / 'band_path_Ba50.csv', 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=['k_index', 'kx', 'ky', 'band', 'energy_rel_ef'])
        w.writeheader(); w.writerows(band_rows)

    # ---------------- failure records ----------------
    failures = [
        dict(system='Ba_qHP_25pct (s3 rerun)', job='30463582', status='CANCELLED by user after divergence (9:13)',
             evidence='SCF energies ~1e9 eV; canceled 2026-12-19T15:12:33'),
        dict(system='Ca_qHP_25pct (s3 rerun)', job='30463583', status='CANCELLED by user after divergence (8:01)',
             evidence='SCF energies ~1e9 eV; canceled 2026-12-19T15:12:33'),
        dict(system='Ba_qHP_75pct (s3 rerun)', job='30463585', status='CANCELLED by user after divergence (7:47)',
             evidence='SCF energies ~1e9 eV; canceled 2026-12-19T15:12:33'),
        dict(system='Ca_qHP_75pct (s3 rerun)', job='30463586', status='CANCELLED by user after divergence (7:18)',
             evidence='SCF energies ~1e9 eV; canceled 2026-12-19T15:12:33'),
        dict(system='Ba_qHP_50pct bands (old)', job='30463573', status='OUT_OF_MEMORY',
             evidence='4 oom_kill events; EIGENVAL/OUTCAR truncated; superseded by bands_retry_mem180G'),
        dict(system='Ca_qHP_50pct bands (old)', job='30463575', status='OUT_OF_MEMORY',
             evidence='5 oom_kill events; no usable band structure; retry still missing'),
        dict(system='Ca_qHP y_p1.0pct 2_static', job='30477680', status='FAILED (exit 127, 4 s)',
             evidence='no OUTCAR; empty err; only INCAR/KPOINTS present; root cause still unknown'),
    ]
    (D / 'failure_records_stage3.json').write_text(json.dumps(failures, indent=2))
    with open(D / 'failure_records_stage3.md', 'w') as fh:
        fh.write('| System | job | status | evidence |\n|---|---|---|---|\n')
        for r in failures:
            fh.write('| %s | %s | %s | %s |\n' % (r['system'], r['job'], r['status'], r['evidence']))

    def fmt(v, n=6):
        if v in (None, ''):
            return 'n/a'
        try:
            return ('%.' + str(n) + 'f') % float(v)
        except Exception:
            return str(v)
    print('=== gap comparison ===')
    for r in rows:
        print('%-18s %3s%% %-10s gap=%s direct=%s nk=%s EF=%s %s' % (
            r['system'], r['filling_pct'], r['method'],
            fmt(r['gap']), fmt(r['direct']), r['nk'], fmt(r['ef'], 4), r['status']))
    print('=== HSE ===')
    for r in hse:
        print(r['system'], 'gap=%.6f' % r['gap'], 'direct=%.6f' % r['direct'], 'EF=%.4f' % r['ef'],
              'CGA=%d' % r['cga'], 'normal=%s scf=%s warn=%s' % (r['normal'], r['scf_marker'], r['warnings']))
    print('=== ADP fits ===')
    for r in fits:
        print(r['system'], r['axis'], r['status'], 'C2D=%s' % r['C2D_N_per_m'],
              'energyR2=%s' % r['energy_R2'], 'holeE1=%s R2=%s' % (r.get('hole_E1_eV'), r.get('hole_R2')),
              'electronE1=%s R2=%s' % (r.get('electron_E1_eV'), r.get('electron_R2')))
    print('=== status ===')
    for r in summary:
        print(r['field'], r['value'], r['count'])


if __name__ == '__main__':
    main()
