#!/usr/bin/env python3
"""
analyze_round8.py - round 8 (delivery 2026-12-26): stage-5 DPT strains of Sr@qTP2 / Ca@qTP2
and the qTP2 metal Hessians, plus the pending Ba 50% SCF/DOS jobs.

Reads the curated raw runs (calculations/dpt/<M>_qTP2/<strain>/{1_relax,2_static},
calculations/hessian/<M>_qTP2/vasp), verifies the relaxation/static convergence and
recomputes the DPT fits (C2D, E1 vs four energy references, R2) independently from the
raw files.  Compares them with the integrated DPT data in
calculations/transport_dpt_2026-12-25/data and with the qHP Hessian (round 4).

Writes:
  data/dpt_strains.csv          per strain: relax/static markers, E0, E_F, band edges, vacuum, core
  data/dpt_stage5_fits.csv      DPT fits for Sr/Ca@qTP2 from transport_dpt (vacmean primary)
  data/dpt_stage5_independent.csv  independent C2D/E1/R2 recomputation and the match
  data/dpt_stage5_pf.csv        DPT transport summary (300/500/700 K, rigid/hsek)
  data/hessian_qTP2.csv         qTP2 metal modes with mode character
  data/hessian_comparison.csv   qHP (round 4) vs qTP2 (this round)
  data/verification.csv         convergence and verification counts
  data/failure_records_stage5.json/.md
"""
import csv, gzip, json, re, sys
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve()
ROUND = HERE.parent.parent
REPO = ROUND.parent                       # calculations/
CALC = ROUND / 'calculations'
D = ROUND / 'data'
D.mkdir(exist_ok=True)

E, HBAR, KB, ME = 1.602176634e-19, 1.054571817e-34, 1.380649e-23, 9.1093837015e-31
HB2_ME = 7.619964
STRAINS = ['eps_0', 'x_m1.0pct', 'x_m0.5pct', 'x_p0.5pct', 'x_p1.0pct',
           'y_m1.0pct', 'y_m0.5pct', 'y_p0.5pct', 'y_p1.0pct']


def read_maybe_gz(p):
    p = Path(p)
    if p.exists():
        return p.read_text(errors='ignore')
    g = p.with_name(p.name + '.gz')
    if g.exists():
        with gzip.open(g, 'rt', errors='ignore') as fh:
            return fh.read()
    return None


def eig_full(p):
    L = read_maybe_gz(p).splitlines()
    idx = 0
    for i, l in enumerate(L[:12]):
        q = l.split()
        if len(q) == 3 and all(x.isdigit() for x in q):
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
        q = L[i].split()
        ks.append([float(x) for x in q[:3]])
        i += 1
        en = []
        for b in range(nb):
            en.append(float(L[i].split()[1]))
            i += 1
        es.append(en)
        k += 1
    return ne, nk, nb, no, np.array(ks), np.array(es)


def outcar(t):
    m = re.search(r'E-fermi\s*:\s*(-?[0-9.]+)', t)
    ms = re.findall(r'energy\(sigma->0\)\s*=\s*(-?[0-9.]+)', t)
    blk = t[t.rfind('average (electrostatic) potential at core'):][:40000].split('\n \n')[0]
    core = [float(x) for _, x in re.findall(r'\s+(\d+)\s+(-?\d+\.\d+)', blk)]
    vac = re.findall(r'vacuum level on the upper side and lower side of the slab\s+(\S+)\s+(\S+)', t)
    return dict(ef=float(m.group(1)) if m else None, e0=float(ms[-1]) if ms else None,
                normal='General timing' in t, scf='aborting loop because EDIFF is reached' in t,
                ionic='reached required accuracy' in t, core=core,
                vac_up=float(vac[-1][0]) if vac else None, vac_lo=float(vac[-1][1]) if vac else None)


def fmax_from_outcar(t):
    lines = t.splitlines()
    i = 0
    blocks = []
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
                blocks.append(float(max(fx)))
        i += 1
    return blocks[-1] if blocks else None


def cell_of(poscar):
    L = read_maybe_gz(poscar).split('\n')
    lat = np.array([[float(x) for x in L[i].split()[:3]] for i in (2, 3, 4)]) * float(L[1])
    return lat


def strain_of(tag):
    if tag == 'eps_0':
        return 0.0, ''
    return (1 if tag[2] == 'p' else -1) * float(tag[3:].replace('pct', '')) / 100, tag[0]


