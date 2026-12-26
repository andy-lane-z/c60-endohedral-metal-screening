#!/usr/bin/env python3
"""One line for every finished calculation: energy, gap, spin moment of every cage.
    python3 summary.py FOLDER [FOLDER ...]
Uses OUTCAR, EIGENVAL and POSCAR.  A gap is only reported when every k point has the same number of filled bands: on a coarse
mesh a metal also shows an energy difference between its filled and empty levels.  Standard library only, Python 3.6 or newer.
"""
import io, os, re, sys
from cage_weights import opened, structure, cages, shown


def levels(folder):
    """for every spin a list over k points of (k, [(energy, occupation from 0 to 1), ...])"""
    f = opened(folder, 'EIGENVAL')
    if f is None: return None
    with f: L = f.read().split('\n')
    spins = int(L[0].split()[3]); nk, nb = [int(x) for x in L[5].split()[1:3]]; out = [[] for _ in range(spins)]; i = 6
    for _ in range(nk):
        while not L[i].strip(): i += 1
        k = [float(x) for x in re.findall(r'-?\d+\.\d+(?:E[+-]\d+)?', L[i])[:3]]; rows = [[float(x) for x in l.split()] for l in L[i + 1:i + 1 + nb]]; i += nb + 1
        for s in range(spins): out[s].append((k, [(r[1 + s], r[1 + spins + s]) for r in rows]))
    return out


def gap(lev):
    """(gap, text); gap is None for a metal"""
    full = [[sum(o > 0.5 for _, o in e) for _, e in spin] for spin in lev]
    v = max((e[n - 1][0], s, k) for s, spin in enumerate(lev) for (k, e), n in zip(spin, full[s]) if n > 0)
    c = min((e[n][0], s, k) for s, spin in enumerate(lev) for (k, e), n in zip(spin, full[s]) if n < len(e))
    if any(len(set(n)) > 1 for n in full): return None, '金属（各 k 点的占据带数不同）'
    if c[0] <= v[0]: return None, '金属（价带与导带重叠）'
    at = lambda x: '(%.3f %.3f)%s' % (round(x[2][0], 3) + 0.0, round(x[2][1], 3) + 0.0, ('', ' 自旋' + '上下'[x[1]])[len(lev) - 1])
    return c[0] - v[0], '带隙 %.3f eV，价带顶 k = %s，导带底 k = %s' % (c[0] - v[0], at(v), at(c))


def moments(text, groups, n):
    """moment of every group of atoms from the last magnetisation table of OUTCAR (inside the atomic spheres), or None"""
    i = text.rfind('magnetization (x)')
    if i < 0: return None
    m = dict((int(l.split()[0]), float(l.split()[-1])) for l in text[i:].split('\n')[1:n + 8] if re.match(r'\s+\d+\s', l))
    return [(g, sum(m[a + 1] for a in atoms)) for g, atoms in groups] if len(m) == n else None


def line(folder):
    f = opened(folder, 'OUTCAR')
    if f is None: return '还没有结果'
    with f: text = f.read()
    if 'General timing' not in text: return '没有算完'
    out = [] if 'aborting loop because EDIFF is reached' in text else ['**电子步未收敛**']
    if not re.search(r'ICHARG *= *1[0-9] ', text):               # with a fixed density the energy has no meaning
        out.append('E0 = %.4f eV' % float(re.findall(r'energy\(sigma->0\) = +(-?\d+\.\d+)', text)[-1]))
    lev = levels(folder)
    if lev: out.append(gap(lev)[1])
    lat, el, F = structure(folder); m = moments(text, [g for g in cages(lat, el, F) if g[0] != 'metal'], len(el))
    if m: out.append('自旋矩 ' + '，'.join('%s %+.2f' % (shown(g), x) for g, x in m) + ' μB')
    return '；'.join(out)


if __name__ == '__main__':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', line_buffering=True)
    for d in sys.argv[1:]:
        try: t = line(d)
        except (ValueError, IndexError, KeyError, OSError) as e: t = '读不出来（%s）' % e
        print('      %s：%s' % (os.path.basename(os.path.abspath(d)), t))
