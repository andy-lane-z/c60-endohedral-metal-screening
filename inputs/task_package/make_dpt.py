#!/usr/bin/env python3
"""Strain series for deformation potentials (relaxation times of level-1 transport), made from finished filling tasks.
    python3 make_dpt.py FOLDER [FOLDER ...]     for example ../C60_next_tasks_2026-12-26/09_fill_Sr_qTP2_50pct
    python3 make_dpt.py --force FOLDER          also when the network has no gap
Writes one new task folder per finished task next to this script.  A network without a gap is skipped.
Five points: no strain and +-1 % along x and y; per point 1_relax (ions, fixed cell) and 2_static, with the settings of the
finished task.  In the six series calculated so far these five points give the acoustic scattering rate of all nine
(+-0.5 % and +-1 %) within 10 %.  Standard library only, Python 3.6 or newer.
"""
import io, os, re, sys
from cage_weights import opened

HERE = os.path.dirname(os.path.abspath(__file__))
POINTS = [('eps_0', None, 0.), ('x_m1.0pct', 0, -.01), ('x_p1.0pct', 0, .01), ('y_m1.0pct', 1, -.01), ('y_p1.0pct', 1, .01)]
NUMBER = {'09': 25, '10': 26, '19': 27, '11': 28, '12': 29, '13': 30, '14': 31, '15': 32, '16': 33, '17': 34, '18': 35}
MIN_GAP = 0.2                  # eV, HSE06
SLURM = r"""#!/bin/bash
#SBATCH -J dpt_%(name)s
#SBATCH -N 2
#SBATCH --ntasks-per-node=32
#SBATCH --cpus-per-task=1
#SBATCH --mem=120G
#SBATCH --time=4-00:00:00
#SBATCH -p hfacexclu08
#SBATCH --exclude=node909
#SBATCH -o %%j.out
#SBATCH -e %%j.err
# five strain points one after the other; finished steps are skipped, so a stopped job is simply submitted again
set -uo pipefail
cd "$SLURM_SUBMIT_DIR"; date; scontrol show hostnames "$SLURM_JOB_NODELIST"
module purge
module load compiler/intel/2021.3.0
module load mpi/intelmpi/2021.3.0
export MKL_DEBUG_CPU_TYPE=5 MKL_CBWR=AVX2
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
VASP=/public/home/xinyuez2025/vasp6.4.3/vasp.6.4.3/bin/vasp_std
[ -s POTCAR ] || { echo "POTCAR missing: build it from POTCAR_SPEC in this folder"; exit 1; }
ended() { grep -aq "General timing" "$1/OUTCAR" 2>/dev/null; }
relaxed() { ended "$1" && grep -aq "reached required accuracy" "$1/OUTCAR"; }
scf_ok() { ended "$1" && grep -aq "aborting loop because EDIFF is reached" "$1/OUTCAR"; }
ionic() { grep -c "F=" "$1/OSZICAR" 2>/dev/null; }
blown_up() {   # past electronic step 25 with an energy far outside the physical range (%(e0).0f eV expected)
  awk -v e0=%(e0).0f '$1 ~ /:$/ && $2 ~ /^[0-9]+$/ {n = $2; e = $3} END {exit !(n > 25 && (e > 0 || e < 3 * e0))}' "$1/OSZICAR" 2>/dev/null; }
run() {        # one VASP run in folder $1; returns 2 when the electronic steps diverged and VASP was asked to stop (STOPCAR)
  rm -f "$1/OSZICAR" "$1/OUTCAR" "$1/STOPCAR"
  ( cd "$1" && cp "$SLURM_SUBMIT_DIR/POTCAR" . && exec mpirun -np "$SLURM_NTASKS" $VASP > vasp.log 2>&1 ) & local pid=$! bad=0
  while kill -0 $pid 2>/dev/null; do
    sleep "${POLL:-30}"
    if [ $bad = 0 ] && blown_up "$1"; then bad=2; echo "LABORT = .TRUE." > "$1/STOPCAR"; echo "$1: electronic steps diverge, stopping VASP"; fi
  done
  wait $pid; rm -f "$1/POTCAR" "$1/STOPCAR"; return $bad; }
relax() {      # at most 4 runs, each from the last structure of the run before
  local R=$1 try k rc steps
  for try in 1 2 3 4; do
    relaxed $R && return 0
    if [ -s $R/OUTCAR ]; then
      k=$(ls -d $R/run_* 2>/dev/null | wc -l); mkdir $R/run_$((k + 1)); steps=$(ionic $R)
      for f in OUTCAR OSZICAR vasp.log POSCAR; do [ -e $R/$f ] && mv $R/$f $R/run_$((k + 1))/; done
      if [ "${steps:-0}" -gt 0 ] && [ -s $R/CONTCAR ]; then cp $R/CONTCAR $R/POSCAR; else cp $R/run_$((k + 1))/POSCAR $R/POSCAR; fi
    fi
    echo "$R, run $try: start $(date '+%%F %%T')"; run $R; rc=$?
    relaxed $R && return 0
    [ $rc = 2 ] && return 1
    steps=$(ionic $R); [ "${steps:-0}" -gt 0 ] || { echo "$R: not even one ionic step finished, see vasp.log"; return 1; }
  done
  return 1; }
bad=0
for e in %(points)s; do
  R=$e/1_relax; S=$e/2_static
  if ! relax $R; then
    echo "$e: relaxation not converged"; bad=1
    [ $e = eps_0 ] && { echo "stop, send the results"; exit 1; }       # the strained cells would fail in the same way
    continue
  fi
  if ! scf_ok $S; then cp $R/CONTCAR $S/POSCAR; echo "$S: start $(date '+%%F %%T')"; run $S; rm -f $S/LOCPOT; fi
  if scf_ok $S; then echo "$e ok: $(grep -a 'vacuum level on the upper' $S/OUTCAR | tail -1)"; else echo "$e: static step not converged"; bad=1; fi
done
date; [ $bad = 0 ] && echo "all points finished"; exit $bad
"""


