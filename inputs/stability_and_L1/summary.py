#!/usr/bin/env python3
"""One line for every finished calculation: energy, structure, gap, spin moments, vibrations; for a relaxation that is still
going on, the largest force of every ionic step.
    python3 summary.py FOLDER [FOLDER ...]
Uses OUTCAR, EIGENVAL and POSCAR.  A gap is only reported when every k point has the same number of filled bands: on a coarse
mesh a metal also shows an energy difference between its filled and empty levels.  Standard library only, Python 3.6 or newer.
"""
import io, os, re, signal, sys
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


def same_bands(folder, a, b):
    """largest difference (eV) between the levels of two meshes at their common k points: filled bands and the two lowest empty ones"""
    big, one, n = 0., 0, max(sum(o > .5 for _, o in e) for _, e in a[0]) + 2
    for x, y in zip(a, b):
        for k, e in y:
            for q, g in x:
                if all(abs(p - r - round(p - r)) < 1e-4 for p, r in zip(k, q)): one += 1; big = max([big] + [abs(u[0] - w[0]) for u, w in list(zip(e, g))[:n]]); break
    return (one, big) if one else None


def progress(folder, text):
    """a relaxation that has not converged yet: energy and largest force on an atom in the ionic steps of the present run"""
    E, F = [], []
    for t in text.split('LOOP+:')[:-1]:
        e = re.findall(r'energy\(sigma->0\) = +(-?\d+\.\d+)', t); i = t.rfind('TOTAL-FORCE (eV/Angst)')
        if not e or i < 0: continue
        f = [[float(x) for x in l.split()[3:6]] for l in t[i:t.index('total drift:', i)].split('\n')[2:] if len(l.split()) == 6]
        E.append(float(e[-1])); F.append(max(sum(x * x for x in v) ** .5 for v in f))
    f = opened(folder, 'INCAR'); goal = ''
    if f is not None:
        with f: goal = '，要小于 %g' % -float(re.search(r'EDIFFG *= *(\S+)', f.read()).group(1))
    if not E: return '还没有完成第一个离子步'
    return '这一轮 %d 个离子步，E0 = %.4f eV，各步最大受力 %s eV/Å%s' % (len(E), E[-1], '、'.join('%.3f' % x for x in F[-8:]), goal)


def line(folder):
    name = os.path.basename(os.path.abspath(folder)); f = opened(folder, 'OUTCAR')
    if f is None: return '还没有结果'
    with f: text = f.read()
    if name == '1_relax' and 'reached required accuracy' not in text: return '没有算完，' + progress(folder, text)
    if 'General timing' not in text: return '没有算完'
    if name == '4_vibration':
        m = [(-1 if i == '/i' else 1) * float(x) for i, x in re.findall(r'^ *\d+ f(/i|  )= +\S+ THz +\S+ 2PiTHz +(\S+) cm-1', text, re.M)]
        return '金属原子的振动 %s cm⁻¹' % '、'.join('%.0f%s' % (abs(x), 'i' if x < 0 else '') for x in sorted(m)) + ('；有虚频，金属会离开这个位置' if min(m) < -5 else '')
    out = [] if 'aborting loop because EDIFF is reached' in text else ['**电子步未收敛**']
    energy = lambda t: float(re.findall(r'energy\(sigma->0\) = +(-?\d+\.\d+)', t)[-1]); lev = levels(folder)
    if not re.search(r'ICHARG *= *1[0-9] ', text): out.append('E0 = %.4f eV' % energy(text))        # with a fixed density the energy has no meaning
    if name == '1_relax':
        a = [l.split()[:3] for l in text[text.rfind('direct lattice vectors'):].split('\n')[1:3]]; out.append('%d 个离子步' % text.count('LOOP+:'))
        out.append('a、b = %s Å' % '、'.join('%.3f' % sum(float(x) ** 2 for x in v) ** .5 for v in a)); return '；'.join(out)
    if lev: out.append(gap(lev)[1])
    before = os.path.join(folder, '..', '2_scf'); f = opened(before, 'OUTCAR') if name == '3_dense' else None
    if f is not None:
        with f: out.append('与 2_scf 的能量差 %+.1f meV' % (1000 * (energy(text) - energy(f.read()))))
        other = levels(before); c = same_bands(folder, lev, other) if lev and other and len(lev) == len(other) else None
        if c: out.append('%d 个共同 k 点上能级最多差 %.1f meV' % (c[0], 1000 * c[1]) + ('，**太大，不要用**' if c[1] > .02 else ''))
    lat, el, F = structure(folder); m = moments(text, [g for g in cages(lat, el, F) if g[0] != 'metal'], len(el))
    if m: out.append('自旋矩 ' + '，'.join('%s %+.2f' % (shown(g), x) for g, x in m) + ' μB')
    return '；'.join(out)


if __name__ == '__main__':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', line_buffering=True)
    signal.signal(signal.SIGPIPE, signal.SIG_DFL)               # quiet when the output is cut by head or less
    for d in sys.argv[1:]:
        try: t = line(d)
        except (ValueError, IndexError, KeyError, OSError) as e: t = '读不出来（%s）' % e
        s = os.path.abspath(d).split(os.sep); print('      %s：%s' % ('/'.join(s[-2:]) if '6_strain' in s else s[-1], t))
