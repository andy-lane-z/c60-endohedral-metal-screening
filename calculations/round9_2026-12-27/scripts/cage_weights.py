#!/usr/bin/env python3
"""On which cage do the bands around the gap live?  PROCAR is too large to send; this script turns it into a small table.
    python3 cage_weights.py FOLDER [FOLDER ...]
FOLDER holds PROCAR (LORBIT = 11) and POSCAR.  Writes results/cage_weights__<task>__<step>.csv next to this script: the 10
highest occupied and 10 lowest empty bands at every k point, with the weight on the cage of every metal atom (cageN), on the
empty cages and on the metal atoms.  Standard library only, Python 3.6 or newer.
"""
import gzip, io, itertools, os, re, sys

HALF = 10                      # bands kept on each side of the gap


def shown(group): return {'empty': '空笼', 'metal': '金属'}.get(group, group.replace('cage', '笼 '))      # name on the screen


def opened(folder, name):
    """text file in folder, plain or gzipped; None when it is missing"""
    p = os.path.join(folder, name)
    if os.path.exists(p) and os.path.getsize(p) > 0: return io.open(p, encoding='latin-1')
    return io.TextIOWrapper(gzip.open(p + '.gz'), encoding='latin-1') if os.path.exists(p + '.gz') else None


def structure(folder):
    """lattice, element of every atom, fractional coordinates"""
    f = opened(folder, 'POSCAR') or opened(folder, 'CONTCAR')
    if f is None: raise ValueError('no POSCAR')
    with f: L = f.read().split('\n')
    s = float(L[1].split()[0]); lat = [[s * float(x) for x in l.split()[:3]] for l in L[2:5]]
    el = [e for e, k in zip(L[5].split(), L[6].split()) for _ in range(int(k))]; i = 7 + (L[7].strip()[:1] in ('S', 's'))
    if L[i].strip()[:1] not in ('D', 'd'): raise ValueError('POSCAR is not in direct coordinates')
    return lat, el, [[float(x) for x in l.split()[:3]] for l in L[i + 1:i + 1 + len(el)]]


def cages(lat, el, F):
    """groups of atom numbers (from 0): cage1, cage2 ... = the 60 carbon atoms nearest to each metal atom; empty = the rest"""
    def dist(a, b):
        d = [x - y - round(x - y) for x, y in zip(a, b)]
        return sum(sum(d[i] * lat[i][j] for i in range(3)) ** 2 for j in range(3)) ** 0.5
    C = [i for i, e in enumerate(el) if e == 'C']; M = [i for i, e in enumerate(el) if e != 'C']; out, used = [], set()
    for n, m in enumerate(M):
        r = sorted((dist(F[i], F[m]), i) for i in C); own = set(i for _, i in r[:60])
        if len(own) < 60 or own & used or (len(r) > 60 and r[60][0] - r[59][0] < 0.05): raise ValueError('cannot tell the cages apart')
        used |= own; out.append(('cage%d' % (n + 1), own))
    rest = set(C) - used
    if rest: out.append(('empty', rest))
    if M: out.append(('metal', set(M)))
    return out


def bands(folder, groups):
    """rows: spin, number of the k point, kx, ky, kz, weight, band, energy, occupation, weight on every group"""
    f = opened(folder, 'PROCAR'); occ, n = [], 0
    if f is None: raise ValueError('no PROCAR')
    with f:                                       # first k point only: how many bands are filled?
        for line in f:
            if line.lstrip().startswith('k-point'):
                n += 1
                if n == 2: break
            elif line.startswith('band'): occ.append(float(line.split()[-1]))
    if not occ: raise ValueError('PROCAR has no bands')
    top = sum(o > 0.5 * max(occ) for o in occ); rows, spin, k, nat = [], 0, None, 0
    with opened(folder, 'PROCAR') as f:           # ISPIN = 2: the second spin follows with a header of its own
        for line in f:
            if line.startswith('# of k-points'):
                spin += 1; nat = int(re.findall(r'\d+', line)[2])
            elif line.lstrip().startswith('k-point'):
                num, rest = line.split(':', 1); k = [int(num.split()[1])] + [float(x) for x in re.findall(r'-?\d+\.\d+', rest)]
            elif line.startswith('band'):
                w = line.split(); b, e, o = int(w[1]), float(w[4]), float(w[7])
                if not top - HALF < b <= top + HALF:
                    next(itertools.islice(f, nat + 2, nat + 2), None); continue      # skip this band quickly
                next(f)
                if 'tot' not in next(f): raise ValueError('unexpected PROCAR format')
                w = [float(next(f).split()[-1]) for _ in range(nat)]
                rows.append([spin] + k + [b, e, o] + [sum(w[i] for i in g) for _, g in groups])
    return rows


def edges(rows, groups):
    """for every spin the highest filled and the lowest empty band, with the share of every group (average over the k points)"""
    for s in sorted(set(r[0] for r in rows)):
        R = [r for r in rows if r[0] == s]; full = max(r[8] for r in rows); nb = sorted(set(r[6] for r in R))
        mean = dict((b, sum(r[5] * r[8] for r in R if r[6] == b) / sum(r[5] for r in R if r[6] == b)) for b in nb)
        top = max([b for b in nb if mean[b] > 0.5 * full] or [nb[0]])
        for b, what in ((top, '最高占据带'), (top + 1, '最低空带')):
            w = [sum(r[5] * r[9 + j] for r in R if r[6] == b) for j in range(len(groups))]; tot = sum(w) or 1
            yield s, b, what, [(g, 100 * x / tot) for (g, _), x in zip(groups, w)]


def main(folders):
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', line_buffering=True)
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'results'); bad = 0
    if not folders: print('用法：python3 cage_weights.py 文件夹 [文件夹 ...]'); return 1
    for d in folders:
        name = '__'.join(os.path.abspath(d).split(os.sep)[-2:])
        try:
            lat, el, F = structure(d); groups = cages(lat, el, F); rows = bands(d, groups)
        except (ValueError, OSError, IndexError, StopIteration) as e:
            print('%s：没有处理（%s）' % (name, {'no PROCAR': '没有 PROCAR', 'no POSCAR': '没有这个文件夹，或里面没有 POSCAR'}.get(str(e), e))); bad = 1; continue
        if not os.path.isdir(out): os.makedirs(out)
        with io.open(os.path.join(out, 'cage_weights__%s.csv' % name), 'w', encoding='utf-8') as f:
            f.write(','.join(['spin', 'k', 'kx', 'ky', 'kz', 'kweight', 'band', 'energy_eV', 'occupation'] + [g for g, _ in groups]) + '\n')
            for r in rows: f.write('%d,%d,%.6f,%.6f,%.6f,%.6f,%d,%.4f,%.3f,' % tuple(r[:9]) + ','.join('%.3f' % x for x in r[9:]) + '\n')
        print('%s -> results/cage_weights__%s.csv' % (name, name)); two = rows[-1][0] == 2
        for s, b, what, share in edges(rows, groups):
            print('      %s第 %d 带（%s）：' % (('', '自旋上 ', '自旋下 ')[s if two else 0], b, what) + '，'.join('%s %.0f %%' % (shown(g), x) for g, x in share))
    return bad


if __name__ == '__main__': sys.exit(main(sys.argv[1:]))
