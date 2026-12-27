#!/usr/bin/env python3
"""Strain series for the deformation potentials (relaxation times of level-1 transport).
    python3 strain.py TASK            for example 15_Ca_qHP_25pct; driver.sh calls it when the steps before are finished
Writes TASK/6_strain: no strain and +-1 % along x and y; for every point 1_relax (ions, fixed cell) and 2_static.
In the six series calculated with nine points (+-0.5 % and +-1 %) these five give the same best channel with a power factor
within 6 % at 300 K; all other channels are within 8 %, only the holes of Ba@qHP along y change by 11 %
(calculations/transport_dpt_2026-12-25/data/check_one_percent.csv).
A network without a gap gets 6_strain/SKIP instead.  Standard library only, Python 3.6 or newer.
"""
import io, os, re, sys
from cage_weights import opened

POINTS = [('eps_0', None, 0.), ('x_m1.0pct', 0, -.01), ('x_p1.0pct', 0, .01), ('y_m1.0pct', 1, -.01), ('y_p1.0pct', 1, .01)]
MIN_GAP = 0.05                 # eV, HSE06; a smaller gap has no band edges that could scatter separately
SHIFT = 0.17                   # eV, HSE06 minus PBE gap: 0.17 to 0.35 in the eight filled networks calculated so far
COMMON = """PREC = Accurate
ENCUT = 520
GGA = PE
IVDW = 12                 ! DFT-D3(BJ), same Hamiltonian as every earlier run
LASPH = .TRUE.
LREAL = .FALSE.
ADDGRID = .TRUE.
ISYM = 0
ISPIN = 1                 ! the filled networks relaxed to 0 uB
LDIPOL = .TRUE.
IDIPOL = 3
DIPOL = 0.5 0.5 0.5
KPAR = 1
NCORE = 8
"""
FINE = 'ALGO = Normal\nNELM = 300\nISMEAR = 0\nSIGMA = 0.02\nEDIFF = 1E-6\nLCHARG = .FALSE.\nLWAVE = .FALSE.\n'
RELAX = FINE + 'IBRION = 2\nPOTIM = 0.3\nISIF = 2                  ! ions relax in the fixed strained cell\nNSW = 200\nEDIFFG = -0.01\n'
STATIC = FINE + 'IBRION = -1\nNSW = 0\nLVHAR = .TRUE.            ! vacuum level: reference of the band edges\n'
kpoints = lambda k: 'Gamma-centred\n0\nGamma\n%d %d 1\n0 0 0\n' % tuple(k)


def text(folder, name):
    f = opened(folder, name)
    if f is None: return ''
    with f: return f.read()


def write(path, content):
    if not os.path.isdir(os.path.dirname(path)): os.makedirs(os.path.dirname(path))
    with io.open(path, 'w', encoding='utf-8', newline='\n') as f: f.write(content)


def series(top, name, structure, kr, ks):
    """the five points in folder top; structure = text of a relaxed POSCAR or CONTCAR, kr and ks = meshes of the two steps"""
    L = structure.split('\n'); s = float(L[1].split()[0]); lat = [[s * float(x) for x in l.split()[:3]] for l in L[2:5]]
    n = sum(int(x) for x in L[6].split())
    if L[7].strip()[:1] not in ('D', 'd'): raise ValueError('direct coordinates expected')
    F = [[float(x) for x in l.split()[:3]] for l in L[8:8 + n]]
    for tag, axis, e in POINTS:              # Cartesian strain: right for the rotated cell of qTP2 50 % as well
        cell = [[v * (1 + e) if j == axis else v for j, v in enumerate(row)] for row in lat]
        pos = ['%s strain %s' % (name, tag), '1.0'] + ['  %18.12f %18.12f %18.12f' % tuple(v) for v in cell] + L[5:7] + ['Direct']
        pos = '\n'.join(pos + ['  %.12f  %.12f  %.12f' % tuple(r) for r in F]) + '\n'
        for step, tags, k in (('1_relax', RELAX, kr), ('2_static', STATIC, ks)):
            d = '%s/%s/%s/' % (top, tag, step); write(d + 'POSCAR', pos); write(d + 'KPOINTS', kpoints(k))
            write(d + 'INCAR', 'SYSTEM = %s_%s_%s\n' % (name, tag, step) + COMMON + tags)
    write(top + '/points.txt', ''.join(p[0] + '\n' for p in POINTS))


