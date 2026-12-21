#!/usr/bin/env python3
"""
analyze_round5.py - round 5 (delivery 2026-12-18):
  A. filling series (Ca/Ba 25/50/75% in qHP; 50% valid, 25%/75% failed)
  B. transport stage 2 archive (HSE gaps for Ba/Ca/Sr qHP, qHP-pristine HSE failure,
     ADP strain, Boltztrap test, old 25% filling failure)

Reads the curated calculations in this folder. The large DOSCAR / LOCPOT files are not
mirrored; if the extracted delivery is available (RAW_F / RAW_T paths, override with
--raw-f and --raw-t), the DOS curves are recomputed from DOSCAR; otherwise the saved
data/filling_dos_near_ef.csv is kept.

Writes:
  data/filling_series.csv, data/filling_series.json
  data/filling_dos_near_ef.csv
  data/hse_gaps.csv
  data/adp_summary.csv
  data/transport_stage2_jobs.csv, data/filling_jobs.csv
  data/failure_records.json
"""
import argparse, csv, gzip, json, re, sys
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve()
ROUND = HERE.parent.parent
REPO = ROUND.parent
sys.path.insert(0, str(REPO / 'pilot_2026-11-18' / 'scripts'))
import analyze_pilot as ap

RAW_F = Path('/mnt/e/backup/joint_research_project/zxy/filling_series_20261218/filling_review/transport_stage2')
RAW_T = Path('/mnt/e/backup/joint_research_project/zxy/transport_stage2_20261218/C60_archives/transport_stage2')


def read_maybe_gz(path):
    p = Path(path)
    if p.exists():
        return p.read_text(errors='ignore')
    g = p.with_name(p.name + '.gz')
    if g.exists():
        with gzip.open(g, 'rt', errors='ignore') as fh:
            return fh.read()
    return None


def parse_outcar_text(txt):
    out = {}
    m = re.search(r'E-fermi\s*:\s*(-?[0-9.]+)', txt)
    out['ef'] = float(m.group(1)) if m else None
    try:
        out['e0'] = ap.parse_outcar(txt).get('energy_sigma0')
    except Exception:
        out['e0'] = None
    out['normal'] = 'General timing and accounting' in txt
    out['reached'] = 'reached required accuracy' in txt
    m = re.search(r'Total CPU time used \(sec\):\s*([0-9.]+)', txt)
    out['cpu_s'] = float(m.group(1)) if m else None
    return out


def eig(path):
    txt = read_maybe_gz(path)
    if txt is None:
        return None
    lines = txt.splitlines()
    idx = 0
    for i, l in enumerate(lines[:12]):
        p = l.split()
        if len(p) == 3 and all(x.isdigit() for x in p):
            idx = i
            break
    nelect, nkpts, nbands = [int(x) for x in lines[idx].split()]
    nocc = nelect // 2
    vbm, cbm, direct = -1e9, 1e9, 1e9
    vk = ck = None
    i = idx + 1
    k = 0
    while i < len(lines) and k < nkpts:
        if not lines[i].strip():
            i += 1
            continue
        p = lines[i].split()
        kp = [float(x) for x in p[:3]]
        i += 1
        en = []
        for b in range(nbands):
            q = lines[i].split()
            en.append(float(q[1]))
            i += 1
        eo, eu = en[:nocc], en[nocc:]
        if max(eo) > vbm:
            vbm = max(eo); vk = (k, kp)
        if min(eu) < cbm:
            cbm = min(eu); ck = (k, kp)
        direct = min(direct, min(eu) - max(eo))
        k += 1
    return dict(nelect=nelect, nkpts=nkpts, nbands=nbands, nocc=nocc, vbm=vbm, cbm=cbm,
                gap=cbm - vbm, direct=direct, vk=vk, ck=ck, parsed_k=k)


