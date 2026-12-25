#!/usr/bin/env python3
"""One row per structure (network, metal, filling): stability, lattice, gap, power factor.  No new VASP calculation.
    python3 calculations/filling_series_2026-12-25/scripts/collect.py
The filling is a property of the structure; the carrier density is a separate variable, so each structure is judged at
its own best density (|n| <= 1e14 cm-2).  Ranges are the two HSE treatments of run_screening.py.
25 / 50 / 75 % rows without numbers: inputs in inputs/transport_stage7_filling_inputs/.
"""
import csv, os, re
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.dirname(HERE); C = os.path.dirname(OUT)
R3 = f'{C}/round3a_2026-11-23/calculations'; R4 = f'{C}/round4_2026-12-14/calculations/transport_stage1'
R5 = f'{C}/round5_2026-12-18/calculations/filling_50pct'; R7 = f'{C}/round7_2026-12-25/calculations/electronic'
rows = lambda p: list(csv.DictReader(open(p)))
energy = lambda d: float(re.findall(r'E0=\s*(\S+)', open(f'{d}/OSZICAR').read())[-1])


def cell(d):
    L = open(f'{d}/POSCAR').read().split('\n'); v = np.array([[float(x) for x in l.split()] for l in L[2:5]]) * float(L[1])
    return np.linalg.norm(v[0]), np.linalg.norm(v[1]), abs(np.cross(v[0], v[1])[2])


SCF = {('qHP', 'none', 0): f'{R4}/qHP_pristine/1_scf', ('qTP2', 'none', 0): f'{R4}/qTP2_pristine/1_scf'}
NAME = {('qHP', 'none', 0): 'qHP_pristine', ('qTP2', 'none', 0): 'qTP2_pristine'}
for m in ('Ca', 'Sr', 'Ba'):
    SCF['qHP', m, 100] = f'{R4}/{m}_qHP/1_scf'; NAME['qHP', m, 100] = f'{m}_qHP'
    SCF['qTP2', m, 100] = f'{R7}/A_qTP2_{m}_full_filling/1_scf'; NAME['qTP2', m, 100] = f'{m}_qTP2'
for m in ('Ca', 'Ba'):
    SCF['qHP', m, 50] = f'{R5}/{m}_qHP_50pct/2_scf'; NAME['qHP', m, 50] = f'{m}_qHP_50pct'
CAGES = {'qHP': 2, 'qTP2': 1}
BULK = {r['metal']: float(r['E_bulk_per_atom']) for r in rows(f'{C}/round3a_2026-11-23/data/round3a_per_metal.csv')}
GAP = {r['system']: r for r in rows(f'{C}/transport_screening_2026-12-25/data/scissors.csv')}
key = lambda r: (r['system'], r['hse_treatment'], int(float(r['T_K'])), r['carrier'], r['direction'][0])
PF = {key(r): float(r['PF_uW_cmK2_tau1e_14']) for r in rows(f'{C}/transport_screening_2026-12-25/data/power_factor_summary.csv')}
DPT = {key(r): float(r['PF_uW_cmK2']) for r in rows(f'{C}/transport_dpt_2026-12-25/data/dpt_summary.csv')}
READY = [('qHP', m, p) for m in ('Ca', 'Ba') for p in (25, 75)] + [('qTP2', m, p) for m in ('Ca', 'Sr') for p in (25, 50, 75)]

if __name__ == '__main__':
    out = []
    for k in sorted(list(SCF) + READY, key=lambda k: (k[0], k[2], ['none', 'Ca', 'Sr', 'Ba'].index(k[1]))):
        net, m, pct = k; o = dict(network=net, metal=m, filling_pct=pct, status='calculated' if k in SCF else 'inputs ready')
        if k in SCF:
            s = NAME[k]; nm = CAGES[net] * pct / 100; a, b, A = cell(SCF[k])
            e0 = energy(SCF[net, 'none', 0]); e = energy(SCF[k])
            o.update(a_A=round(a, 3), b_A=round(b, 3), area_per_cage_A2=round(A / CAGES[net], 2),
                     binding_eV_per_metal=round((e - e0 - nm * BULK[m]) / nm, 3) if nm else '',
                     mixing_meV_per_cage=round(1000 * (e - (1 - pct / 100) * e0 - pct / 100 * energy(SCF[net, m, 100])) / CAGES[net], 1) if 0 < pct < 100 else '',
                     gap_PBE_eV=round(float(GAP[s]['gap_PBE_dense_eV']), 3), gap_HSE_eV=round(float(GAP[s]['gap_HSE_mesh_eV']), 3))
            for q in 'np':
                d = max('xy', key=lambda d: PF.get((s, 'rigid', 300, q, d), -1)); o[f'{q}_direction'] = d
                for T in (300, 700):
                    v = [PF.get((s, h, T, q, d), 0.) for h in ('rigid', 'hsek')]          # 0: only bipolar densities left
                    o[f'PF_{q}_{T}K_min'], o[f'PF_{q}_{T}K_max'] = round(min(v), 1), round(max(v), 1)
                v = [DPT[s, h, 300, q, d] for h in ('rigid', 'hsek') if (s, h, 300, q, d) in DPT]
                if v: o[f'PF_{q}_300K_DPT_min'], o[f'PF_{q}_300K_DPT_max'] = round(min(v)), round(max(v))
        out.append(o)
    names = list(dict.fromkeys(x for o in out for x in o))
    with open(f'{OUT}/data/filling_series.csv', 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=names, lineterminator='\n'); w.writeheader(); w.writerows(out)
    for o in out: print(' '.join(str(v) for v in o.values()))