def main():
    rows = []
    for M in ['Sr', 'Ca']:
        for tag in STRAINS:
            rl = CALC / 'dpt' / f'{M}_qTP2' / tag / '1_relax'
            st = CALC / 'dpt' / f'{M}_qTP2' / tag / '2_static'
            tr = read_maybe_gz(rl / 'OUTCAR')
            ts = read_maybe_gz(st / 'OUTCAR')
            orl = outcar(tr)
            ost = outcar(ts)
            steps, _ = None, None
            osz = read_maybe_gz(rl / 'OSZICAR') or ''
            steps = len(re.findall(r'^\s*\d+ F=.*$', osz, re.M))
            fmax = fmax_from_outcar(tr)
            ne, nk, nb, no, ks, es = eig_full(st / 'EIGENVAL')
            v = es[:, :no]; c = es[:, no:]
            vi = np.unravel_index(v.argmax(), v.shape)
            ci = np.unravel_index(c.argmin(), c.shape)
            lat = cell_of(st / 'POSCAR')
            S0 = float(np.linalg.norm(np.cross(lat[0], lat[1])))
            eps, axis = strain_of(tag)
            rows.append(dict(system=f'{M}_qTP2', metal=M, strain_tag=tag, axis=axis, strain=eps,
                             relax_normal=orl['normal'], relax_ionic=orl['ionic'], relax_steps=steps,
                             relax_fmax=fmax, relax_E0=orl['e0'],
                             static_normal=ost['normal'], static_scf=ost['scf'], static_E0=ost['e0'],
                             EF=ost['ef'], vbm=float(v[vi]), cbm=float(c[ci]), gap=float(c[ci] - v[vi]),
                             direct=float((c.min(axis=1) - v.max(axis=1)).min()),
                             vbm_k=str([round(float(x), 4) for x in ks[vi[0]]]),
                             cbm_k=str([round(float(x), 4) for x in ks[ci[0]]]),
                             nk=nk, nbands=nb, nelect=ne,
                             vac_up=ost['vac_up'], vac_lo=ost['vac_lo'],
                             vac_mean=0.5 * (ost['vac_up'] + ost['vac_lo']),
                             core=float(np.mean(ost['core'][:60])), area_A2=S0,
                             a_A=float(np.linalg.norm(lat[0])), b_A=float(np.linalg.norm(lat[1])),
                             E_rel_meV=0.0, dVB_meV=0.0, dCB_meV=0.0))
    # relative energies/edges to eps_0
    for M in ['Sr', 'Ca']:
        base = next(r for r in rows if r['system'] == f'{M}_qTP2' and r['strain_tag'] == 'eps_0')
        for r in rows:
            if r['system'] != f'{M}_qTP2':
                continue
            r['E_rel_meV'] = 1000 * (r['static_E0'] - base['static_E0'])
            r['dVB_meV'] = 1000 * ((r['vbm'] - r['vac_mean']) - (base['vbm'] - base['vac_mean']))
            r['dCB_meV'] = 1000 * ((r['cbm'] - r['vac_mean']) - (base['cbm'] - base['vac_mean']))
    fields = list(rows[0].keys())
    with open(D / 'dpt_strains.csv', 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=fields); w.writeheader(); w.writerows(rows)

    # ---------------- independent DPT fits ----------------
    DPT = ROUND.parent / 'transport_dpt_2026-12-25' / 'data'
    def rows_of(p):
        return list(csv.DictReader(open(p)))
    fits = [r for r in rows_of(DPT / 'deformation_potentials.csv') if r['system'] in ('Sr_qTP2', 'Ca_qTP2')]
    with open(D / 'dpt_stage5_fits.csv', 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=list(fits[0].keys())); w.writeheader(); w.writerows(fits)

    ind = []
    for M in ['Sr', 'Ca']:
        sub = {r['strain_tag']: r for r in rows if r['system'] == f'{M}_qTP2'}
        base = sub['eps_0']
        # eigenval at eps_0 and each strain
        ne, nk, nb, no, ks0, es0 = eig_full(CALC / 'dpt' / f'{M}_qTP2' / 'eps_0' / '2_static' / 'EIGENVAL')
        ik_p = int(es0[:, no - 1].argmax()); ik_n = int(es0[:, no].argmin())
        for direction in ['x', 'y']:
            tags = ['eps_0'] + [t for t in STRAINS if t.startswith(direction + '_')]
            tags.sort(key=lambda t: strain_of(t)[0])
            xs = np.array([strain_of(t)[0] for t in tags])
            Es = np.array([sub[t]['static_E0'] for t in tags])
            c2 = np.polyfit(xs, Es, 2); C2D = 2 * c2[0] / base['area_A2'] * 16.02176634
            r2E = 1 - ((Es - np.polyval(c2, xs)) ** 2).sum() / ((Es - Es.mean()) ** 2).sum()
            for carrier, ik, ib in [('n', ik_n, no), ('p', ik_p, no - 1)]:
                vals = {'vacmean': [], 'core': [], 'upper': [], 'lower': []}
                for t in tags:
                    _, _, _, _, _, es = eig_full(CALC / 'dpt' / f'{M}_qTP2' / t / '2_static' / 'EIGENVAL')
                    e = es[ik, ib]; r = sub[t]
                    refs = {'vacmean': r['vac_mean'], 'core': r['core'], 'upper': r['vac_up'], 'lower': r['vac_lo']}
                    for k, v in refs.items():
                        vals[k].append(e - v)
                rec = dict(system=f'{M}_qTP2', direction=direction, carrier=carrier, C2D_N_per_m=float(C2D),
                           C2D_R2=float(r2E))
                for k in ['vacmean', 'core', 'upper', 'lower']:
                    y = np.array(vals[k]); p1 = np.polyfit(xs, y, 1)
                    rr = 1 - ((y - np.polyval(p1, xs)) ** 2).sum() / ((y - y.mean()) ** 2).sum()
                    rec[f'E1_{k}_eV'] = float(p1[0]); rec[f'R2_{k}'] = float(rr)
                ind.append(rec)
    # compare with the integrated DPT table
    fmap = {(r['system'], r['direction'], r['carrier']): r for r in fits}
    for r in ind:
        f = fmap[(r['system'], r['direction'], r['carrier'])]
        r['match_C2D'] = abs(r['C2D_N_per_m'] - float(f['C2D_N_per_m'])) < 0.05
        r['match_E1_vacmean'] = abs(r['E1_vacmean_eV'] - float(f['E1_vacmean_eV'])) < 2e-3
        r['match_E1_core'] = abs(r['E1_core_eV'] - float(f['E1_core_eV'])) < 2e-3
    with open(D / 'dpt_stage5_independent.csv', 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=list(ind[0].keys())); w.writeheader(); w.writerows(ind)

    # ---------------- DPT transport summary ----------------
    sm = [r for r in rows_of(DPT / 'dpt_summary.csv') if r['system'] in ('Sr_qTP2', 'Ca_qTP2')]
    with open(D / 'dpt_stage5_pf.csv', 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=list(sm[0].keys())); w.writeheader(); w.writerows(sm)

    # ---------------- Hessians ----------------
    hrows = []
    for M in ['Ca', 'Sr', 'Ba']:
        t = read_maybe_gz(CALC / 'hessian' / f'{M}_qTP2' / 'vasp' / 'OUTCAR')
        o = outcar(t)
        blk = t[t.index('Eigenvectors and eigenvalues of the dynamical matrix'):]
        parts = re.split(r'^\s+(\d+) f\s*=\s*([0-9.]+) THz.*$', blk, flags=re.M)
        for k in range(1, len(parts), 3):
            mode = int(parts[k]); freq = float(parts[k + 1]); body = parts[k + 2]
            vecs = []
            for l in body.splitlines():
                p = l.split()
                if len(p) >= 6:
                    try:
                        vecs.append([float(x) for x in p[:6]])
                    except ValueError:
                        continue
                    if len(vecs) == 61:
                        break
            dx, dy, dz = vecs[-1][3:6]
            inpl = dx * dx + dy * dy; tot = inpl + dz * dz
            hrows.append(dict(system=f'{M}_qTP2', metal=M, mode=mode, freq_THz=freq,
                              character='out-of-plane' if dz * dz / tot > 0.5 else 'in-plane',
                              in_plane_frac=inpl / tot, dx=dx, dy=dy, dz=dz,
                              normal=o['normal'], scf=o['scf'], ef=o['ef'], E0=o['e0']))
    with open(D / 'hessian_qTP2.csv', 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=list(hrows[0].keys())); w.writeheader(); w.writerows(hrows)

    qhp = {}
    for r in rows_of(REPO / 'round4_2026-12-14' / 'data' / 'transport_hessian.csv'):
        qhp.setdefault(r['system'].replace('_qHP', ''), []).append(float(r['freq_thz']))
    comp = []
    for M in ['Ca', 'Sr', 'Ba']:
        qt = sorted([r['freq_THz'] for r in hrows if r['metal'] == M])
        qh = sorted(qhp[M])
        comp.append(dict(metal=M, qHP_modes=len(qh), qTP2_modes=len(qt),
                         qHP_min_THz=min(qh), qHP_max_THz=max(qh), qTP2_min_THz=min(qt), qTP2_max_THz=max(qt),
                         delta_min_THz=min(qt) - min(qh),
                         qTP2_lowest_character=next(r['character'] for r in hrows if r['metal'] == M and r['freq_THz'] == min(qt)),
                         qHP_modes_THz='; '.join('%.3f' % x for x in qh),
                         qTP2_modes_THz='; '.join('%.3f' % x for x in qt)))
    with open(D / 'hessian_comparison.csv', 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=list(comp[0].keys())); w.writeheader(); w.writerows(comp)

    # ---------------- verification summary ----------------
    ver = []
    for M in ['Sr', 'Ca']:
        sub = [r for r in rows if r['system'] == f'{M}_qTP2']
        ver.append(dict(check=f'{M}_qTP2 relax (9)', value=sum(r['relax_normal'] and r['relax_ionic'] for r in sub), total=len(sub)))
        ver.append(dict(check=f'{M}_qTP2 static (9)', value=sum(r['static_normal'] and r['static_scf'] for r in sub), total=len(sub)))
        ver.append(dict(check=f'{M}_qTP2 static gap@eps_0', value=round(next(r['gap'] for r in sub if r['strain_tag'] == 'eps_0'), 4), total=''))
        ver.append(dict(check=f'{M}_qTP2 overlap strains (gap<0)', value=sum(r['gap'] < 0 for r in sub),
                        total='; '.join(r['strain_tag'] for r in sub if r['gap'] < 0)))
        ver.append(dict(check=f'{M}_qTP2 relax Fmax max (eV/A)', value=round(max(r['relax_fmax'] for r in sub), 4), total=''))
        ver.append(dict(check=f'{M}_qTP2 relax steps min-max', value='%d-%d' % (min(r['relax_steps'] for r in sub), max(r['relax_steps'] for r in sub)), total=''))
    ver.append(dict(check='qTP2 Hessian runs normal/EDIFF', value=sum(r['normal'] and r['scf'] for r in hrows if r['mode'] == 1), total=3))
    ver.append(dict(check='qTP2 Hessian imaginary modes', value=sum(r['freq_THz'] < 0 for r in hrows), total=len(hrows)))
    ver.append(dict(check='independent DPT fits matching transport_dpt', value=sum(r['match_C2D'] and r['match_E1_vacmean'] and r['match_E1_core'] for r in ind), total=len(ind)))
    with open(D / 'verification.csv', 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=['check', 'value', 'total']); w.writeheader(); w.writerows(ver)

    # ---------------- failure / pending records ----------------
    failures = [
        dict(system='06_SCF_DOS_Ba50_zigzag', status='not in this delivery; diverged under ALGO=Normal',
             evidence='collaborator: ran ~15 h, SCF energies reached ~1e8 eV, repeated BRMIX; job stopped and raw output kept; retry planned with the 1b_scf_algo_all fallback'),
        dict(system='07_SCF_DOS_Ba50_double_rows', status='not in this delivery; diverged under ALGO=Normal',
             evidence='collaborator: ran ~17 h, SCF energies reached ~1e8 eV, error "Sub-Space-Matrix is not hermitian"; job stopped and raw output kept; retry planned with 1b_scf_algo_all'),
        dict(system='08_DPT_Ba50_qHP', status='not yet run',
             evidence='Ba@qHP 50% strain series; input in inputs/transport_stage6_dpt_inputs/Ba_qHP_50pct'),
    ]
    (D / 'failure_records_stage5.json').write_text(json.dumps(failures, indent=2))
    with open(D / 'failure_records_stage5.md', 'w') as fh:
        fh.write('| System | status | evidence |\n|---|---|---|\n')
        for r in failures:
            fh.write('| %s | %s | %s |\n' % (r['system'], r['status'], r['evidence']))

    # ---------------- print ----------------
    print('=== strains ===')
    for M in ['Sr', 'Ca']:
        print(M, ' '.join('%s:%+.4f' % (r['strain_tag'], r['gap']) for r in rows if r['system'] == f'{M}_qTP2'))
    print('=== DPT fits (vacmean) ===')
    for r in fits:
        print(r['system'], r['direction'], r['carrier'], 'C2D %.1f (R2 %.3f)' % (float(r['C2D_N_per_m']), float(r['C2D_R2'])),
              'E1 %+.3f (R2 %.3f)' % (float(r['E1_vacmean_eV']), float(r['R2_vacmean'])),
              'tau %.2e' % float(r['tau_Takagi_300K_s']))
    print('=== independent match ===')
    for r in ind:
        print(r['system'], r['direction'], r['carrier'], r['match_C2D'], r['match_E1_vacmean'], r['match_E1_core'])
    print('=== Hessian ===')
    for r in hrows:
        print(r['system'], r['mode'], '%.3f THz' % r['freq_THz'], r['character'])
    print('=== Hessian comparison ===')
    for r in comp:
        print(r['metal'], 'qHP %.3f-%.3f' % (r['qHP_min_THz'], r['qHP_max_THz']),
              'qTP2 %.3f-%.3f' % (r['qTP2_min_THz'], r['qTP2_max_THz']), 'delta_min %.3f' % r['delta_min_THz'])
    print('=== verification ===')
    for r in ver:
        print(r['check'], r['value'], '/', r['total'])


if __name__ == '__main__':
    main()