def dos_total(path, ef, window=1.5):
    lines = Path(path).read_text(errors='ignore').splitlines()
    hdr = lines[5].split()
    nedos = int(float(hdr[2]))
    rows = []
    for l in lines[6:6 + nedos]:
        p = l.split()
        if len(p) >= 3:
            rows.append((float(p[0]), float(p[1]), float(p[2])))
    e = np.array([r[0] for r in rows]); d = np.array([r[1] for r in rows]); integ = np.array([r[2] for r in rows])
    n_ef = float(np.interp(ef, e, d)) if e.min() <= ef <= e.max() else None
    m = (e >= ef - window) & (e <= ef + window)
    return n_ef, list(zip(e[m].tolist(), d[m].tolist())), float(integ.min()), float(integ.max())


def parse_jobs(path):
    rows = []
    for line in Path(path).read_text(errors='ignore').splitlines():
        p = line.strip().split('|')
        if len(p) >= 5 and p[0] != 'JobID':
            rows.append(dict(jobid=p[0], jobname=p[1], state=p[2], exitcode=p[3], elapsed=p[4]))
    return rows


def main():
    ap_ = argparse.ArgumentParser()
    ap_.add_argument('--raw-f', default=str(RAW_F))
    ap_.add_argument('--raw-t', default=str(RAW_T))
    args = ap_.parse_args()
    raw_f = Path(args.raw_f); raw_t = Path(args.raw_t)
    outdir = ROUND / 'data'
    outdir.mkdir(exist_ok=True)
    C = ROUND / 'calculations'

    # round-4 PBE gaps for the 0% and 100% points
    r4 = {}
    r4csv = REPO / 'round4_2026-12-14' / 'data' / 'transport_stage1.csv'
    if r4csv.exists():
        for r in csv.DictReader(open(r4csv)):
            r4[r['system']] = r

    filling = []
    dos_rows = []
    for metal in ['Ca', 'Ba']:
        tag = metal + '_qHP_50pct'
        base = C / 'filling_50pct' / tag
        rec = dict(system=tag, metal=metal, filling_pct=50, status='valid')
        # 1_relax
        d = base / '1_relax'
        inc = ap.parse_incar(d / 'INCAR')
        steps, nlim = ap.parse_oszicar(ap.read_text(d / 'OSZICAR'), int(float(inc.get('NELM', 300))))
        out = ap.parse_outcar(read_maybe_gz(d / 'OUTCAR'))
        lat, sp, cnt, cart, blocks = ap.read_structure(d / 'CONTCAR')
        Cc = blocks.get('C'); mname = [k for k in blocks if k != 'C'][0]; Mpos = blocks[mname][0]
        nb, coord, lens = ap.carbon_network(Cc, lat)
        env = ap.metal_environment(Cc, lat, Mpos, 60)
        rec.update(relax_n_ionic=len(steps), relax_n_scf_nelm=nlim, relax_final_elec=steps[-1]['elec'],
                   relax_fmax=out['fmax'], relax_stress_xx=out['stress'][0], relax_stress_yy=out['stress'][1],
                   relax_stress_zz=out['stress'][2],
                   cell_a=float(np.linalg.norm(lat[0])), cell_b=float(np.linalg.norm(lat[1])),
                   cell_c=float(np.linalg.norm(lat[2])), natoms=len(cart),
                   n_CC=nb, n_coord4=int((coord == 4).sum()), n_coord2=int((coord == 2).sum()),
                   bond_max=float(lens.max()), metal_disp=env['disp'], mc_min=env['mc_min'], metal_inside=env['inside'])
        rec['relax_normal'] = 'reached required accuracy' in read_maybe_gz(d / 'OUTCAR')
        # 2_scf
        d2 = base / '2_scf'
        t2 = read_maybe_gz(d2 / 'OUTCAR')
        o2 = parse_outcar_text(t2)
        g2 = eig(d2 / 'EIGENVAL')
        inc2 = ap.parse_incar(d2 / 'INCAR')
        st2, nl2 = ap.parse_oszicar(read_maybe_gz(d2 / 'OSZICAR'), int(float(inc2.get('NELM', 300))))
        rec.update(scf_e0=o2['e0'], scf_ef=o2['ef'], scf_normal=o2['normal'], scf_ncf_nelm=nl2,
                   scf_final_elec=st2[-1]['elec'], scf_gap=g2['gap'], scf_direct=g2['direct'],
                   scf_vbm=g2['vbm'], scf_cbm=g2['cbm'], scf_nk=g2['nkpts'])
        # 3_dense
        d3 = base / '3_dense_dos_boltztrap'
        t3 = read_maybe_gz(d3 / 'OUTCAR')
        o3 = parse_outcar_text(t3)
        g3 = eig(d3 / 'EIGENVAL')
        inc3 = ap.parse_incar(d3 / 'INCAR')
        st3, nl3 = ap.parse_oszicar(read_maybe_gz(d3 / 'OSZICAR'), int(float(inc3.get('NELM', 300))))
        mid = 0.5 * (g3['vbm'] + g3['cbm'])
        rec.update(dense_e0=o3['e0'], dense_ef=o3['ef'], dense_normal=o3['normal'], dense_ncf_nelm=nl3,
                   dense_final_elec=st3[-1]['elec'], dense_nk=g3['nkpts'],
                   dense_vbm=g3['vbm'], dense_cbm=g3['cbm'], dense_gap=g3['gap'],
                   dense_direct=g3['direct'], midgap=mid,
                   vbm_k=str(g3['vk'][1]), cbm_k=str(g3['ck'][1]))
        if rec['relax_normal'] and not rec['relax_n_scf_nelm'] and not rec['relax_fmax'] > 0.02:
            rec['relax_converged'] = True
        else:
            rec['relax_converged'] = False
        rec['scf_converged'] = bool(rec['scf_normal'] and rec['scf_ncf_nelm'] == 0 and rec['scf_final_elec'] < 300)
        rec['dense_converged'] = bool(rec['dense_normal'] and rec['dense_ncf_nelm'] == 0 and rec['dense_final_elec'] < 300)
        # DOS (optional)
        raw_doscar = raw_f / 'partial_filling_50pct' / tag / '3_dense_dos_boltztrap' / 'DOSCAR'
        if raw_doscar.exists():
            n_mid, curve, imin, imax = dos_total(raw_doscar, mid, window=1.5)
            rec['dos_at_midgap'] = n_mid
            # zero-DOS window in the gap
            es = np.array([x[0] for x in curve]); ds = np.array([x[1] for x in curve])
            m = (es > g3['vbm'] + 0.01) & (es < g3['cbm'] - 0.01)
            rec['dos_in_gap_max'] = float(ds[m].max()) if m.any() else None
            for e, dd in curve:
                dos_rows.append(dict(system=tag, energy=e, energy_rel_midgap=e - mid, dos=dd))
        filling.append(rec)

    # full 100% and 0% comparison
    def r4row(r, name, metal, pct):
        out = dict(system=name, metal=metal, filling_pct=pct, status='valid (round 4)')
        if r.get('pbe_gap'):
            vbm = float(r['pbe_vbm']); cbm = float(r['pbe_cbm'])
            ef = vbm - float(r['pbe_vbm_rel_ef'])
            out.update(dense_gap=float(r['pbe_gap']), dense_direct=float(r['pbe_direct_gap']),
                       dense_nk=int(float(r['pbe_nkpts'])), dense_vbm=vbm, dense_cbm=cbm,
                       midgap=0.5 * (vbm + cbm), scf_ef=ef)
        return out
    for metal in ['Ca', 'Ba']:
        filling.append(r4row(r4.get(metal + '_qHP', {}), metal + '_qHP_100pct', metal, 100))
    filling.append(r4row(r4.get('qHP_pristine', {}), 'qHP_pristine_0pct', '-', 0))

    # HSE
    hse = []
    pbe_map = {('Ba_qHP'): r4.get('Ba_qHP', {}), ('Ca_qHP'): r4.get('Ca_qHP', {}),
               ('Sr_qHP'): r4.get('Sr_qHP', {}), ('qHP_pristine'): r4.get('qHP_pristine', {})}
    for s in ['Ba_qHP', 'Ca_qHP', 'Sr_qHP', 'qHP_pristine']:
        d = C / 'transport_stage2' / 'hse_gap' / s
        t = read_maybe_gz(d / 'OUTCAR')
        o = parse_outcar_text(t) if t else {}
        g = eig(d / 'EIGENVAL')
        rec = dict(system=s, pbe_gap=float(pbe_map[s]['pbe_gap']) if pbe_map[s].get('pbe_gap') else None,
                   hse_ef=o.get('ef'), hse_e0=o.get('e0'), hse_normal=o.get('normal'))
        if g and g.get('parsed_k', 0) > 0:
            rec.update(hse_vbm=g['vbm'], hse_cbm=g['cbm'], hse_gap=g['gap'], hse_direct=g['direct'],
                       hse_nk=g['nkpts'], hse_nbands=g['nbands'], status='valid')
        else:
            rec.update(status='failed')
        hse.append(rec)
    # failure details
    failures = []
    # qHP pristine HSE
    qhp = read_maybe_gz(C / 'transport_stage2' / 'hse_gap' / 'qHP_pristine' / 'vasp.log') or ''
    failures.append(dict(system='qHP_pristine_HSE', stage='hse_gap', status='FAILED (exit 7)',
                         evidence='mpirun bus error after DAV step 4; OUTCAR truncated at 57 KB; module rocm/3.3 warning in err',
                         log_tail=' '.join(qhp.strip().splitlines()[-2:])[:400]))
    for m in ['Ca', 'Ba']:
        d = C / 'filling_failures' / '25pct_new' / (m + '_qHP_25pct') / '1_relax'
        v = read_maybe_gz(d / 'vasp.log') or ''
        failures.append(dict(system=m + '_qHP_25pct', stage='1_relax', status='FAILED at start (exit 127, 3-4 s)',
                             evidence='no OUTCAR/CONTCAR; MPI ranks killed (SIGTERM/SIGKILL), rc 139; Ca err: rocm/3.3 module missing',
                             log_tail=' '.join(v.strip().splitlines()[-2:])[:400]))
    for m in ['Ca', 'Ba']:
        d = C / 'filling_failures' / '75pct' / (m + '_qHP_75pct') / '1_relax'
        v = read_maybe_gz(d / 'vasp.log') or ''
        ev = 'electronic divergence (BRMIX very serious problems, energies ~1e9 eV); manually cancelled after 8:54'
        st = 'CANCELLED by user after divergence'
        if 'EDDDAV' in v or 'ZHEGV' in v:
            ev = 'electronic divergence then EDDDAV/ZHEGV returncode 16 2 16; VASP refused to continue'
            st = 'FAILED (exit 1) after divergence'
        failures.append(dict(system=m + '_qHP_75pct', stage='1_relax', status=st, evidence=ev,
                             log_tail=' '.join(v.strip().splitlines()[-2:])[:400]))
    for m in ['Ba', 'Ca']:
        d = C / 'transport_stage2' / 'old_25pct' / (m + '_qHP_25pct') / '1_relax'
        v = read_maybe_gz(d / 'vasp.log') or ''
        failures.append(dict(system=m + '_qHP_25pct_old', stage='1_relax', status='CANCELLED by user after divergence (11.5 h)',
                             evidence='BRMIX very serious problems, energies ~1e9 eV, charge density oscillating 615-685',
                             log_tail=' '.join(v.strip().splitlines()[-2:])[:400]))

    # ADP summary from the JSON files
    adp = []
    for sysname in ['qHP_pristine', 'qTP2_pristine']:
        p = ROUND / 'data' / ('adp_' + sysname + '.json')
        if not p.exists():
            continue
        D = json.loads(p.read_text())
        row = dict(system=sysname, S0_A2=D['S0_A2'])
        for c in ['electron', 'hole']:
            row[c + '_m_x'] = D['masses'][c]['x']; row[c + '_m_y'] = D['masses'][c]['y']
        for d in ['x', 'y']:
            if d not in D['directions']:
                continue
            r = D['directions'][d]
            row[d + '_C2D_N_per_m'] = r['C2D_N_per_m']
            row[d + '_E1_e'] = r['E1_eV']['electron']; row[d + '_E1_h'] = r['E1_eV']['hole']
            row[d + '_mu_e_300'] = r['mobility_cm2_Vs']['electron'].get('300')
            row[d + '_mu_h_300'] = r['mobility_cm2_Vs']['hole'].get('300')
            row[d + '_tau_e_300'] = r['tau_s']['electron'].get('300')
            row[d + '_tau_h_300'] = r['tau_s']['hole'].get('300')
        adp.append(row)

    # jobs
    tjobs = parse_jobs(ROUND / 'audit' / 'transport_stage2_jobs.txt')
    fjobs = parse_jobs(ROUND / 'audit' / 'filling_filling_series_results_20261218_171624.jobs.txt')
    for r in tjobs:
        r['archive'] = 'transport_stage2'
    for r in fjobs:
        r['archive'] = 'filling_series'

    # write
    def clean(v):
        if isinstance(v, (list, tuple)):
            return '; '.join(str(x) for x in v)
        if isinstance(v, (np.floating, np.integer)):
            return v.item()
        return v

    def write_csv(path, rows, fields):
        with open(path, 'w', newline='') as fh:
            w = csv.DictWriter(fh, fieldnames=fields)
            w.writeheader()
            for r in rows:
                w.writerow({k: clean(r.get(k)) for k in fields})

    ffields = []
    for r in filling:
        for k in r:
            if k not in ffields:
                ffields.append(k)
    write_csv(outdir / 'filling_series.csv', filling, ffields)
    with open(outdir / 'filling_series.json', 'w') as fh:
        json.dump(filling, fh, indent=2)
    if dos_rows:
        with open(outdir / 'filling_dos_near_ef.csv', 'w', newline='') as fh:
            w = csv.DictWriter(fh, fieldnames=['system', 'energy', 'energy_rel_midgap', 'dos'])
            w.writeheader(); w.writerows(dos_rows)
    hfields = ['system', 'status', 'pbe_gap', 'hse_gap', 'hse_direct', 'hse_vbm', 'hse_cbm', 'hse_ef', 'hse_e0', 'hse_nk', 'hse_nbands', 'hse_normal']
    write_csv(outdir / 'hse_gaps.csv', hse, hfields)
    if adp:
        afields = []
        for r in adp:
            for k in r:
                if k not in afields:
                    afields.append(k)
        write_csv(outdir / 'adp_summary.csv', adp, afields)
    write_csv(outdir / 'transport_stage2_jobs.csv', tjobs, ['archive', 'jobid', 'jobname', 'state', 'exitcode', 'elapsed'])
    write_csv(outdir / 'filling_jobs.csv', fjobs, ['archive', 'jobid', 'jobname', 'state', 'exitcode', 'elapsed'])
    with open(outdir / 'failure_records.json', 'w') as fh:
        json.dump(failures, fh, indent=2)

    print('filling:')
    for r in filling:
        print(' %-22s %-16s gap=%s direct=%s nk=%s disp=%s' % (r['system'], r['status'],
              ('%.5f' % r['dense_gap']) if r.get('dense_gap') is not None else 'n/a',
              ('%.5f' % r['dense_direct']) if r.get('dense_direct') is not None else 'n/a',
              r.get('dense_nk'), ('%.3f' % r['metal_disp']) if r.get('metal_disp') is not None else '-'))
    print('HSE:')
    for r in hse:
        print(' %-13s %-7s PBE=%s HSE=%s' % (r['system'], r['status'],
              ('%.4f' % r['pbe_gap']) if r.get('pbe_gap') is not None else 'n/a',
              ('%.4f' % r['hse_gap']) if r.get('hse_gap') is not None else 'n/a'))
    print('ADP:')
    for r in adp:
        print(' ', r['system'], 'C2D x/y = %.1f / %.1f N/m' % (r['x_C2D_N_per_m'], r['y_C2D_N_per_m']),
              'mu_e(300) x/y = %.2e / %.2e' % (r['x_mu_e_300'], r['y_mu_e_300']),
              'mu_h(300) x/y = %.2e / %.2e' % (r['x_mu_h_300'], r['y_mu_h_300']))
    print('jobs: stage2 %d, filling %d' % (len(tjobs), len(fjobs)))


if __name__ == '__main__':
    main()
