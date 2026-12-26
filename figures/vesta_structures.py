#!/usr/bin/env python3
"""Structure pictures of the paper, drawn by VESTA 3 (K. Momma, F. Izumi, J. Appl. Crystallogr. 2011, 44, 1272-1276).

    python3 figures/vesta_structures.py files                   write figures/paper/vesta/<name>.vesta from the relaxed POSCAR files
    python3 figures/vesta_structures.py render [name ...]       let VESTA export figures/paper/vesta/<name>.png (needs $VESTA_DIR)

The .vesta files open in VESTA on any computer; File > Export Raster Image gives the same picture.  $VESTA_DIR is the folder of
the program (Linux, https://jp-minerals.org/vesta/); on a computer without a screen the script starts a virtual one with xvfb-run.
A picture shows whole cages: the relaxed cell is repeated by its own lattice vectors, no atom is moved.
"""
import functools, os, subprocess, sys, tempfile, time
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); C = f'{os.path.dirname(HERE)}/calculations'; OUT = f'{HERE}/paper/vesta'
T1 = f'{C}/round4_2026-12-14/calculations/transport_stage1'; R7 = f'{C}/round7_2026-12-25/calculations/electronic'; R5 = f'{C}/round5_2026-12-18/calculations/filling_50pct'
COLOUR = {'Na': '#239b76', 'Cs': '#239b76', 'Ca': '#d4691f', 'Sr': '#2f78bd', 'Ba': '#a3336b'}; CAGE, LINK = '#5c656e', '#12406f'
rgb = lambda c: [int(c[i:i + 2], 16) for i in (1, 3, 5)]


def read(p):
    L = open(p).read().split('\n'); lat = np.array([[float(x) for x in l.split()] for l in L[2:5]]) * float(L[1]); el, n = L[5].split(), [int(x) for x in L[6].split()]; i = 8 if L[7].strip()[0] in 'Dd' else 9
    F = np.array([[float(x) for x in l.split()[:3]] for l in L[i:i + sum(n)]]); return lat, F[:n[0]], F[n[0]:], el[1] if len(el) > 1 else None


@functools.lru_cache(None)
def cages(p):
    """whole cages of the home cell: [(centre, {atom: xyz})], the atoms with a bond to another cage, metal positions next to their cage"""
    lat, F, M, el = read(p); T = np.array([[i, j, 0] for i in (-1, 0, 1) for j in (-1, 0, 1)]); nb = [[] for _ in F]
    for t in T:
        r = np.linalg.norm((F[None] + t - F[:, None]) @ lat, axis=2)
        for i, j in zip(*np.where((r > .1) & (r < 1.85))): nb[i].append((j, tuple(t)))
    assert {len(x) for x in nb} == {3, 4}; sp3 = [len(x) == 4 for x in nb]; at = {}; out = []
    for s in range(len(F)):                                     # walk over bonds that are not sp3-sp3: stays on one cage
        if s in at: continue
        at[s] = np.zeros(3); todo = [s]; mem = [s]
        while todo:
            i = todo.pop()
            for j, t in nb[i]:
                if j not in at and not (sp3[i] and sp3[j]): at[j] = at[i] + t; todo.append(j); mem.append(j)
        assert len(mem) == 60; X = {i: (F[i] + at[i]) @ lat for i in mem}; out.append((np.mean(list(X.values()), 0), X))
    inv = np.linalg.inv(lat); near = lambda m: min((np.linalg.norm(m - np.round((m - c) @ inv * [1, 1, 0]) @ lat - c), k, m - np.round((m - c) @ inv * [1, 1, 0]) @ lat) for k, (c, _) in enumerate(out))
    return lat, out, sp3, {k: (m, d) for d, k, m in map(near, M @ lat)}, el


# name: (structure, columns and rows of cages in the picture, tilt of the sheet in degrees, scale of the exported picture)
S7 = f'{os.path.dirname(HERE)}/inputs/transport_stage7_filling_inputs'; I = lambda n: f'{S7}/{n}/1_relax/POSCAR'
STRUCTURES = {
    'qHP_Ba100': (f'{T1}/Ba_qHP/1_scf/POSCAR', 4, 4, 42, 6), 'qTP2_Sr100': (f'{R7}/A_qTP2_Sr_full_filling/1_scf/POSCAR', 4, 4, 42, 6),
    'qHP_Na100': (f'{T1}/Na_qHP/1_scf/POSCAR', 3, 4, 42, 6), 'qHP_Ca50': (f'{R5}/Ca_qHP_50pct/2_scf/POSCAR', 3, 4, 42, 6)}
# arrangements for the Supporting Information; 25 and 75 % (both networks) and 50 % of qTP2 are the starting structures of calculations that still run
STRUCTURES |= {f'pattern_{n}_{q}': (p, 4, 4, 42, 3) for n, q, p in (('qHP', 25, I('Ca_qHP_25pct')), ('qHP', 50, f'{R5}/Ca_qHP_50pct/2_scf/POSCAR'), ('qHP', 75, I('Ca_qHP_75pct')), ('qHP', 100, f'{T1}/Ca_qHP/1_scf/POSCAR'),
                                                                  ('qTP2', 25, I('Ca_qTP2_25pct')), ('qTP2', 50, I('Ca_qTP2_50pct')), ('qTP2', 75, I('Ca_qTP2_75pct')), ('qTP2', 100, f'{R7}/A_qTP2_Ca_full_filling/1_scf/POSCAR'))}


