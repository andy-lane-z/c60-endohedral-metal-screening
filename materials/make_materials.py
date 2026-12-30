#!/usr/bin/env python3
"""One page for all materials: what is calculated, the result, the folder with the raw files, or the task that is still missing.
    python3 materials/make_materials.py        (a few seconds; run data/make_tables.py first; report/update.sh runs both)

Writes README.md, sources.csv (every step of every structure with its folder and files) and structures/*.vasp (relaxed
structures under uniform names, checked: closed cages, 94 C-C bonds per cage, metal inside).  Do not edit these by hand.
"""
import csv, os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.dont_write_bytecode = True; sys.path.insert(0, f'{ROOT}/data')
import make_tables as M                                                                   # noqa: E402

T = lambda n: M.rows(f'{ROOT}/data/{n}.csv'); f = M.num; key = lambda r: (r['network'], r['metal'], int(r['filling_pct']))
STEP = {'1_relax': '弛豫', '2_scf': '自洽', 'bands': '能带路径', '3_dense': '密网格', '4_vibration': '金属振动', '5_hse_gap': 'HSE06', '6_strain': '应变系列'}
NEEDED = {'1_relax': 'INCAR KPOINTS POSCAR CONTCAR OSZICAR OUTCAR', '6_strain': 'INCAR KPOINTS POSCAR CONTCAR OUTCAR'}; ALL = 'INCAR KPOINTS POSCAR CONTCAR OSZICAR OUTCAR EIGENVAL'
ELSEWHERE = {'calculations/round6_2026-12-21/calculations/adp_strain/Ca_qHP/y_p1.0pct': 'calculations/round7_2026-12-25/calculations/stage4/Ca_qHP_adp_strain_y_p1.0pct_static'}    # point that had to be repeated in the next round
RELEASE = 'https://github.com/andy-lane-z/c60-endohedral-metal-screening/releases/tag/round3b-2026-12-04'
name = lambda k: ('空 ' + k[0] if k[1] == 'none' else f'{k[1]}@{k[0]}' + ('' if k[2] == 100 else f' {k[2]}%')); file = lambda k: f'empty_{k[0]}' if k[1] == 'none' else f'{k[1]}_{k[0]}_{k[2]}pct'
link = lambda t, d: f'[{t}](../{d})'; span = lambda a, b, d: M.np.format_float_positional(round(f(a), d), trim='-') if round(f(a), d) == round(f(b), d) else f'{round(f(a), d):.{d}f}–{round(f(b), d):.{d}f}'


def write_structure(k, folder):
    """relaxed structure, uniform format; the checks of every round once more"""
    L = open(f'{ROOT}/{folder}/CONTCAR').read().split('\n'); lat = np.array([[float(x) for x in l.split()] for l in L[2:5]]) * float(L[1]); el, n = L[5].split(), [int(x) for x in L[6].split()]
    i = 8 if L[7].strip()[0] in 'Dd' else 9; assert L[i - 1].strip()[0] in 'Dd' and el[0] == 'C', folder; F = np.array([[float(x) for x in l.split()[:3]] for l in L[i:i + sum(n)]]) % 1
    d = F[:, None] - F[None]; r = np.linalg.norm((d - np.round(d)) @ lat, axis=2); c = r[:n[0], :n[0]]; cages = n[0] // 60
    assert ((c > .1) & (c < 1.8)).sum() == 2 * 94 * cages and c[c > .1].min() > 1.33, folder; assert (n[1:] or [0])[0] == round(cages * k[2] / 100), folder
    if n[1:]: near = r[n[0]:, :n[0]].min(1); assert 2.1 < near.min() and near.max() < 3.7, (folder, near)
    with open(f'{HERE}/structures/{file(k)}.vasp', 'w') as fh:
        fh.write(f'{file(k)}, relaxed (PBE+D3): {folder}\n1.0\n' + ''.join('  %16.10f %16.10f %16.10f\n' % tuple(v) for v in lat) + '  ' + '  '.join(el) + '\n  ' + '  '.join(map(str, n)) + '\nDirect\n' + ''.join('  %.10f  %.10f  %.10f\n' % tuple(x) for x in F))


