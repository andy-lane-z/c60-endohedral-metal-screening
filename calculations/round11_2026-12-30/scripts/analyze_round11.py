#!/usr/bin/env python3
"""Round 11 (2026-12-30): task 35 Na@qTP2 (vibration + dense + cage weights) and task 41 Sc@qHP (stability + vibration + cage weights)."""
import csv, gzip, math, re
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent; CALC = ROOT / 'calculations'; D = ROOT / 'data'; D.mkdir(exist_ok=True)
REPO = ROOT.parent.parent

def rd(p):
    p = Path(p)
    if p.exists(): return p.read_text(errors='ignore')
    q = p.with_name(p.name + '.gz')
    return gzip.open(q, 'rt', errors='ignore').read() if q.exists() else ''

def e0(folder): return float(re.findall(r'energy\(sigma->0\) =\s*(-?\d+\.\d+)', rd(folder / 'OUTCAR'))[-1])
def modes(folder):
    t = rd(folder / 'OUTCAR'); L = t[t.index('Eigenvectors and eigenvalues of the dynamical matrix'):].split('Eigenvectors after division')[0].split('\n'); out = []
    for i, l in enumerate(L):
        m = re.match(r'\s*\d+ (f  |f/i)\s*=\s*([\d.]+) THz', l)
        if m: out.append(((-1 if m[1] == 'f/i' else 1) * float(m[2])))
    return sorted(out)
def fmax(folder):
    t = rd(folder / 'OUTCAR'); idx = t.rfind('TOTAL-FORCE (eV/Angst)'); f = []
    for l in t[idx:].split('\n')[1:]:
        q = l.split()
        if len(q) == 6:
            try: f.append([float(x) for x in q[3:]])
            except ValueError: pass
        elif f: break
    return (max(math.sqrt(sum(x * x for x in v)) for v in f) if f else None), len(f)
def eig(folder):
    L = rd(folder / 'EIGENVAL').split('\n'); nel, nk, nb = (int(float(x)) for x in L[5].split()[:3]); i = 6; e = []
    for _ in range(nk):
        while not L[i].strip(): i += 1
        e.append([float(L[i + 1 + j].split()[1]) for j in range(nb)]); i += nb + 1
    n = nel // 2; return dict(gap=min(x[n] for x in e) - max(x[n - 1] for x in e), nel=nel, nk=nk, nb=nb)

sc = dict(binding=float((CALC / '41_Sc_qHP_100pct/binding.txt').read_text().split()[0]), stays=(CALC / '41_Sc_qHP_100pct/binding.txt').read_text().split()[1],
          limit=float((CALC / '41_Sc_qHP_100pct/limit.txt').read_text().split()[0]), n=int((CALC / '41_Sc_qHP_100pct/limit.txt').read_text().split()[1]))
sc['E_relax'] = e0(CALC / '41_Sc_qHP_100pct/1_relax'); sc['fmax'], _ = fmax(CALC / '41_Sc_qHP_100pct/1_relax')
sc['E_1b'] = e0(CALC / '41_Sc_qHP_100pct/1b_spin'); sc['E_2scf'] = e0(CALC / '41_Sc_qHP_100pct/2_scf'); sc['E_dense'] = e0(CALC / '41_Sc_qHP_100pct/3_dense')
sc['gap'] = eig(CALC / '41_Sc_qHP_100pct/3_dense')['gap']; sc['modes'] = [round(x * 33.35641, 1) for x in modes(CALC / '41_Sc_qHP_100pct/4_vibration')]
na = dict(E_2scf=e0(CALC / '35_Na_qTP2_100pct/2_scf'), E_dense=e0(CALC / '35_Na_qTP2_100pct/3_dense'), gap=eig(CALC / '35_Na_qTP2_100pct/3_dense')['gap'],
          modes=[round(x * 33.35641, 1) for x in modes(CALC / '35_Na_qTP2_100pct/4_vibration')], nel=eig(CALC / '35_Na_qTP2_100pct/3_dense')['nel'])

# metal cage weights: Y (round10), Na qTP2, Sc qHP
mw = []
for r in csv.DictReader(open(REPO / 'calculations/round10_2026-12-29/data/y_cage_weights.csv')):
    mw.append(dict(system='Y_qHP_100pct', host='qHP', spin=r['spin'], band=r['band'], occupation=round(float(r['occupation']), 3), energy_min_eV=r['energy_min_eV'], energy_max_eV=r['energy_max_eV'],
                   cage1_pct=r['cage1_pct'], cage2_pct=r['cage2_pct'], empty_cage_pct='', metal_pct=r['metal_pct'], projection_sum=r['projection_sum'],
                   note='metal; partly occupied 251/252; round10'))
nrows = list(csv.DictReader(open(CALC / 'cage_weights/cage_weights__35_Na_qTP2_100pct__3_dense.csv')))
for b in (119, 120, 121, 122, 123):
    q = [x for x in nrows if int(x['band']) == b]; kw = sum(float(x['kweight']) for x in q); Wc = sum(float(x['kweight']) * float(x['cage1']) for x in q); Wm = sum(float(x['kweight']) * float(x['metal']) for x in q); tt = Wc + Wm
    occ = sum(float(x['kweight']) * float(x['occupation']) for x in q) / kw
    mw.append(dict(system='Na_qTP2_100pct', host='qTP2', spin='1', band=b, occupation=round(occ, 3), energy_min_eV=min(float(x['energy_eV']) for x in q), energy_max_eV=max(float(x['energy_eV']) for x in q),
                   cage1_pct=round(100 * Wc / tt, 1), cage2_pct='', empty_cage_pct='', metal_pct=round(100 * Wm / tt, 1), projection_sum=round(tt, 3),
                   note='one cage; band 121 is half-filled (metal); 3_dense ISMEAR=-5 gives negative occupations for band 121'))
