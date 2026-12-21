#!/usr/bin/env python3
"""Summarise ACF.dat: charge on each metal atom and electrons transferred to the C60 network.
usage: python3 bader_summary.py <dir with POSCAR (or CONTCAR), POTCAR, ACF.dat>
"""
import os, re, sys
d = sys.argv[1]
pos = open(os.path.join(d, 'CONTCAR' if os.path.exists(os.path.join(d, 'CONTCAR')) else 'POSCAR')).read().split('\n')
el, n = pos[5].split(), [int(x) for x in pos[6].split()]
zval = [float(z) for z in re.findall(r'ZVAL\s*=\s*([\d.]+)', open(os.path.join(d, 'POTCAR')).read())]
assert len(zval) == len(el), 'POTCAR species do not match POSCAR'
species = [e for e, k in zip(el, n) for _ in range(k)]
zv = {e: z for e, z in zip(el, zval)}
q = []
for line in open(os.path.join(d, 'ACF.dat')):
    f = line.split()
    if len(f) >= 5 and f[0].isdigit():
        q.append(float(f[4]))
assert len(q) == len(species), 'ACF.dat atom count does not match POSCAR'
net = [zv[s] - c for s, c in zip(species, q)]           # + = atom lost electrons
metal = [(i, s, x) for i, (s, x) in enumerate(zip(species, net)) if s != 'C']
carbon = sum(x for s, x in zip(species, net) if s == 'C')
name = os.path.basename(os.path.dirname(os.path.abspath(d)))
print(f'{name:16s} metal charges: ' + ', '.join(f'{s}{i + 1} {x:+.2f} e' for i, s, x in metal) +
      f' | electrons gained by C network: {-carbon:.2f} e')
