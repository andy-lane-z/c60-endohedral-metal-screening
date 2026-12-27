#!/usr/bin/env python3
"""Why do transferred electrons stabilise qHP but not qTP?  Rigid-band test, no new VASP calculation.
    python3 calculations/polymerisation_rigid_band_2026-12-25/scripts/rigid_band.py
1 or 2 electrons per cage are put into the empty PBE bands of the metal-free networks (energies relative to the vacuum
level); the energy difference qHP - qTP is compared with the DFT difference of the polymerisation energies.
The isolated-cage term is the same for both networks and cancels in the difference.

data/open_networks.csv: which metals without a binding energy on qHP still need a calculation?  An estimate only answers this
question; it is not a result.
  3 or 4 valence electrons (Sc, Y, Ti, Zr): binding on qTP2 (calculated, or isolated cage + effect of qTP2 on the metal above
  it in the periodic table) + gain of qHP over qTP2, from the empty bands times 1.0 to 1.55 (DFT gives 1.21 to 1.55 times
  the gain of the empty bands for Ca, Sr, Ba).
  All others keep d electrons: the network changed the value of the isolated cage by -0.53 eV at most (Cr on qHP).
"""
import csv, gzip, os, re
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.dirname(HERE); C = os.path.dirname(OUT)
T = f'{C}/round4_2026-12-14/calculations/transport_stage1'
rd = lambda p: gzip.open(p, 'rt', errors='replace').read()


def bands(d):
    L = rd(f'{d}/EIGENVAL.gz').split('\n'); nel, nk, nb = (int(float(x)) for x in L[5].split()[:3]); w, e, i = [], [], 6
    for _ in range(nk):
        while not L[i].strip(): i += 1
        w.append(float(L[i].split()[3])); i += 1; e.append([float(L[i + j].split()[1]) for j in range(nb)]); i += nb
    return nel, np.array(w) / sum(w), np.array(e)


def band_energy(e, w, n):
    """energy of n electrons per cell in the bands e(k, band) at T = 0"""
    o = np.argsort(e.ravel()); x = e.ravel()[o]; W = 2 * np.repeat(w, e.shape[1])[o]; c = np.cumsum(W)
    return float((x * W * np.clip((n - (c - W)) / W, 0, 1)).sum())


if __name__ == '__main__':
    E = {}
    for mesh in ('3_dense_dos_boltztrap', '1_scf'):                 # second mesh: convergence check
        for net, cages in (('qHP', 2), ('qTP2', 1)):
            d = f'{T}/{net}_pristine'
            v = np.mean([float(x) for x in re.findall(r'vacuum level on the upper side and lower side of the slab\s+(\S+)\s+(\S+)', rd(f'{d}/1_scf/OUTCAR.gz'))[-1]])
            nel, w, e = bands(f'{d}/{mesh}')
            for q in range(1, 5): E[mesh, net, q] = band_energy(e[:, nel // 2:] - v, w, q * cages) / cages
        print(mesh, {q: round(E[mesh, 'qHP', q] - E[mesh, 'qTP2', q], 3) for q in range(1, 5)})
    P = {(r['metal'], r['host']): float(r['dE_poly_eV_per_cage']) for r in csv.DictReader(open(f'{C}/../figures/data/fig4_polymerisation_effect.csv'))}
    m0 = '3_dense_dos_boltztrap'; rows = []
    for q, ms in ((1, 'Li Na K Rb Cs'), (2, 'Be Mg Ca Sr Ba')):
        for m in ms.split():
            rows.append(dict(metal=m, valence_electrons=q, dE_poly_qHP_eV=round(P[m, 'qHP'], 3), dE_poly_qTP_eV=round(P[m, 'qTP2'], 3),
                             DFT_qHP_minus_qTP_eV=round(P[m, 'qHP'] - P[m, 'qTP2'], 3),
                             rigid_band_qHP_eV_per_cage=round(E[m0, 'qHP', q], 3), rigid_band_qTP_eV_per_cage=round(E[m0, 'qTP2', q], 3),
                             rigid_band_qHP_minus_qTP_eV=round(E[m0, 'qHP', q] - E[m0, 'qTP2', q], 3)))
    with open(f'{OUT}/data/rigid_band.csv', 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]), lineterminator='\n'); w.writeheader(); w.writerows(rows)
    for r in rows: print(*r.values())

    B = {r['metal']: r for r in csv.DictReader(open(f'{C}/../data/01_binding_energies.csv'))}; b = lambda m, h: float(B[m][f'binding_{h}_eV']) if B[m][f'binding_{h}_eV'] else None
    gain = {q: E[m0, 'qHP', q] - E[m0, 'qTP2', q] for q in range(1, 5)}; ratio = {m: (P[m, 'qHP'] - P[m, 'qTP2']) / gain[2] for m in ('Ca', 'Sr', 'Ba')}; HIGH = max(ratio.values())
    print('gain from the empty bands', {q: round(v, 3) for q, v in gain.items()}, ' DFT / empty bands', {m: round(v, 2) for m, v in ratio.items()}); ABOVE = {'Y': 'Sc', 'Zr': 'Ti'}; out = []
    D = 'Sc Ti V Cr Mn Fe Co Ni Cu Zn Y Zr Nb Mo Tc Ru Rh Pd Ag Cd'.split(); effect = min(P[m, h] for m, h in P if m in D[2:10])                              # network minus isolated cage
    for i, m in enumerate(D):
        if b(m, 'qHP') is not None: continue
        q = i % 10 + 3; r = dict(metal=m, valence_electrons=q)
        if q < 5:
            start = b(m, 'qTP2') if b(m, 'qTP2') is not None else b(m, 'C60') + P[ABOVE[m], 'qTP2']; lo, hi = start + HIGH * gain[q], start + gain[q]
            how = 'qTP2 calculated' if b(m, 'qTP2') is not None else f'isolated cage calculated, effect of qTP2 as for {ABOVE[m]}'; how += '; gain of qHP from the empty bands'
        else: start = b(m, 'C60') if b(m, 'C60') is not None else b(m, 'qTP2'); lo, hi = start + effect, start; how = ('isolated cage' if b(m, 'C60') is not None else 'qTP2') + ' calculated; lowest value with the largest effect of a network on a d metal (Cr)'
        out.append(dict(**r, estimate_qHP_low_eV=round(lo, 2), estimate_qHP_high_eV=round(hi, 2), needs_a_calculation='yes' if lo < 0 else 'no', basis=how))
    with open(f'{OUT}/data/open_networks.csv', 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=list(out[0]), lineterminator='\n'); w.writeheader(); w.writerows(out)
    for r in out: print(*r.values())