def patch(name):
    """atoms of a patch of whole cages: (label, element, xyz, colour, radius)"""
    p, nx, ny, *_ = STRUCTURES[name]; lat, cg, sp3, metal, el = cages(p); hex_ = 'qHP' in name; c0 = min((c for c, _ in cg), key=lambda c: (round(c[1], 1), c[0])); at = []
    P = np.array([c + np.array([i, j, 0]) @ lat - c0 for c, _ in cg for i in (-1, 0, 1) for j in (-1, 0, 1)]); a, rows = (min(v for v in np.abs(P[:, k]) if v > 6) for k in (0, 1)) if not hex_ else (min(v for v, y in np.abs(P[:, :2]) if v > 6 and y < 1), min(v for v in np.abs(P[:, 1]) if v > 6))
    for i in range(-nx - 1, nx + 2):
        for j in range(-ny - 1, ny + 2):
            t = np.array([i, j, 0]) @ lat
            for k, (c, X) in enumerate(cg):
                q = c + t - c0; row = int(round(q[1] / rows)); col = int(round((q[0] - (row % 2) * (a / 2 if hex_ else 0)) / a))
                if not (0 <= row < ny and 0 <= col < nx): continue
                kind = (col - row - row // 2) % 3 if hex_ else (col + row) % 2                      # neighbours of a cage never share its number
                at += [(f'{"L" if sp3[n] else "C"}{kind}', 'C', x + t, CAGE, 0.62, (col, row)) for n, x in X.items()]
                if k in metal: at.append((f'M{kind}', el, metal[k][0] + t, COLOUR[el], 3.0, (col, row)))
    E = [q for q in at if q[0][0] == 'L']; Y = np.array([q[2] for q in E]); d = np.linalg.norm(Y[:, None] - Y[None], axis=2)
    assert all((E[i][5] == E[j][5]) == (E[i][0] == E[j][0]) for i, j in zip(*np.where(d < 1.85)))              # so 'other number' means 'bond between two cages'
    return at


def vesta(name):
    at = patch(name); tilt = np.radians(STRUCTURES[name][3]); R = np.array([[1, 0, 0], [0, np.cos(tilt), np.sin(tilt)], [0, -np.sin(tilt), np.cos(tilt)]]); X = np.array([q[2] for q in at]); mid = (X.min(0) + X.max(0)) / 2; box = np.ptp(X, 0) + 8
    F = (X - mid) / box + 0.5; el = next((q[1] for q in at if q[1] != 'C'), None); num = sorted({q[0][1] for q in at})
    s = f'#VESTA_FORMAT_VERSION 3.5.4\n\n\nCRYSTAL\n\nTITLE\n{name}\n\nGROUP\n1 1 P 1\nSYMOP\n 0.000000  0.000000  0.000000  1  0  0   0  1  0   0  0  1   1\n -1.0 -1.0 -1.0  0 0 0  0 0 0  0 0 0\nTRANM 0\n 0.000000  0.000000  0.000000  1  0  0   0  1  0   0  0  1\n'
    s += 'LTRANSL\n -1\n 0.000000  0.000000  0.000000  0.000000  0.000000  0.000000\nLORIENT\n -1   0   0   0   0\n 1.000000  0.000000  0.000000  1.000000  0.000000  0.000000\n 0.000000  0.000000  1.000000  0.000000  0.000000  1.000000\n'
    s += 'LMATRIX\n 1.000000  0.000000  0.000000  0.000000\n 0.000000  1.000000  0.000000  0.000000\n 0.000000  0.000000  1.000000  0.000000\n 0.000000  0.000000  0.000000  1.000000\n 0.000000  0.000000  0.000000\n'
    s += 'CELLP\n %.6f %.6f %.6f 90.000000 90.000000 90.000000\n  0.000000   0.000000   0.000000   0.000000   0.000000   0.000000\nSTRUC\n' % tuple(box)
    for i, (q, f) in enumerate(zip(at, F)): s += f'{i + 1:4d} {q[1]:>2} {q[0]:>8}  1.0000 {f[0]:10.6f} {f[1]:10.6f} {f[2]:10.6f}    1a       1\n                            0.000000   0.000000   0.000000  0.00\n'
    s += '  0 0 0 0 0 0 0\nTHERI 0\n' + ''.join(f'{i + 1:4d} {q[0]:>8}  0.050000\n' for i, q in enumerate(at)) + '  0 0 0\nSHAPE\n  0       0       0       0   0.000000  0   192   192   192   192\nBOUND\n       0        1         0        1         0        1\n  0   0   0   0  0\nSBOND\n'
    rules = [(f'{a}{n}', f'{b}{n}', 0.15, CAGE) for n in num for a, b in ('CC', 'CL', 'LL')] + [(f'L{a}', f'L{b}', 0.34, LINK) for a in num for b in num if a < b]
    for k, (a, b, r, c) in enumerate(rules): s += f'  {k + 1} {a:>5} {b:>5}    0.00000    1.85000  0  1  0  1  0  {r:.3f}  2.000 ' + '%3d %3d %3d\n' % tuple(rgb(c))
    if el:                                                                                                       # the cage of a metal is its coordination polyhedron
        for a, b in [(n, c) for n in num for c in 'CL']: k += 1; s += f'  {k + 1} {"M" + a:>5} {b + a:>5}    0.00000    6.00000  0  1  1  1  1  0.000  0.000 ' + '%3d %3d %3d\n' % tuple(rgb(COLOUR[el]))
    s += '  0 0 0 0\nSITET\n' + ''.join('%4d %8s  %6.4f %3d %3d %3d %3d %3d %3d %3d  0\n' % (i + 1, q[0], q[4], *rgb(q[3]), *rgb(q[3]), 46) for i, q in enumerate(at)) + '  0 0 0 0 0 0\n'
    s += 'VECTR\n 0 0 0 0 0\nVECTT\n 0 0 0 0 0\nSPLAN\n  0   0   0   0\nLBLAT\n -1\nLBLSP\n -1\nDLATM\n -1\nDLBND\n -1\nDLPLY\n -1\nPLN2D\n  0   0   0   0\nATOMT\n' + '  1          C  0.6200 %3d %3d %3d %3d %3d %3d 46\n' % (*rgb(CAGE), *rgb(CAGE)) + ('  2         %2s  3.0000 %3d %3d %3d %3d %3d %3d 46\n' % (el, *rgb(COLOUR[el]), *rgb(COLOUR[el])) if el else '') + '  0 0 0 0 0 0\n'
    s += 'SCENE\n' + ''.join(' %f %f %f 0.000000\n' % tuple(r) for r in R) + ' 0.000000 0.000000 0.000000 1.000000\n  0.000   0.000\n  0.000\n  1.950\nHBOND 0 2\n\nSTYLE\nDISPF 37753794\nMODEL   2  1  0\nSURFS   0  1  1\nSECTS  32  1\nFORMS   0  1\nATOMS   0  0  1\nBONDS   1\nPOLYS   1\nVECTS 1.000000\n'
    s += 'FORMP\n  1  1.0   0   0   0\nATOMP\n 12  12   0  50  2.0   0\nBONDP\n  1  12  0.150  2.000 127 127 127\nPOLYP\n  46 0  1.000 180 180 180\nISURF\n  0   0   0   0\nTEX3P\n  1  0.00000E+00  1.00000E+00\nSECTP\n  1  0.00000E+00  1.00000E+00  0.00000E+00  0.00000E+00  0.00000E+00  0.00000E+00\n'
    s += 'CONTR\n 0.1 -1 1 1 10 -1 2 5\n 2 1 2 1\n   0   0   0\n   0   0   0\n   0   0   0\n   0   0   0\nHKLPP\n 192 1  1.000 255   0 255\nUCOLP\n   0   0  1.000   0   0   0\nCOMPS 0\nLABEL 0    12  1.000 0\nPROJT 0  0.962\nBKGRC\n 255 255 255\nDPTHQ 1 -0.5000  3.5000\n'
    return s


def render(name):
    """run VESTA once and stop it when the picture is complete (it does not close itself on a virtual screen)"""
    scale = STRUCTURES[name][4]; exe = os.environ['VESTA_DIR']; png = f'{OUT}/{name}.png'; tmp = tempfile.mkdtemp(); shot = f'{tmp}/shot.png'; env = os.environ | dict(LD_LIBRARY_PATH=exe, HOME=tmp, LIBGL_ALWAYS_SOFTWARE='1'); x = [] if os.environ.get('DISPLAY') else ['xvfb-run', '-a', '-s', '-screen 0 1600x1200x24 +extension GLX']
    P = subprocess.Popen(x + [f'{exe}/VESTA-gui', '-open', f'{OUT}/{name}.vesta', '-export_img', f'scale={scale}', shot, '-close'], cwd=exe, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True); last = -1
    for _ in range(240):
        time.sleep(0.5); n = os.path.getsize(shot) if os.path.exists(shot) else 0
        if n > 1000 and n == last or P.poll() is not None: break
        last = n
    subprocess.run(['pkill', '-g', str(os.getpgid(P.pid))]) if P.poll() is None else None; P.wait()
    from PIL import Image; import numpy as np
    im = Image.open(shot).convert('RGB'); a = np.asarray(im) < 250; ys, xs = np.where(a.any(2)); m = 12; im = im.crop((max(xs.min() - m, 0), max(ys.min() - m, 0), xs.max() + m, ys.max() + m)); im.thumbnail((2000, 2000), Image.LANCZOS); im.save(png, optimize=True); print(png, Image.open(png).size)


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True); todo = sys.argv[2:] or list(STRUCTURES)
    for n in todo:
        if sys.argv[1] == 'files': t = vesta(n); open(f'{OUT}/{n}.vesta', 'w').write(t); print(f'{OUT}/{n}.vesta', len(patch(n)), 'atoms')
        else: render(n)