def levels(folder):
    """[(k, highest filled level, lowest empty level)]; no spin polarisation"""
    L = text(folder, 'EIGENVAL').split('\n'); nel, nk, nb = [int(x) for x in L[5].split()[:3]]; n = nel // 2; i = 6; out = []
    for _ in range(nk):
        while not L[i].strip(): i += 1
        k = [float(x) for x in re.findall(r'-?\d+\.\d+(?:E[+-]\d+)?', L[i])[:2]]
        out.append((k, float(L[i + n].split()[1]), float(L[i + n + 1].split()[1]))); i += nb + 1
    return out


def gap(K): return min(c for _, _, c in K) - max(v for _, v, _ in K)
def same_k(a, b): return any(all(abs(x - s * y - round(x - s * y)) < 1e-4 for x, y in zip(a, b)) for s in (1, -1))
def mesh(folder): return tuple(int(x) for x in text(folder, 'KPOINTS').split('\n')[3].split()[:2])


def static_mesh(dense, scf, K):
    """smallest part of the dense mesh, not coarser than the SCF mesh, that contains both band edges"""
    edges = [max(K, key=lambda r: r[1])[0], min(K, key=lambda r: r[2])[0]]
    fits = lambda m: all(abs(q[a] * m[a] - round(q[a] * m[a])) < 1e-3 for q in edges for a in (0, 1))
    c = [(i, j) for i in range(scf[0], dense[0] + 1) for j in range(scf[1], dense[1] + 1) if dense[0] % i == 0 and dense[1] % j == 0]
    return min([m for m in c if fits(m)] or [dense], key=lambda m: m[0] * m[1])


def ended(folder, phrase):
    t = text(folder, 'OUTCAR'); return 'General timing' in t and phrase in t


def make(task):
    d = lambda s: os.path.join(task, s); top = d('6_strain'); name = re.sub(r'^\d\d_', '', os.path.basename(os.path.abspath(task)))
    if os.path.exists(top + '/points.txt'): return '应变点已经有了，不覆盖'
    if not ended(d('1_relax'), 'reached required accuracy') or not ended(d('3_dense'), 'EDIFF is reached'): return None
    K = levels(d('3_dense')); g = gap(K); note = 'PBE 带隙 %.3f eV' % g
    if ended(d('5_hse_gap'), 'EDIFF is reached'):
        H = levels(d('5_hse_gap')); P = [next((r for r in K if same_k(h[0], r[0])), None) for h in H]
        est = g + gap(H) - gap(P) if None not in P else gap(H); note += '，HSE06 约 %.2f eV' % est
    else: est = g + SHIFT; note += '，HSE06 估计不小于 %.2f eV' % est
    if est < MIN_GAP:
        write(top + '/SKIP', 'no gap (PBE %.3f eV, HSE06 about %.2f eV): no deformation potentials\n' % (g, est)); return note + '，没有带隙，不算形变势'
    ks = static_mesh(mesh(d('3_dense')), mesh(d('2_scf')), K)
    series(top, name, text(d('1_relax'), 'CONTCAR'), mesh(d('1_relax')), ks); return note + '；已生成 5 个应变点，静态网格 %d×%d' % ks


if __name__ == '__main__':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', line_buffering=True)
    if len(sys.argv) < 2: print('用法：python3 strain.py 任务文件夹 [更多]'); sys.exit(1)
    bad = 0
    for t in sys.argv[1:]:
        m = make(t.rstrip('/')); bad |= m is None; print('%s：%s' % (os.path.basename(os.path.abspath(t)), m or '弛豫或密网格还没有算完'))
    sys.exit(bad)