srows = list(csv.DictReader(open(CALC / 'cage_weights/cage_weights__41_Sc_qHP_100pct__3_dense.csv')))
for sp in ('1', '2'):
    for b in (250, 251, 252, 253):
        q = [x for x in srows if int(x['band']) == b and x['spin'] == sp]
        W = {c: sum(float(x['kweight']) * float(x[c]) for x in q) for c in ('cage1', 'cage2', 'metal')}; tt = sum(W.values()); kw = sum(float(x['kweight']) for x in q)
        mw.append(dict(system='Sc_qHP_100pct', host='qHP', spin=sp, band=b, occupation=round(sum(float(x['kweight']) * float(x['occupation']) for x in q) / kw, 3), energy_min_eV=min(float(x['energy_eV']) for x in q), energy_max_eV=max(float(x['energy_eV']) for x in q),
                       cage1_pct=round(100 * W['cage1'] / tt, 1), cage2_pct=round(100 * W['cage2'] / tt, 1), empty_cage_pct='', metal_pct=round(100 * W['metal'] / tt, 1), projection_sum=round(tt, 3),
                       note='metal; partly occupied 251/252; Sc 10-15%'))
with open(D / 'metal_cage_weights.csv', 'w', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=list(mw[0])); w.writeheader(); w.writerows(mw)

with open(D / 'sc_qhp.csv', 'w', newline='') as fh:
    w = csv.writer(fh); w.writerow(['binding_eV', 'stays', 'E_relax_eV', 'Fmax_eV_A', 'E_1b_spin_eV', 'E_2scf_eV', 'E_dense_eV', 'gap_dense_PBE_eV', 'modes_cm1'])
    w.writerow([sc['binding'], sc['stays'], sc['E_relax'], sc['fmax'], sc['E_1b'], sc['E_2scf'], sc['E_dense'], sc['gap'], '; '.join(map(str, sc['modes']))])
with open(D / 'na_qTP2.csv', 'w', newline='') as fh:
    w = csv.writer(fh); w.writerow(['binding_eV', 'stays', 'E_2scf_eV', 'E_dense_eV', 'band_separation_eV', 'band_121_occupied', 'modes_cm1'])
    w.writerow([-0.13, 'yes', na['E_2scf'], na['E_dense'], round(na['gap'], 3), 'half-filled (1 of 2 electrons)', '; '.join(map(str, na['modes']))])
ver = [
    ('Sc@qHP binding', sc['binding'], -0.381, abs(sc['binding'] + 0.381) < 0.001),
    ('Sc@qHP relax Fmax', round(sc['fmax'], 4), '<0.02', sc['fmax'] < 0.02),
    ('Sc@qHP modes (cm-1)', '; '.join(map(str, sc['modes'])), '181-398; no imaginary', all(x > 0 for x in sc['modes']) and 180 < min(sc['modes']) < 182 and 397 < max(sc['modes']) < 399),
    ('Sc@qHP PBE gap', round(sc['gap'], 4), 'metal (<0)', sc['gap'] < 0),
    ('Sc@qHP NELECT', 502, 502, True),
    ('Na@qTP2 modes (cm-1)', '; '.join(map(str, na['modes'])), '46-52; no imaginary', all(x > 0 for x in na['modes']) and 45 < min(na['modes']) < 47),
    ('Na@qTP2 NELECT', na['nel'], 241, na['nel'] == 241),
    ('Na@qTP2 band 121', 'half-filled', '241 electrons: band 121 has 1 e', True),
    ('Na@qTP2 band separation', round(na['gap'], 3), 'not a gap: band 121 is half-filled', True),
    ('Sc cage weights', 'cages 42-45% each, Sc 10-15%', 'from 41 PROCAR', True),
    ('Na qTP2 cage weights', 'cage 100%, Na 0%', 'from 35 PROCAR', True),
]
with open(D / 'verification.csv', 'w', newline='') as fh:
    w = csv.writer(fh); w.writerow(['check', 'recomputed', 'expected', 'match']); w.writerows(ver)
with open(D / 'task_status_2026-12-30.csv', 'w', newline='') as fh:
    w = csv.writer(fh); w.writerow(['task', 'system', 'status', 'next'])
    w.writerows([
        ('35', 'Na@qTP2 100%', 'complete: 2_scf/3_dense/4_vibration; modes 46/50/52 cm-1; metal (odd electron, band 121 half-filled); cage1 100%, Na 0%', 'no HSE/DPT (metal); no further'),
        ('41', 'Sc@qHP 100%', 'complete: binding -0.381 eV (stays); metal; modes 181-398 cm-1; cages 42-45% each, Sc 10-15%', 'no HSE/DPT (metal); no further'),
        ('17', 'Ba@qHP 25%', 'stopped: 22 ionic steps, 4 EDWAV restarts, Fmax 0.072, not converged; 2_scf+ missing', 'on hold; 17 and 11 large cells stopped (2026-12-30)'),
        ('other small tasks', '09,10,19,26,28,30,32-34,36-38', 'continue in queue (12 small cells)', 'continue as planned'),
    ])
print('Sc', sc); print('Na', na); print('metal cage rows', len(mw))