def text(folder, name):
    f = opened(folder, name)
    if f is None: return ''
    with f: return f.read()


def write(path, content):
    if not os.path.isdir(os.path.dirname(path)): os.makedirs(os.path.dirname(path))
    with io.open(path, 'w', encoding='utf-8', newline='\n') as f: f.write(content)


def incar(old, name, **new):
    """INCAR text with some tags changed; None removes a tag"""
    new = dict(new, SYSTEM=name); out = []
    for line in old.split('\n'):
        tag = line.split('=')[0].strip()
        if '=' in line and tag in new:
            value = new.pop(tag)
            if value is not None: out.append('%s = %s' % (tag, value))
        elif line.strip(): out.append(line)
    return '\n'.join(out + ['%s = %s' % kv for kv in sorted(new.items()) if kv[1] is not None]) + '\n'


def mesh(folder): return tuple(int(x) for x in text(folder, 'KPOINTS').split('\n')[3].split()[:2])


def series(top, name, structure, relax, static, kr, ks, e0, spec):
    """write the five strain points; structure = text of a relaxed POSCAR or CONTCAR, relax and static = INCAR texts"""
    L = structure.split('\n'); s = float(L[1].split()[0]); lat = [[s * float(x) for x in l.split()[:3]] for l in L[2:5]]
    n = sum(int(x) for x in L[6].split()); assert L[7].strip()[:1] in ('D', 'd'), 'direct coordinates expected'
    F = [[float(x) for x in l.split()[:3]] for l in L[8:8 + n]]
    for tag, axis, e in POINTS:              # Cartesian strain: right for the rotated cell of qTP2 50 % as well
        cell = [[v * (1 + e) if j == axis else v for j, v in enumerate(row)] for row in lat]
        pos = ['%s strain %s' % (name, tag), '1.0'] + ['  %18.12f %18.12f %18.12f' % tuple(v) for v in cell] + L[5:7] + ['Direct']
        pos = '\n'.join(pos + ['  %.12f  %.12f  %.12f' % tuple(r) for r in F]) + '\n'
        for step, tags, k in (('1_relax', relax, kr), ('2_static', static, ks)):
            d = '%s/%s/%s/' % (top, tag, step); write(d + 'POSCAR', pos); write(d + 'INCAR', incar(tags, '%s_%s_%s' % (name, tag, step)))
            write(d + 'KPOINTS', 'Gamma-centred\n0\nGamma\n%d %d 1\n0 0 0\n' % k)
    write(top + '/POTCAR_SPEC', spec); write(top + '/steps.txt', ''.join('%s/1_relax\n%s/2_static\n' % (p[0], p[0]) for p in POINTS))
    write(top + '/run.slurm', SLURM % dict(name=name, e0=e0, points=' '.join(p[0] for p in POINTS)))


