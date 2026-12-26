#!/usr/bin/env python3
"""E0 and its D3 part for every round-3b run, read from the release archive without unpacking it.
    python3 -I calculations/round3b_2026-12-04/scripts/d3_energies_from_release.py round3b_3d_plus_Cs_qHP_no_POTCAR.tar.gz
Writes data/round3b_d3_energies.csv.  The OUTCAR files of this round are only in the release round3b-2026-12-04.
"""
import csv, gzip, os, re, sys, tarfile

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data', 'round3b_d3_energies.csv')
rows = []
with tarfile.open(sys.argv[1]) as T:
    for m in sorted((m for m in T.getmembers() if m.isfile() and re.search(r'/OUTCAR(\.gz)?$', m.name)), key=lambda m: m.name):
        b = T.extractfile(m).read(); t = (gzip.decompress(b) if m.name.endswith('.gz') else b).decode(errors='replace')
        e = re.findall(r'energy\(sigma->0\) =\s*(-?\d+\.\d+)', t); d = re.findall(r'Edisp \(eV\)\s*(-?\d+\.\d+)', t)
        rows.append(dict(path=re.sub(r'^\./|/OUTCAR(\.gz)?$', '', m.name), E0_eV=e[-1] if e else '', E_D3_eV=d[-1] if d else '', normal_end='General timing' in t))
with open(OUT, 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator='\n'); w.writeheader(); w.writerows(rows)
print(len(rows), 'runs ->', OUT)
