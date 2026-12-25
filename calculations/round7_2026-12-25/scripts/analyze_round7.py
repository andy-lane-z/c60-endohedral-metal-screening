#!/usr/bin/env python3
"""
analyze_round7.py - round 7 (delivery 2026-12-25): transport stage 4 + electronic screening.

Verifies the delivered summary table against the EIGENVAL/OUTCAR files and writes:
  data/verification.csv           every run in 01_summary.csv, re-checked
  data/qTP2_full_filling.csv      A group Ca/Sr/Ba@qTP2: PBE and HSE gaps, scissors, screening
  data/path_gaps.csv              Ca50/Ba50 paths and qTP2 PBE paths vs dense gaps
  data/adp_stage4_core.csv        ADP with core reference, 5-point Ca y included
  data/adp_ca_y_update.csv        historical 4-point vs updated 5-point Ca y
  data/adp_core_vs_vacmax.csv     core vs vacmax reference (historical 4-point files)
  data/b_group.csv                Ba 50% two arrangements: steps, Fmax, E0, status
  data/b_group_fmax.csv           Fmax vs ionic step for the two B runs
  data/stage4_jobs.csv            stage-4 and electronic job ids / status
  data/band_path_Ca50.csv         Ca50 bands near the gap (for the figure)
  data/failure_records_stage4.json/.md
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
A = ROUND / 'audit'
D.mkdir(exist_ok=True)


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
    if txt is None:
        return None
    L = txt.splitlines()
    idx = 0
    for i, l in enumerate(L[:12]):
        p = l.split()
        if len(p) == 3 and all(x.isdigit() for x in p):
            idx = i
            break
    ne, nk, nb = [int(x) for x in L[idx].split()]
    no = ne // 2
    ks, es = [], []
    i = idx + 1
    k = 0
    while i < len(L) and k < nk:
        if not L[i].strip():
            i += 1
            continue
        p = L[i].split()
        ks.append([float(x) for x in p[:3]])
        i += 1
        en = []
        for b in range(nb):
            q = L[i].split()
            en.append(float(q[1]))
            i += 1
        es.append(en)
        k += 1
    return ne, nk, nb, no, np.array(ks), np.array(es)


def band_edges(path):
    try:
        r = eig_full(path)
    except Exception:
        return None
    if r is None:
        return None
    ne, nk, nb, no, ks, es = r
    if es.ndim != 2 or es.shape[0] == 0 or es.shape[1] < no + 1:
        return None
    v = es[:, :no]; c = es[:, no:]
    vi = np.unravel_index(v.argmax(), v.shape); ci = np.unravel_index(c.argmin(), c.shape)
    return dict(ne=ne, nk=nk, nb=nb, no=no,
                vbm=float(v[vi]), cbm=float(c[ci]), gap=float(c.min() - v.max()),
                direct=float((c.min(axis=1) - v.max(axis=1)).min()),
                vbm_k=[round(x, 4) for x in ks[vi[0]].tolist()],
                cbm_k=[round(x, 4) for x in ks[ci[0]].tolist()])


def outcar(txt):
    m = re.search(r'E-fermi\s*:\s*(-?[0-9.]+)', txt or '')
    ms = re.findall(r'energy\(sigma->0\)\s*=\s*(-?[0-9.]+)', txt or '')
    return dict(ef=float(m.group(1)) if m else None,
                e0=float(ms[-1]) if ms else None,
                normal='General timing' in (txt or ''),
                scf='aborting loop because EDIFF is reached' in (txt or ''),
                ionic='reached required accuracy' in (txt or ''),
                warnings=(txt or '').count('electronic self-consistency was not achieved'))


def f(v, p=4, d='n/a'):
    if v in (None, ''):
        return d
    try:
        return ('%.' + str(p) + 'f') % float(v)
    except Exception:
        return str(v)


def main():
    # ---------------- verification of 01_summary.csv ----------------
    summ = list(csv.DictReader(open(A / '01_summary.csv', encoding='utf-8-sig')))
    ver = []
    for r in summ:
        path = C / ('stage4' if r['目录'].startswith('transport_stage4') else 'electronic') / Path(r['目录']).name
        # map the delivered directory name to the curated path
        rel = r['目录']
        if rel.startswith('transport_stage4'):
            if '1_Ca_qHP' in rel:
                path = C / 'stage4' / 'Ca_qHP_adp_strain_y_p1.0pct_static'
            elif '2_bands_Ca' in rel:
                path = C / 'stage4' / 'Ca_qHP_50pct_bands' / ('scf' if rel.endswith('/scf') else '')
            else:
                name = rel.split('/')[-1]
                path = C / 'stage4' / 'Ba_qHP_75pct_scf_tests' / name
        elif rel.startswith('electronic'):
            parts = rel.split('/')
            path = C / 'electronic' / parts[2] / parts[3]
        txt = read_maybe_gz(path / 'OUTCAR')
        o = outcar(txt) if txt else {}
        be = band_edges(path / 'EIGENVAL') if (path / 'EIGENVAL.gz').exists() or (path / 'EIGENVAL').exists() else None
        rec = dict(delivered=rel, curated=str(path.relative_to(C)),
                   summary_status=r['状态'], summary_note=r['备注'],
                   summary_gap=r.get('采样带边差_eV'), summary_E0=r.get('E0_eV'),
                   nk=be['nk'] if be else None, gap=f(be['gap'], 6) if be else None,
                   direct=f(be['direct'], 6) if be else None,
                   ef=f(o.get('ef'), 4) if o else None, E0=f(o.get('e0'), 5) if o else None,
                   normal=o.get('normal'), scf=o.get('scf'), ionic=o.get('ionic'),
                   warnings=o.get('warnings'))
        if be and r.get('采样带边差_eV'):
            rec['gap_match'] = abs(be['gap'] - float(r['采样带边差_eV'])) < 2e-5
        else:
            rec['gap_match'] = ''
        ver.append(rec)
    vfields = list(ver[0].keys())
    with open(D / 'verification.csv', 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=vfields); w.writeheader(); w.writerows(ver)

    # ---------------- A group qTP2 ----------------
    qtp = []
    for m in ['Ca', 'Sr', 'Ba']:
        base = C / 'electronic' / ('A_qTP2_%s_full_filling' % m)
        g1 = band_edges(base / '1_scf' / 'EIGENVAL')
        g2 = band_edges(base / '2_bands' / 'EIGENVAL')
        g3 = band_edges(base / '3_dense_dos_boltztrap' / 'EIGENVAL')
        g4 = band_edges(base / '4_hse_gap' / 'EIGENVAL')
        o4 = outcar(read_maybe_gz(base / '4_hse_gap' / 'OUTCAR'))
        osz = read_maybe_gz(base / '4_hse_gap' / 'OSZICAR') or ''
        cga = len(re.findall(r'^CGA:', osz, re.M))
        scissor = g4['gap'] - g3['gap']
        qtp.append(dict(system=m + '@qTP2', pbe_scf_gap=g1['gap'], pbe_bands_gap=g2['gap'],
                        pbe_dense_gap=g3['gap'], pbe_direct=g3['direct'],
                        hse_gap=g4['gap'], hse_direct=g4['direct'],
                        vbm=g4['vbm'], cbm=g4['cbm'], vbm_k=str(g4['vbm_k']), cbm_k=str(g4['cbm_k']),
                        hse_ef=o4['ef'], hse_e0=o4['e0'], hse_nk=g4['nk'], cga=cga,
                        scissor=scissor, gap_ge_0p2=bool(g4['gap'] >= 0.2),
                        normal=o4['normal'], scf=o4['scf'], warnings=o4['warnings']))
    with open(D / 'qTP2_full_filling.csv', 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=list(qtp[0].keys())); w.writeheader(); w.writerows(qtp)

    # ---------------- path gaps ----------------
    paths = []
    # Ca50 stage4 path
    g = band_edges(C / 'stage4' / 'Ca_qHP_50pct_bands' / 'EIGENVAL')
    paths.append(dict(system='Ca@qHP 50%', path='Gamma-X-U-Y-Gamma', nk=g['nk'], pbe_gap=g['gap'],
                      direct=g['direct'], vbm_k=str(g['vbm_k']), cbm_k=str(g['cbm_k']),
                      compare='dense 0.195170, 2_scf 0.195524', status='valid'))
    # Ba50 path from round6
    g = band_edges(REPO / 'round6_2026-12-21' / 'calculations' / 'bands' / 'Ba_qHP_50pct' / 'EIGENVAL')
    paths.append(dict(system='Ba@qHP 50%', path='Gamma-X-U-Y-Gamma', nk=g['nk'], pbe_gap=g['gap'],
                      direct=g['direct'], vbm_k=str(g['vbm_k']), cbm_k=str(g['cbm_k']),
                      compare='dense 0.095601', status='valid'))
    # qTP2 full-filling PBE paths
    for m in ['Ca', 'Sr', 'Ba']:
        g = band_edges(C / 'electronic' / ('A_qTP2_%s_full_filling' % m) / '2_bands' / 'EIGENVAL')
        paths.append(dict(system='%s@qTP2' % m, path='Gamma-X-U-Y-Gamma', nk=g['nk'], pbe_gap=g['gap'],
                          direct=g['direct'], vbm_k=str(g['vbm_k']), cbm_k=str(g['cbm_k']),
                          compare='dense in qTP2_full_filling.csv', status='valid'))
    with open(D / 'path_gaps.csv', 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=list(paths[0].keys())); w.writeheader(); w.writerows(paths)

    # ---------------- Ca y+1% static verification ----------------
    ps = C / 'stage4' / 'Ca_qHP_adp_strain_y_p1.0pct_static'
    o = outcar(read_maybe_gz(ps / 'OUTCAR'))
    be = band_edges(ps / 'EIGENVAL')
    ca_y = dict(E0=o['e0'], ef=o['ef'], gap=be['gap'], direct=be['direct'], nk=be['nk'],
                normal=o['normal'], scf=o['scf'], warnings=o['warnings'])
    (D / 'ca_y_p1_static.json').write_text(json.dumps(ca_y, indent=2))

    # ---------------- ADP ----------------
    adp = []
    for sysname in ['Ca_qHP', 'Ba_qHP']:
        J = json.loads((D / ('adp_%s.json' % sysname)).read_text())
        for d in ['x', 'y']:
            rd = J['directions'][d]
            adp.append(dict(system=sysname, axis=d, npts=len(rd['strains']),
                            C2D_N_per_m=rd['C2D_N_per_m'], C2D_R2=rd['C2D_R2'],
                            E1_e=rd['E1_eV']['electron'], E1_e_R2=rd['E1_R2']['electron'],
                            E1_h=rd['E1_eV']['hole'], E1_h_R2=rd['E1_R2']['hole'],
                            m_e_x=J['masses']['electron']['x'], m_e_y=J['masses']['electron']['y'],
                            m_h_x=J['masses']['hole']['x'], m_h_y=J['masses']['hole']['y'],
                            mu_e_300=rd['mobility_cm2_Vs']['electron'].get('300'),
                            mu_h_300=rd['mobility_cm2_Vs']['hole'].get('300'),
                            tau_e_300=rd['tau_s']['electron'].get('300'),
                            tau_h_300=rd['tau_s']['hole'].get('300'),
                            warnings='; '.join(J.get('warnings', []))))
    with open(D / 'adp_stage4_core.csv', 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=list(adp[0].keys())); w.writeheader(); w.writerows(adp)

    # historical 4-point vs new 5-point Ca y
    hist = json.loads((C / 'stage4' / 'adp_results_history' / 'adp_Ca_qHP.json').read_text())
    newc = json.loads((D / 'adp_Ca_qHP.json').read_text())
    upd = []
    for label, J, n in [('historical (4-pt)', hist, 4), ('updated (5-pt)', newc, 5)]:
        rd = J['directions']['y']
        upd.append(dict(version=label, npts=n, C2D=rd['C2D_N_per_m'], C2D_R2=rd['C2D_R2'],
                        E1_e=rd['E1_eV']['electron'], E1_e_R2=rd['E1_R2']['electron'],
                        E1_h=rd['E1_eV']['hole'], E1_h_R2=rd['E1_R2']['hole']))
    with open(D / 'adp_ca_y_update.csv', 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=list(upd[0].keys())); w.writeheader(); w.writerows(upd)

    # core vs vacmax (historical 4-point files)
    cv = []
    for sysname in ['Ca_qHP', 'Ba_qHP']:
        for ref in ['core', 'vacmax']:
            J = json.loads((C / 'stage4' / 'adp_results_history' / ('adp_%s.json' % sysname if ref == 'core' else 'adp_%s_vacmax.json' % sysname)).read_text())
            for d in ['x', 'y']:
                rd = J['directions'][d]
                cv.append(dict(system=sysname, reference=ref, axis=d, npts=len(rd['strains']),
                               C2D=rd['C2D_N_per_m'], E1_e=rd['E1_eV']['electron'], E1_e_R2=rd['E1_R2']['electron'],
                               E1_h=rd['E1_eV']['hole'], E1_h_R2=rd['E1_R2']['hole']))
    with open(D / 'adp_core_vs_vacmax.csv', 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=list(cv[0].keys())); w.writeheader(); w.writerows(cv)

    # ---------------- B group ----------------
    b_rows = []
    fmax_rows = []
    for name, folder, job in [('zigzag (2x1)', 'B_Ba_qHP_50pct_2x1_zigzag_chains', '30545604'),
                              ('double (1x2)', 'B_Ba_qHP_50pct_1x2_double_rows', '30545603')]:
        d = C / 'electronic' / folder / '1_relax'
        t = read_maybe_gz(d / 'OUTCAR')
        o = outcar(t)
        inc = ap.parse_incar(d / 'INCAR')
        steps, nlim = ap.parse_oszicar(read_maybe_gz(d / 'OSZICAR'), int(float(inc.get('NELM', 300))))
        # Fmax from TOTAL-FORCE blocks
        lines = t.splitlines()
        fmaxs = []
        i = 0
        while i < len(lines):
            if 'TOTAL-FORCE' in lines[i]:
                i += 2
                fx = []
                while i < len(lines) and not lines[i].strip().startswith('---'):
                    p = lines[i].split()
                    if len(p) >= 6:
                        fx.append(np.linalg.norm([float(p[3]), float(p[4]), float(p[5])]))
                    i += 1
                if fx:
                    fmaxs.append(float(max(fx)))
            i += 1
        for k, fv in enumerate(fmaxs):
            fmax_rows.append(dict(system=name, ionic_step=k + 1, fmax_eV_A=fv))
        lat, sp, cnt, cart, blocks = ap.read_structure(d / 'CONTCAR')
        Cc = blocks.get('C'); nb, coord, lens = ap.carbon_network(Cc, lat)
        Ba = blocks.get('Ba')
        dv = Ba[1] - Ba[0]; dv -= np.round(np.linalg.solve(lat.T, dv)) @ lat
        edwav = 'EDWAV' in (read_maybe_gz(d / 'vasp.log') or '')
        b_rows.append(dict(system=name, job=job, n_ionic=len(steps), fmax_eV_A=o and fmaxs[-1] if fmaxs else None,
                           E0=o['e0'], normal=o['normal'], scf=o['scf'], ionic=o['ionic'],
                           EDWAV=edwav, natoms=len(cart), n_CC=nb, bond_max=float(lens.max()),
                           cell_a=float(np.linalg.norm(lat[0])), cell_b=float(np.linalg.norm(lat[1])),
                           Ba_Ba_dist=float(np.linalg.norm(dv)),
                           scf_2_scf_ok=(C / 'electronic' / folder / '2_scf' / 'OUTCAR').exists() or (C / 'electronic' / folder / '2_scf' / 'OUTCAR.gz').exists(),
                           dos_ok=(C / 'electronic' / folder / '3_dense_dos' / 'OUTCAR').exists() or (C / 'electronic' / folder / '3_dense_dos' / 'OUTCAR.gz').exists()))
    with open(D / 'b_group.csv', 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=list(b_rows[0].keys())); w.writeheader(); w.writerows(b_rows)
    if fmax_rows:
        with open(D / 'b_group_fmax.csv', 'w', newline='') as fh:
            w = csv.DictWriter(fh, fieldnames=list(fmax_rows[0].keys())); w.writeheader(); w.writerows(fmax_rows)

    # ---------------- jobs ----------------
    jobs = []
    sub = json.load(open(A / 'submitted.json'))
    for k, v in sub.items():
        jobs.append(dict(batch='stage4', name=k, jobid=v))
    for fn, batch in [('submitted_a.json', 'electronic_A'), ('submitted_b.json', 'electronic_B')]:
        for k, v in json.load(open(A / fn)).items():
            jobs.append(dict(batch=batch, name=k, jobid=v))
    with open(D / 'stage4_jobs.csv', 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=['batch', 'name', 'jobid']); w.writeheader(); w.writerows(jobs)

    # ---------------- failure records ----------------
    failures = [
        dict(system='T1_algo_all (Ba 75% SCF test)', job='30526398', status='FAILED before SCF (no OUTCAR)',
             evidence='run_checked.slurm reports mpirun exit=255; MPI ranks killed by SIGKILL on node909; no OUTCAR; retry results not in the package'),
        dict(system='T2_no_dipole (Ba 75% SCF test)', job='30526399', status='FAILED before SCF (no OUTCAR)',
             evidence='same launcher failure; no OUTCAR; retry results not in the package'),
        dict(system='T3_sigma_0.10 (Ba 75% SCF test)', job='30526400', status='FAILED before SCF (no OUTCAR)',
             evidence='same launcher failure; no OUTCAR; retry results not in the package'),
        dict(system='Ba 50% zigzag (2x1)', job='30545604', status='EDWAV error at ionic step 25 (last completed 24)',
             evidence='EDWAV internal error: the gradient is not orthogonal (rot.F:805) in vasp.log; Fmax 0.025249 eV/A; E0 -2152.29936786 eV; 2_scf/3_dense_dos not run'),
        dict(system='Ba 50% double rows (1x2)', job='30545603', status='EDWAV error at ionic step 33 (last completed 32)',
             evidence='EDWAV internal error: the gradient is not orthogonal; Fmax 0.031028 eV/A; E0 -2152.28617981 eV; 2_scf/3_dense_dos not run'),
    ]
    (D / 'failure_records_stage4.json').write_text(json.dumps(failures, indent=2))
    with open(D / 'failure_records_stage4.md', 'w') as fh:
        fh.write('| System | job | status | evidence |\n|---|---|---|---|\n')
        for r in failures:
            fh.write('| %s | %s | %s | %s |\n' % (r['system'], r['job'], r['status'], r['evidence']))

    # ---------------- Ca50 band path ----------------
    ne, nk, nb, no, ks, es = eig_full(C / 'stage4' / 'Ca_qHP_50pct_bands' / 'EIGENVAL')
    ef = outcar(read_maybe_gz(C / 'stage4' / 'Ca_qHP_50pct_bands' / 'OUTCAR'))['ef']
    rows = []
    lo = max(0, no - 6); hi = min(nb, no + 8)
    for k in range(nk):
        for b in range(lo, hi):
            rows.append(dict(k_index=k, kx=round(float(ks[k, 0]), 5), ky=round(float(ks[k, 1]), 5),
                             band=b + 1, energy_rel_ef=float(es[k, b] - ef)))
    with open(D / 'band_path_Ca50.csv', 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=['k_index', 'kx', 'ky', 'band', 'energy_rel_ef']); w.writeheader(); w.writerows(rows)

    # ---------------- print ----------------
    print('=== verification: gap matches ===')
    print('rows', len(ver), 'matched', sum(1 for r in ver if r['gap_match'] is True),
          'checked', sum(1 for r in ver if r['gap_match'] is not False and r['gap_match'] != ''))
    for r in ver:
        if r['gap_match'] is False:
            print('MISMATCH', r['delivered'], r['summary_gap'], r['gap'])
    print('=== qTP2 ===')
    for r in qtp:
        print('%-10s PBE dense %+.4f  HSE %.4f (direct %.4f)  scissors %.3f  pass>=0.2: %s  CGA %d  normal %s scf %s warn %s' % (
            r['system'], r['pbe_dense_gap'], r['hse_gap'], r['hse_direct'], r['scissor'], r['gap_ge_0p2'], r['cga'],
            r['normal'], r['scf'], r['warnings']))
    print('=== paths ===')
    for r in paths:
        print(r['system'], 'nk', r['nk'], 'gap', f(r['pbe_gap'], 6), 'direct', f(r['direct'], 6), r['vbm_k'], '->', r['cbm_k'])
    print('=== ADP ===')
    for r in adp:
        print('%s %s npts %d C2D %.1f R2 %.3f  E1e %+.3f (R2 %.3f)  E1h %+.3f (R2 %.3f)' % (
            r['system'], r['axis'], r['npts'], r['C2D_N_per_m'], r['C2D_R2'], r['E1_e'], r['E1_e_R2'], r['E1_h'], r['E1_h_R2']))
    print('=== B group ===')
    for r in b_rows:
        print(r['system'], 'steps', r['n_ionic'], 'Fmax', r['fmax_eV_A'], 'E0', r['E0'], 'normal', r['normal'], 'EDWAV', r['EDWAV'], 'nCC', r['n_CC'], 'BaBa', round(r['Ba_Ba_dist'], 3))


if __name__ == '__main__':
    main()