# ------------------------------------------------------------------ finished filling tasks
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


def static_mesh(dense, scf, K):
    """smallest part of the dense mesh, not coarser than the SCF mesh, that contains both band edges"""
    edges = [max(K, key=lambda r: r[1])[0], min(K, key=lambda r: r[2])[0]]
    fits = lambda m: all(abs(q[a] * m[a] - round(q[a] * m[a])) < 1e-3 for q in edges for a in (0, 1))
    c = [(i, j) for i in range(scf[0], dense[0] + 1) for j in range(scf[1], dense[1] + 1) if dense[0] % i == 0 and dense[1] % j == 0]
    return min([m for m in c if fits(m)] or [dense], key=lambda m: m[0] * m[1])


def ended(folder, phrase):
    t = text(folder, 'OUTCAR'); return 'General timing' in t and phrase in t


def follow_up(folder, force):
    m = re.match(r'(\d\d)_fill_([A-Z][a-z]?)_(qHP|qTP2)_(\d+)pct$', os.path.basename(folder))
    if not m or m.group(1) not in NUMBER: return '名字不是 09–19 的填充任务，跳过'
    if not os.path.isdir(folder): return '没有这个文件夹'
    steps = sorted(d for d in os.listdir(folder) if os.path.isdir(os.path.join(folder, d)))
    find = lambda word: next((os.path.join(folder, d) for d in steps if word in d), None)
    relax, scf, dense, hse = (find(w) for w in ('1_relax', '2_scf', 'dense', 'hse'))
    if not ended(relax, 'reached required accuracy') or not ended(scf, 'EDIFF is reached') or not ended(dense, 'EDIFF is reached'):
        return '弛豫、SCF 或密网格还没有算完，跳过'
    K = levels(dense); g = gap(K); est = None; note = 'PBE 带隙 %.3f eV' % g
    if hse:
        if not ended(hse, 'EDIFF is reached'): return note + '；HSE06 还没有算完，跳过'
        H = levels(hse); P = [next((r for r in K if same_k(h[0], r[0])), None) for h in H]
        if None in P: return note + '；HSE06 的 k 点不在密网格里，请把结果发回来'
        est = g + gap(H) - gap(P); note += '，HSE06 约 %.2f eV' % est
    if not force and (est < MIN_GAP if hse else g < 0):
        return note + ('，小于 %.1f eV，不算形变势' % MIN_GAP if hse else '，没有带隙，不算形变势')
    name = '%s_%s_%spct' % m.groups()[1:]; new = '%02d_DPT_%s%s_%s' % (NUMBER[m.group(1)], m.group(2), m.group(4), m.group(3)); top = os.path.join(HERE, new)
    if os.path.exists(top): return note + '；%s 已经有了，不覆盖' % new
    fixed = dict(EDIFF='1E-6', ISMEAR='0', SIGMA='0.02', LCHARG='.FALSE.', LWAVE='.FALSE.', LORBIT=None, LATTICE_CONSTRAINTS=None)
    r = incar(text(relax, 'INCAR'), name, IBRION='2', POTIM='0.3', ISIF='2', NSW='200', EDIFFG='-0.01', **fixed)
    s = incar(text(scf, 'INCAR'), name, IBRION='-1', NSW='0', LVHAR='.TRUE.', **fixed)
    e0 = float(re.findall(r'energy\(sigma->0\) = +(-?\d+\.\d+)', text(scf, 'OUTCAR'))[-1])
    ks = static_mesh(mesh(dense), mesh(scf), K)
    series(top, name, text(relax, 'CONTCAR'), r, s, mesh(relax), ks, e0, text(folder, 'POTCAR_SPEC'))
    return note + '；已生成 %s（5 个应变点，静态网格 %d×%d）' % ((new,) + ks)


if __name__ == '__main__':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', line_buffering=True)
    todo = [a.rstrip('/') for a in sys.argv[1:] if a != '--force']
    if not todo: print('用法：python3 make_dpt.py 算完的填充任务文件夹 [更多文件夹]'); sys.exit(1)
    before = set(os.listdir(HERE))
    for d in todo: print('%s：%s' % (os.path.basename(d), follow_up(d, '--force' in sys.argv)))
    new = sorted(n[:2] for n in set(os.listdir(HERE)) - before if '_DPT_' in n)
    if new: print('接着：1) POTDIR=/你的路径/potpaw_PBE bash 1_prepare.sh    2) bash 2_submit.sh ' + ' '.join(new))