def files(folder):
    """raw files in a folder; of a strain series only what every point has"""
    names = lambda d: {x[:-3] if x.endswith('.gz') else x for x in os.listdir(d)}; p = f'{ROOT}/{folder}'; pts = [ELSEWHERE.get(f'{folder}/{x}', f'{folder}/{x}/2_static') for x in sorted(os.listdir(p)) if os.path.isdir(f'{p}/{x}/2_static')]; pts = [f'{ROOT}/{d}' for d in pts]
    return set.intersection(*(names(d) for d in pts)) if pts else names(p)


if __name__ == '__main__':
    S = M.relaxations(); V = M.vibrations(S); F = M.sources(S, V); N = {key(r): r for r in T('03_networks')}; os.makedirs(f'{HERE}/structures', exist_ok=True)
    TASK = {int(r['task']): r for r in T('13_pending_tasks')}; MET = {}; TR = {}
    for r in T('15_metallic_networks'):
        if r['T_K'] == '300': MET.setdefault(key(r), []).append(f(r['PF_uW_cmK2']))
    for r in T('07_transport'):
        if r['T_K'] == '300': TR.setdefault((key(r), r['relaxation_time'] == 'DPT'), {}).setdefault(r['hse_correction'], []).append((f(r['PF_uW_cmK2']), {'electrons': '电子', 'holes': '空穴'}[r['carrier']] + ' ' + r['direction']))
    def best(k, dpt):
        """highest power factor for each of the two ways of adding the HSE06 gap; the two can have different carriers or directions"""
        t = TR.get((k, dpt))
        if not t: return ''
        v = sorted(max(x) for x in t.values()); return ' 或 '.join(dict.fromkeys(x[1] for x in v)).replace('电子 y 或 电子 x', '电子 y 或 x') + '，' + span(v[0][0], v[-1][0], 0)
    # ---- structures and sources
    rows = []
    for k, st in F.items():
        if '1_relax' in st: write_structure(k, st['1_relax'])
        for s, d in st.items():
            have = files(d); miss = [x for x in NEEDED.get(s, ALL).split() if x not in have]
            assert not miss or (d.startswith('calculations/' + M.R3B) and miss == ['OUTCAR']), (d, miss)
            rows.append(dict(network=k[0], metal=k[1], filling_pct=k[2], step=s, folder=d, files=' '.join(x for x in ALL.split() if x in have), in_release_only=' '.join(miss), note='; '.join(f'point {a.rsplit("/", 1)[1]}: {b}' for a, b in ELSEWHERE.items() if a.startswith(d + '/'))))
    with open(f'{HERE}/sources.csv', 'w', newline='') as fh: w = csv.DictWriter(fh, fieldnames=list(rows[0]), lineterminator='\n'); w.writeheader(); w.writerows(rows)
    # ---- table of the networks
    def cell(k, step, value):
        v = N[k]['step_' + {'1_relax': 'relaxation', '4_vibration': 'vibrations', '3_dense': 'bands', '5_hse_gap': 'HSE06', '6_strain': 'strain'}[step]]
        if v == 'done': return link(value, F[k][step])
        if v.startswith('task'): n = int(v.split()[1]); return link(f'任务 {n:02d}', TASK[n]['inputs'])
        return {'no metal': '', 'not needed: no gap': '—', 'from neighbouring fillings': '用邻近值'}[v]
    def line(k):
        r = N[k]; metal = r['step_strain'] == 'not needed: no gap'; vib = f(r['lowest_metal_mode_THz']); fix = '，'.join(['还是金属时 ' + span(min(MET[k]), max(MET[k]), 1)] if k in MET else [])
        extra = [t for t in TASK if key(TASK[t]) == k and (t in (6, 7) or 'spin state, HSE06' == TASK[t]['calculation'])]
        return [f'**{name(k)}**', f'[结构](structures/{file(k)}.vasp)' if '1_relax' in F[k] else '', '参考' if k[1] == 'none' and r['step_relaxation'] == 'done' else cell(k, '1_relax', '%.2f' % f(r['binding_eV']) if r['binding_eV'] else ''),
                cell(k, '4_vibration', '%.0f' % (33.35641 * vib) if vib else ''), cell(k, '3_dense', '%.3f' % f(r['gap_PBE_eV']) if r['gap_PBE_eV'] and not metal else '金属'), cell(k, '5_hse_gap', '%.2f' % f(r['gap_HSE06_eV']) if r['gap_HSE06_eV'] else ''),
                best(k, False) or (span(min(MET[k]), max(MET[k]), 1) if k in MET else ''), cell(k, '6_strain', best(k, True)), '、'.join(link(f'{t:02d}', TASK[t]['inputs']) for t in extra)]
    head = ['结构', '弛豫后的结构', '结合能 (eV)', '金属最低振动 (cm⁻¹)', 'PBE 带隙 (eV)', 'HSE06 带隙 (eV)', '功率因子，10 fs', '功率因子，形变势', '以后再算']
    table = lambda h, R: '| ' + ' | '.join(h) + ' |\n|' + '---|' * len(h) + '\n' + ''.join('| ' + ' | '.join(r) + ' |\n' for r in R); whole = [k for k in N if N[k]['status'] == 'complete']; some = [k for k in N if N[k]['status'] == 'partly calculated']
    # ---- table of the 30 metals
    low = {(o['metal'], {'isolated C60': 'C60'}.get(o['host'], o['host'])): o for o in S if o['lowest'] == 'yes' and o['filling_pct'] in (None, 100)}; IDX = T('../calculations/CALCULATION_INDEX'); B = T('01_binding_energies')
    def value(b, h):
        m = b['metal']
        if b[f'binding_{h}_eV']: return link('%+.2f' % f(b[f'binding_{h}_eV']), low[m, h]['folder'])
        t = [n for n, x in TASK.items() if x['metal'] == m and x['network'] == h]; n = sum(r['metal'] == m and r['host'] == {'C60': 'isolated'}.get(h, h) and r['task'] == 'structure relaxation' and r['status'] != 'ok' and r['stage'] == M.R3B for r in IDX)
        return link(f'任务 {t[0]}', TASK[t[0]]['inputs']) if t else f'{n} 次没收敛' if n else '没有算'
    def basis(b):
        if b['binding_qHP_eV']: return '算出来的' if b['stays'] == 'yes' or b['binding_qTP2_eV'] else '算出来的（qHP）'
        lo, hi = f(b['estimate_qHP_low_eV']), f(b['estimate_qHP_high_eV']); return f'qHP 估计 {lo:+.1f} 到 {hi:+.1f} eV，' + ('为正，不用算' if b['stays'] == 'no' else '**可能留得住，要算**' if hi < 0 else '**正负说不准，要算**')
    say = {'yes': '**留得住**', 'no': '留不住', 'undecided': '**未定**'}
    metals = [[b['metal'], say[b['stays']], value(b, 'C60'), value(b, 'qHP'), value(b, 'qTP2'), basis(b)] for b in B]; count = lambda s: sum(b['stays'] == s for b in B); und = '、'.join(b['metal'] for b in B if b['stays'] == 'undecided')
    text = f'''# 每种材料算到哪一步，原始文件在哪

- 表里的数字就是结果，**点数字打开它的原始文件夹**（INCAR、KPOINTS、POSCAR、CONTCAR、OSZICAR、OUTCAR、EIGENVAL）。
- **任务 NN** = 还没有算，点开是输入文件夹。— = 不用算（没有带隙的网络不需要 HSE06 和形变势）。
- 弛豫后的结构统一命名，放在 [`structures/`](structures/)，可用 VESTA 打开。
- 本页由 `make_materials.py` 生成，新结果进仓库后重新运行 `bash report/update.sh`。

## 1 网络结构

要比较的结构共 {len(N)} 个：**{len(whole)} 个全部算完，{len(some)} 个算了一部分，{len(N) - len(whole) - len(some)} 个还没有算**。结合能为负 = 金属留在笼里。
功率因子单位 μW cm⁻¹ K⁻²，300 K，取最好的载流子和方向，范围来自两种 HSE06 带隙修正；没有带隙的网络按填充后的电子数。各列的完整数值见 [`../data/`](../data/README.md)。

### qHP

{table(head, [line(k) for k in N if k[0] == 'qHP'])}
### qTP2

{table(head, [line(k) for k in N if k[0] == 'qTP2'])}
- 25%、75% 的晶胞有 241–243 个原子，算不动 HSE06，带隙用相邻填充率的 HSE06 修正。
- “以后再算”的 06、07 是 Ba@qHP 50% 的另外两种排列；20–22 检查 Na@qHP 每个笼固定一个电子时是不是绝缘体。它们不影响稳定性和 L1 的比较，不在现在的任务包里。
- Sc、Y 都已经算完：qHP 中都留得住（Sc −0.38、Y −0.70 eV，金属；Sc 振动 181–398 cm⁻¹，Y 119–274 cm⁻¹），qTP2 中都留不住（Sc +1.14、Y +0.82 eV）。30 种金属：10 种留得住、20 种留不住。
- Li@qTP2（+0.26 eV）、Sc@qTP2（+1.14 eV）和 Y@qTP2（+0.82 eV）的结合能为正，金属留不住，所以不列。
- 整个网络的声子（笼也动）还没有算过，选出结构后与晶格热导一起算。
- **Ba@qHP 50% 和 Ba@qTP2 的形变势只作参考：** Ba@qHP 50% 的两个带边都有很平的方向（Takagi 公式失效），电子沿 y 的 E1 只有 0.15 eV，拟合也差（R² 0.69），电子 x 的 171–354 只能当上限；Ba@qTP2 的 PBE 是金属（HSE06 0.14 eV），只有 0、±1% 三个点，空穴 y 的 633–1303 是粗略估计，不参与排名。

## 2 三十种金属的筛选

留得住 {count('yes')} 种，留不住 {count('no')} 种；**30 种金属全部判定完了**。结合能单位 eV/金属原子，每个笼都填。

{table(['金属', '结论', '孤立 C60', 'qHP', 'qTP2', '依据'], metals)}
- 没有 qHP 结果的金属，先估计再决定要不要算：方法和数值见 [`../calculations/polymerisation_rigid_band_2026-12-25/`](../calculations/polymerisation_rigid_band_2026-12-25/README.md)。估计值不是结果。
- 每种金属试过的全部自旋态、块体金属和空笼参考，见 [`../data/02_structures.csv`](../data/02_structures.csv)（最后一列是文件夹）。

## 3 文件

| 文件 | 内容 |
|---|---|
| [`sources.csv`](sources.csv) | 每个结构、每一步的原始文件夹和其中的文件，共 {len(rows)} 行，都检查过文件齐全 |
| [`structures/`](structures/) | {sum('1_relax' in v for v in F.values())} 个弛豫后的网络结构 |
| [`../calculations/CALCULATION_INDEX.csv`](../calculations/CALCULATION_INDEX.csv) | 全部 {len(IDX)} 个 VASP 计算，包括失败的 |
| [`../data/C60_data.xlsx`](../data/C60_data.xlsx) | 全部数值结果 |

- 不在仓库里的：POTCAR（版权）、WAVECAR 和 CHGCAR（太大）。第 3b 轮（3d 金属、Cs@qHP）弛豫的 OUTCAR 在 [GitHub Release]({RELEASE})。
'''
    open(f'{HERE}/README.md', 'w').write(text); print(len(N), 'structures:', len(whole), 'complete,', len(some), 'partly;', len(rows), 'folders;', len(os.listdir(f'{HERE}/structures')), 'structure files')
