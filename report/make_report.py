#!/usr/bin/env python3
"""Report on all calculations: conclusions, coverage, results with figures and tables, limits, missing data, files.

usage (from anywhere):  python3 data/make_tables.py && python3 figures/make_report_figures.py && python3 report/make_report.py    ->  report/project_report.html

Numbers in text and tables are read from data/*.csv and calculations/CALCULATION_INDEX.csv; the figures come from figures/paper and figures/report.
"""
import sys
from collections import Counter
from page import *
sys.path.insert(0, f'{ROOT}/data'); from make_tables import chinese                                                                                   # noqa: E402

D = lambda n: rows(f'{ROOT}/data/{n}.csv'); f = lambda x: float(x) if x not in ('', None) else None; key = lambda r: (r['network'], r['metal'], int(r['filling_pct']))
B = {r['metal']: r for r in D('01_binding_energies')}; N = {key(r): r for r in D('03_networks')}; G = {key(r): r for r in D('04_band_gaps')}; ARR = D('05_Ba50_arrangements'); E1 = {(*key(r), r['carrier'], r['direction']): r for r in D('06_deformation_potentials')}
OV = {key(r): r for r in D('10_empty_network_bands')}; LINK = {r['metal']: r for r in D('11_empty_network_linking')}; EC = D('12_empty_network_couplings'); PEND = D('13_pending_tasks'); IDX = rows(f'{C}/CALCULATION_INDEX.csv'); T, V = {}, {}
for r in D('07_transport'): T.setdefault((*key(r), r['relaxation_time'], int(r['T_K']), r['carrier'], r['direction']), {})[r['hse_correction']] = r
for r in D('09_metal_vibrations'): V.setdefault((r['network'], r['metal']), []).append(f(r['frequency_THz']))
FIX, DPT, el, ho, AE, ALK = 'fixed 10 fs', 'DPT', 'electrons', 'holes', ('Ca', 'Sr', 'Ba'), ('Li', 'Na', 'K', 'Rb', 'Cs'); STAY, REST, UNSURE = ([m for m in B if B[m]['stays'] == x] for x in ('yes', 'no', 'undecided'))
name = lambda n, m, q=100: (f'{n}，不填' if m == 'none' else f'{m}@{n}') + ('' if int(q) in (0, 100) else f'，{q}%')
bind = lambda m, h='qHP', d=2: num(f(B[m][f'binding_{h}_eV']), d) if B[m][f'binding_{h}_eV'] else '—'; best = lambda m: min(f(B[m][f'binding_{h}_eV']) for h in ('C60', 'qHP', 'qTP2') if B[m][f'binding_{h}_eV'])
gap = lambda n, m, q=100, d=2: num(f(G[n, m, q]['gap_HSE06_eV']), d); gaps = lambda n: '、'.join(gap(n, m) for m in AE)
to = lambda v, d=2: f'{num(max(v, key=abs), d)} 到 {num(min(v, key=abs), d)}'; plus = lambda v, d=2: f'+{num(min(v), d)} 到 +{num(max(v), d)}'
way = lambda n, m, q, c: N[n, m, q][f'{c}_direction']; both = lambda n, m, q, c, tau=DPT, K=300, d=None, k='PF_uW_cmK2': sorted(f(r[k]) for r in T[n, m, q, tau, K, c, d or way(n, m, q, c)].values())          # two treatments of the HSE06 gap
pf = lambda n, m, q, c, tau=DPT, **k: span(*both(n, m, q, c, tau, **k), 0 if tau == DPT else 1)
fill = lambda m: 0 if m == 'none' else 100; E = lambda n, m, c: f(E1[n, m, fill(m), c, way(n, m, fill(m), c)]['E1_effective_eV'])


def change(n, m, c, d=0):
    """best power factor with DPT, filled / empty, each along its own better direction"""
    a, b = (T[n, x, fill(x), DPT, 300, c, way(n, x, fill(x), c)] for x in (m, 'none')); return span(*sorted(f(a[h]['PF_uW_cmK2']) / f(b[h]['PF_uW_cmK2']) for h in a), d)


rms = lambda k, sel=lambda r: True: num((lambda v: (sum(x * x for x in v) / len(v)) ** 0.5)([f(r[k]) for r in EC if sel(r)])); PRE, OWN = 'error_eV', 'error_if_own_edges_eV'
over = lambda k, ks, d=0: span(min(f(OV[x][k]) for x in ks), max(f(OV[x][k]) for x in ks), d); W, S = 'rms_over_width_pct', 'rms_PBE_meV'; Q2 = [k for k in OV if k[0] == 'qTP2']; QA, QE = [('qHP', m, 100) for m in ('Na', 'Cs')], [('qHP', m, 100) for m in AE]
limit = lambda n, m, c: [both(n, m, 100, c)[i] * 0.03 - both(n, m, 100, c, k='kappa_e_W_mK')[i] for i in (0, 1)]                              # kappa_L at which ZT = 1 at 300 K
TAU = [f(r['tau_fs']) for k, v in T.items() if k[3] == DPT and k[4] == 300 for r in v.values()]; n_all, n_ok = len(IDX), sum(r['status'] == 'ok' for r in IDX); done = [k for k in N if k in G]; how = Counter(r['status'] for r in N.values()); part = [k for k in N if 0 < k[2] < 100]; novib = [k for k, r in N.items() if r['step_relaxation'] == 'done' and r['step_vibrations'].startswith('task')]
st = lambda c, t: f'<span class="st {c}">{t}</span>'; SURE, IF, OPEN = st('ok', '可靠'), lambda t: st('part', '有条件') + f'<br>{t}', lambda t='缺数据': st('no', '未定') + f'<br>{t}'
UL = lambda *x: '<ul>' + ''.join(f'<li>{t}</li>' for t in x) + '</ul>'; code = lambda t: f'<code>{t}</code>'; PFU = 'μW cm⁻¹ K⁻²'; KU = 'W m⁻¹ K⁻¹'

# ---------------------------------------------------------------- figures in the order of the report
FIG = ['metals', 'binding', 'position', 'electrons', 'bands', 'more_bands', 'filling', 'model', 'dos', 'patterns', 'fixed', 'strain', 'two_times', 'reversal', 'heat', 'zt']; no = lambda k: f'图 {FIG.index(k) + 1}'; USED = []


def fig(k, path, alt, cap):
    USED.append(k); d, n = path.rsplit('/', 1); return f'<figure>{img(f"{ROOT}/figures/{path}.png", alt)}<figcaption><b>{no(k)}</b>　{cap}<br>{code(f"figures/{path}.pdf")}，数据在 {code(f"figures/{d}/data/")}</figcaption></figure>'


def sfig(path, alt, cap):
    d, n = path.rsplit('/', 1); return f'<figure>{img(f"{ROOT}/figures/{path}.png", alt)}<figcaption><b>图 S9</b>　{cap}<br>{code(f"figures/{path}.pdf")}，数据在 {code(f"figures/{d}/data/")}</figcaption></figure>'


# ---------------------------------------------------------------- tables
strain_task = lambda k: [t for t in PEND if key(t) == k and 'strain' in t['calculation']]; guess = lambda m: f'{f(B[m]["estimate_qHP_low_eV"]):+.1f} 到 {f(B[m]["estimate_qHP_high_eV"]):+.1f}'.replace('-', '−')
STEP = {'step_relaxation': '弛豫', 'step_vibrations': '金属振动', 'step_bands': '能带', 'step_HSE06': 'HSE06 带隙', 'step_strain': '形变势'}; MET = D('15_metallic_networks'); met = lambda K, k='PF_uW_cmK2': [f(r[k]) for r in MET if int(r['T_K']) == K]


def coverage():
    say = {'done': '✓', 'no metal': '', 'not needed: no gap': '—', 'from neighbouring fillings': '用邻近值'}
    return table(['结构', NW('电子/笼'), *STEP.values()], [[NW(name(*k).replace('，', ' ')), num(f(r['electrons_per_cage']), 1), *(say[r[c]] if r[c] in say else TODO(chinese(r[c])) for c in STEP)] for k, r in N.items()], 't o')


def numbers(v):
    """08, 09, 28-31"""
    out = []
    for x in sorted(v): out = out[:-1] + [[*out[-1], x]] if out and out[-1][-1] == x - 1 else out + [[x]]
    return '、'.join('、'.join(f'{x:02d}' for x in r) if len(r) < 3 else f'{r[0]:02d}–{r[-1]:02d}' for r in out)


def structures(R):
    """Ca, Sr@qHP 25 %, 75 %; ..."""
    by, same = {}, {}
    for r in R: by.setdefault((r['network'], r['metal']), []).append(r['filling_pct'])
    for (n, m), q in by.items(): same.setdefault((n, tuple(dict.fromkeys(q))), []).append(m)
    return '；'.join('、'.join(m) + f'@{n}' + ('' if q == ('100',) else ' ' + '、'.join(f'{x}%' for x in q)) for (n, q), m in same.items())


def waiting():
    out = []
    for b, t in (('now', '现在'), ('on hold', '暂停'), ('after task 17', '等 17'), ('later', '以后')):
        g = {}
        for r in PEND:
            if r['batch'] == b: g.setdefault((r['calculation'], r['gives'].split(':')[0]), []).append(r)
        out += [[NW(t), numbers(int(r['task']) for r in R), structures(R), chinese(c), chinese(R[0]['gives']).split('：')[0]] for (c, _), R in g.items()]
    return table(['何时', '任务', '结构', '算什么', '用来看什么'], out, 't o')


def five():
    """largest change of the best power factor of a structure at 300 K when only 0 and +-1 % strain are used (%)"""
    R = rows(f'{C}/transport_dpt_2026-12-25/data/check_one_percent.csv'); out = []
    for s, h in {(r['system'], r['hse_treatment']) for r in R}:
        v = [r for r in R if (r['system'], r['hse_treatment']) == (s, h)]; a, b = (max(v, key=lambda r: float(r[f'PF_{x}_points_uW_cmK2'])) for x in ('all', 'one_percent')); assert a is b, (s, h); out.append(abs(float(a['change_pct'])))
    return max(out)


def transport():
    out = []
    for k in done:
        if not N[k]['PF_electrons_10fs_min']: continue
        c = [name(*k)]
        for q in (el, ho): d = way(*k, q); has = (*k, DPT, 300, q, d) in T; c += [d, pf(*k, q, FIX), f'<b>{pf(*k, q)}</b>' if has else TODO(f'任务 {int(strain_task(k)[0]["task"]):02d}') if strain_task(k) else '—', num(f(E1[(*k, q, d)]['E1_effective_eV'])) if has else '—']
        out.append(c)
    return table(['结构', '电子：方向', '10 fs', 'DPT', '等效 E₁ (eV)', '空穴：方向', '10 fs', 'DPT', '等效 E₁ (eV)'], out, 'o')


KIND = {'semiconductor': '半导体', 'metal in PBE': '金属（PBE）', 'borderline (0.2 eV)': '刚好 0.2 eV', 'gap below 0.2 eV': '不到 0.2 eV'}; kind = lambda r: KIND[r['kind']]
STAGE = [('round0_centre_start_32metals_2026-10', '最早的 32 种金属筛选，起点在笼心，已作废（见第 5 节）'), ('pilot_2026-11-18', 'Li、Mg 从偏心位置开始；空笼和空网络'), ('round2_2026-11-19', 'Mg@qHP 的自旋态，Li@C₆₀ 离子'), ('round3a_2026-11-23', 'Na、K、Rb、Cs、Be、Ca、Sr、Ba'), ('round3b_2026-12-04', '3d 金属，Cs@qHP'), ('round4_2026-12-14', '4d 金属的孤立笼；能带、密网格、振动、HSE06'), ('round5_2026-12-18', '填一半的 Ca、Ba；HSE06；空网络的应变'), ('round6_2026-12-21', 'HSE06；Ba 填一半的能带；Ca、Ba@qHP 的应变'), ('round7_2026-12-25', 'Ca、Sr、Ba@qTP2 的电子结构和 HSE06；Ca 填一半的能带'), ('round8_2026-12-26', 'Ca、Sr@qTP2 的应变；Ca、Sr、Ba@qTP2 的振动'), ('round9_2026-12-27', 'Ba 填一半和 25% 的失败记录和原因；带边态在哪个笼上'), ('round10_2026-12-29', 'Y 的稳定性；Ba@qHP 50% 和 Ba@qTP2 的形变势；Ba@qHP 50% 和 Y@qHP 的振动；17 的部分弛豫'), ('round11_2026-12-30', 'Sc@qHP 留得住；Na@qTP2 与 Sc@qHP 的金属振动、密网格和笼权重')]
cnt = Counter((r['stage'], r['status'] == 'ok') for r in IDX); assert {r['stage'] for r in IDX} == {s for s, _ in STAGE}
NAV = [('s1', '1 结论和把握'), ('s2', '2 算了哪些'), ('s3', '3 方法'), ('s4', '4 哪些金属留得住'), ('s5', '5 金属的位置'), ('s6', '6 电子去了哪里'), ('s7', '7 填充率和带隙'), ('s8', '8 功率因子'), ('s9', '9 振动和热'), ('s10', '10 引用时要注意'), ('s11', '11 还缺什么'), ('s12', '12 全部计算'), ('s13', '13 文件')]
lk = lambda h, ms: [f(B[m][f'linking_{h}_eV_per_cage']) for m in ms]; ZT1 = lambda n, m, c: span(*both(n, m, 100, c, FIX, k='ZT_at_kappaL_1'), 1); hop = lambda c: lambda r: (r['network'], r['carrier']) == ('qHP', c)
d3 = lambda ms: (lambda v: (min(v), max(v)))([abs(f(B[m]['binding_qHP_eV']) - f(B[m]['binding_qHP_noD3_eV'])) for m in ms]); assert all(f(B[m]['binding_qHP_noD3_eV']) < 0 for m in STAY)
CR = [num(f(B['Cr'][f'offset_{h}_A']), 2) for h in ('C60', 'qHP')]; vib = lambda n, m: span(min(V[n, m]), max(V[n, m]), 1)

body = f'''<h1>笼内填金属的二维 C₆₀ 网络：计算总报告</h1><p class="sub">截至 2026-12-30。{n_all} 个 VASP 计算，{n_ok} 个可用，另有 {sum(r["batch"] != "later" for r in PEND)} 个结构的计算已备好输入。所有数字来自 {code("data/")} 的总表。</p>
<nav>{''.join(f'<a href="#{a}">{b}</a>' for a, b in NAV)}</nav>
<div class="key"><p><b>一句话：</b>碱金属、Ca、Sr、Ba 和 qHP 中的 Sc、Y 能留在笼里，它们的价电子住进网络本来就有的空能带。填几个笼、怎么排，决定它是金属还是半导体。30 种金属全部判定完了；哪种填充的热电性能最好，还没有定。</p></div>

<h2 id="s1">1 结论和把握</h2>
{table(['结论', '依据', '把握', '节'], [
    ['30 种金属里 10 种留得住：碱金属、Ca、Sr、Ba、Sc@qHP、Y@qHP', f'qHP 中的结合能：Ba {bind("Ba")}、Sr {bind("Sr")}、Ca {bind("Ca")}、Sc {bind("Sc")}、Y {bind("Y")} eV，碱金属 {to([f(B[m]["binding_qHP_eV"]) for m in ALK])} eV；{len(REST)} 种留不住（{plus([best(m) for m in REST])} eV）', SURE, '4'],
    ['Sc、Y 是仅有的两种留得住的过渡金属，且只在 qHP', f'Sc：qHP {bind("Sc")} eV（留得住）、qTP2 {bind("Sc", "qTP2")} eV（留不住）；Y：qHP {bind("Y")} eV、qTP2 {bind("Y", "qTP2")} eV。两者每笼 3 个电子，Y@qHP、Sc@qHP 都是金属', SURE, '4'],
    ['整个网络稳不稳定', f'{len(V)} 个填满的结构算过金属的振动，没有虚频；笼也动的声子还没有算过', OPEN('选出结构后再算'), NW('9、11')],
    ['留得住是因为容易失去电子，不是因为色散力', f'去掉色散（D3）后，这 {len(STAY)} 种在 qHP 中仍为负（{to([f(B[m]["binding_qHP_noD3_eV"]) for m in STAY])} eV）', SURE, NW('4、6')],
    ['价电子住进空网络已有的能带', f'填充前后，能带形状只差 {over(S, OV)} meV：qTP2 中是带宽的 {over(W, Q2)}%，qHP 中是 {over(W, QA + QE)}%', SURE + '<br>qHP 只是半定量', '6'],
    ['金属让 qHP 更稳，对 qTP2 几乎没有作用', f'Ca、Sr、Ba 使每个笼的成键能改变 {to(lk("qHP", AE))} eV（qHP）和 {plus(lk("qTP2", AE))} eV（qTP2）', SURE, '6'],
    ['填充率不是掺杂量：电子数相同，排列不同，结果就不同', f'平均每笼 1 个电子时，Ca、Ba 填一半的 qHP 有 {gap("qHP", "Ca", 50)}、{gap("qHP", "Ba", 50)} eV 的带隙，Na、Cs 填满的 qHP 没有带隙', IF('Na、Cs 只算了 PBE'), '7'],
    ['Ca、Sr、Ba 填满后仍有带隙，离子越大带隙越小', f'HSE06：qHP 为 {gaps("qHP")} eV，qTP2 为 {gaps("qTP2")} eV。以 0.2 eV 为标准，Ba@qHP 刚好在线上，Ba@qTP2 不够', SURE, '7'],
    ['填金属后，擅长导电的载流子换了类型', f'qHP 由空穴变为电子，qTP2 由电子变为空穴（300 K，DPT）', IF('用固定的 10 fs 时，只有 qHP 如此'), '8'],
    ['哪个结构的功率因子最高，取决于弛豫时间', f'固定 10 fs：qTP2 的空穴最高，填不填差别不大。DPT：空 qHP 的空穴最高（{pf("qHP", "none", 0, ho)} {PFU}），其次是 Ba@qHP 的电子（{pf("qHP", "Ba", 100, el)}）', IF('DPT 给出的是上限'), '8'],
    ['哪种填充率最好', f'部分填充的结构共 {len(part)} 个，只有 Ca、Ba@qHP 50% 有完整结果（Ba@qHP 25% 只完成部分弛豫）', OPEN(), NW('2、11')],
    ['ZT 能到多少', f'没有算过晶格热导。按 DPT，300 K 时 ZT 达到 1 需要晶格热导低于约 30（Ba@qHP 的电子）或 10 {KU}（Ca@qTP2 的空穴）', OPEN(), '9'],
], 't w')}

<h2 id="s2">2 算了哪些，还缺哪些</h2>
<p>不填、填一部分笼、每个笼都填，是不同的结构，要分别计算再比较。要比较的结构共 {len(N)} 个：<b>{how["complete"]} 个全部算完，{how["partly calculated"]} 个算了一部分，{how["not yet calculated"]} 个还没有算。</b></p>
<p>✓ 已算；{TODO('任务 09')} 等计算，输入都已备好；— 没有带隙，不需要；“用邻近值”指 241–243 个原子的晶胞算不动 HSE06，用相邻填充率的修正。每一格的原始文件夹和弛豫后的结构见 {code('materials/README.md')}。</p>
{coverage()}
<p>30 种金属的筛选（每个笼都填）：孤立 C₆₀ 有 {sum(B[m]["binding_C60_eV"] != "" for m in B)} 种、qHP 有 {sum(B[m]["binding_qHP_eV"] != "" for m in B)} 种、qTP2 有 {sum(B[m]["binding_qTP2_eV"] != "" for m in B)} 种得到结果。30 种金属的 qHP 与 qTP2 结合能都已算出，不再用空能带估计。Sc、Y 的 qHP 为负、qTP2 为正，都只在 qHP 留得住。</p>

<h2 id="s3">3 方法</h2>
{table(['项目', '设置'], [
    ['程序和泛函', 'VASP 6.4.3，PAW，截断能 520 eV。结构和能量用 PBE + D3(BJ)，带隙用 HSE06'],
    ['网络', 'qHP：每个笼连 6 个邻居，每个晶胞 2 个笼。qTP2：连 4 个邻居，每个晶胞 1 个笼。c 固定为 25 Å，只弛豫 a、b；受力小于 0.02 eV/Å'],
    ['k 点（qHP / qTP2）', '弛豫 4×3×1 / 4×4×1；自洽 8×6×1 / 8×8×1；密网格 16×9×1 / 16×16×1；HSE06 4×3×1 / 4×4×1'],
    ['起点', '金属从偏离笼心 0.8–1.0 Å 的位置开始（原因见第 5 节）'],
    ['结合能', '[E(有金属) − E(无金属) − n·E(块体金属)] / n。负值表示金属留在笼里，正值表示倾向于析出成块体'],
    ['成键能变化', '网络中的结合能减去孤立笼中的结合能，每笼。负值表示金属让网络更稳'],
    ['功率因子', 'BoltzTraP2，片层厚度取 7 Å；每个结构取自己的最佳载流子浓度（不超过 10¹⁴ cm⁻²）。HSE06 带隙用两种方法加入，所以给出的是范围'],
    ['弛豫时间', '两种：固定 10 fs，只反映能带；形变势理论（DPT），由每个结构自己的应变计算得到，只含声学声子'],
    ['金属振动', '笼不动，只让金属移动 ±0.02 Å（有限差分）'],
], 't w')}

<h2 id="s4">4 哪些金属留得住</h2>
{fig('metals', 'paper/fig1_which_metals_stay', 'Ba@qHP 和 Sr@qTP2 的结构、30 种金属的结合能、结合能与内聚能', '(a, b) 弛豫后的 Ba@qHP 和 Sr@qTP2，彩色球是金属，深蓝色是笼之间的键（VESTA 绘制）。(c) 每种金属在最合适的宿主中的结合能；彩色格子表示留得住；Sc、Y 都在 qHP 中留得住（−0.38、−0.70 eV），在 qTP2 中留不住。30 种金属全部判定完了。(d) 结合能与块体内聚能；点离虚线越远，原子进笼得到的能量越多。')}
{UL(f'<b>留得住的 10 种都是容易失去电子的金属。</b>最稳的是 qHP 中的 Ba（{bind("Ba")} eV），其次是 Sr（{bind("Sr")}）和 Ca（{bind("Ca")}）；Li 只有 {bind("Li")} eV，很勉强。Sc（3d）和 Y（4d）是仅有的两种留得住的过渡金属：Sc 在 qHP 中 {bind("Sc")} eV、qTP2 中 {bind("Sc", "qTP2")} eV；Y 在 qHP 中 {bind("Y")} eV、qTP2 中 {bind("Y", "qTP2")} eV。',
    f'<b>Be、Mg 和 {len(REST) - 2} 种过渡金属留不住</b>（{plus([best(m) for m in REST])} eV）；其余过渡金属都留不住。',
    f'<b>Sc 和 Y 是仅有的两种留得住的过渡金属。</b>Sc 的孤立笼是 +{bind("Sc", "C60")} eV，qHP 中 {bind("Sc")} eV（留得住），qTP2 中 {bind("Sc", "qTP2")} eV（留不住）；Y 的孤立笼是 +{bind("Y", "C60")} eV，qHP 中 {bind("Y")} eV，qTP2 中 {bind("Y", "qTP2")} eV。两者都只在 qHP 留得住。',
    f'<b>qHP 比 qTP2 更能留住金属。</b>算过的金属里，qHP 留住 {sum(f(B[m]["binding_qHP_eV"]) is not None and f(B[m]["binding_qHP_eV"]) < 0 for m in B)} 种（共 {sum(B[m]["binding_qHP_eV"] != "" for m in B)} 种），qTP2 留住 {sum(f(B[m]["binding_qTP2_eV"]) is not None and f(B[m]["binding_qTP2_eV"]) < 0 for m in B)} 种（共 {sum(B[m]["binding_qTP2_eV"] != "" for m in B)} 种）。Sc 和 Y 都只在 qHP 留得住。')}
{fig('binding', 'paper/si/figS1_binding_energies', '30 种金属在孤立笼、qHP、qTP2 中的结合能', '30 种金属在孤立笼、qHP、qTP2 中的结合能。浅蓝色区域为负值，金属留在笼里。没有符号的是没有算，或者没有收敛。')}
{table(['金属', '孤立笼 (eV)', 'qHP', 'qTP2', 'qHP，去掉 D3', '成键能变化 qHP (eV/笼)', 'qTP2', '留得住'], [[m, bind(m, 'C60'), f'<b>{bind(m)}</b>', bind(m, 'qTP2'), bind(m, 'qHP_noD3'), num(f(B[m]['linking_qHP_eV_per_cage'])), num(f(B[m]['linking_qTP2_eV_per_cage'])), '是' if B[m]['stays'] == 'yes' else '否'] for m in list(B)[:10]], 'o')}
<p>过渡金属的数值见 {code('data/01_binding_energies.csv')}。</p>

<h2 id="s5">5 金属在笼里的位置</h2>
{fig('position', 'report/figR1_metal_position', '30 种金属离笼中心的距离', '弛豫后金属离笼中心的距离。红叉是把金属正好放在笼心、再做优化的结果（孤立笼）。')}
{UL(f'<b>Li、Ca、Sr、Ba 偏离中心，</b>Ca {num(f(B["Ca"]["offset_qHP_A"]), 1)}、Sr {num(f(B["Sr"]["offset_qHP_A"]), 1)}、Ba {num(f(B["Ba"]["offset_qHP_A"]), 1)} Å（qHP），离子越大越靠近中心；K、Rb 偏离约 0.5 Å；Na、Cs、Be、Mg 在中心附近。Sc–Fe 和 Y–Ru 贴近笼壁（1.1–1.9 Å），其余过渡金属在中心。',
    f'<b>换宿主几乎不改变位置</b>（相差不到 0.2 Å）。唯一的例外是 Cr：孤立笼中偏离 {CR[0]} Å，网络中在中心。',
    '<b>起点不能放在笼心。</b>金属正好在笼心时，受力按对称性为零，优化立刻停止；看起来收敛了，其实金属没有机会移动。最早的 32 种金属筛选因此作废，后来的计算都从偏离笼心的位置开始。')}

<h2 id="s6">6 电子去了哪里</h2>
{fig('electrons', 'paper/si/figS2_ionization_and_networks', '电离代价、成键能变化、Be 和 Mg 的能级、预计的带隙', '(a, b) 孤立笼中的结合能与电离代价（内聚能加价电子的电离能，实验值）；实心含 D3，空心不含。(c) 金属使笼间成键能改变多少；负值表示网络更稳。(d) Be、Mg 的 s 能级（黑）仍然填满，网络的最低空带（灰）仍然空着。(e) 只看空网络的能带，在同样电子数下预计的 PBE 带隙（灰线）与实际结果（符号）。')}
{fig('bands', 'paper/fig2_empty_bands_predict', '填充后的能带与空网络能带的重叠，网络偏好和形变势的预测', '(a–d) 填金属后的 PBE 能带（彩色）叠在空网络的能带（灰色）上；数字是接收电子的几条带的均方根差。(e) 把电子填进空网络的能带，qHP 与 qTP2 的能量差（灰线）；符号是填金属后的 DFT 结果。(f, g) 填充后的等效形变势，横轴是从空网络预测的值；浅色点直接用空网络原来的带边。')}
{UL('<b>失去电子的代价越低，结合越强。</b>Ca、Sr、Ba 给出 2 个电子而代价不高，所以最稳。Be、Mg 不交出电子，既留不住，也几乎不影响网络。',
    f'<b>电子住进空网络已有的能带。</b>qTP2 中填充前后几乎重合，差别只有带宽的 {over(W, Q2)}%；qHP 中 Na、Cs 为 {over(W, QA)}%，Ca、Sr、Ba 为 {over(W, QE)}%，只能算半定量。',
    f'<b>金属偏爱 qHP，主要因为 qHP 的空能带更低。</b>每笼 2 个电子时，空能带预测 qHP 比 qTP2 低 {num(-f(LINK["Ba"]["empty_bands_qHP_minus_qTP2_eV"]))} eV，DFT 为 {span(min(-f(LINK[m]["DFT_qHP_minus_qTP2_eV"]) for m in AE), max(-f(LINK[m]["DFT_qHP_minus_qTP2_eV"]) for m in AE), 2)} eV；每笼 1 个电子时，预测 {num(-f(LINK["Na"]["empty_bands_qHP_minus_qTP2_eV"]))}，DFT 为 {span(min(-f(LINK[m]["DFT_qHP_minus_qTP2_eV"]) for m in ALK), max(-f(LINK[m]["DFT_qHP_minus_qTP2_eV"]) for m in ALK), 2)} eV。',
    f'<b>新带边的形变势也能预测，</b>但要用接收电子之后成为带边的那几条带：误差 {rms(PRE)} eV；直接用空网络原来的带边，误差是 {rms(OWN)} eV。qTP2 很准（{rms(PRE, lambda r: r["network"] == "qTP2")} eV）；qHP 的空穴除外，预测没有改善（{rms(PRE, hop(ho))} 对 {rms(OWN, hop(ho))} eV）。',
    '<b>空网络给不出带隙的大小</b>（图 4e），带隙必须对每个填充结构单独计算。')}
{fig('more_bands', 'paper/si/figS3_more_bands', '其余填充结构的能带重叠', f'其余填充结构的能带叠在空网络的能带上，画法同{no("bands")}a–d。')}

<h2 id="s7">7 填充率和带隙</h2>
{fig('filling', 'paper/fig3_filling_is_not_doping', 'Na 填满和 Ca 填一半的比较，带隙随填充率的变化', '(a, d) Na 填满和 Ca 填一半的 qHP（VESTA 绘制），每个晶胞都有 2 个金属电子。(b, e) 两个笼的能级，来自只含两条带的模型。(c, f) PBE 能带，蓝色是带隙。(g, h) HSE06 带隙随填充率的变化；虚线是 0.2 eV，斜线是还没有算的。')}
{UL('<b>两个笼相同，就没有带隙。</b>qHP 的对称性让两条带在布里渊区边界重合，每个晶胞 2 个电子只能把这一对带填满一半。Na、Cs 填满就是这样。',
    f'<b>两个笼不同，带隙就出现。</b>Ca、Ba 隔一排填一排时，HSE06 带隙是 {gap("qHP", "Ca", 50)}、{gap("qHP", "Ba", 50)} eV。按模型，填了金属的笼能级低 {num(f(OV["qHP", "Ca", 50]["site_energy_D_eV"]))}（Ca）、{num(f(OV["qHP", "Ba", 50]["site_energy_D_eV"]))} eV（Ba），电子都住在那里。PROCAR 显示带边态 87–94% 在填金属的笼上，空笼 6–11%，金属原子 0–3%；Na 填满时两笼 47/53、54/46，金属 0%（图 S9）。电子主要住在笼的碳原子上，不是金属原子上。',
    f'<b>填一半和填满，能量上差不多。</b>每个金属的结合能（静态计算，k 点更密）：Ca {num(f(N["qHP", "Ca", 50]["binding_eV"]), 3)} 和 {num(f(N["qHP", "Ca", 100]["binding_eV"]), 3)} eV，Ba {num(f(N["qHP", "Ba", 50]["binding_eV"]), 3)} 和 {num(f(N["qHP", "Ba", 100]["binding_eV"]), 3)} eV。填一半只比“一半填满、一半不填”高 {num(f(N["qHP", "Ca", 50]["mixing_meV_per_cage"]), 0)}（Ca）和 {num(f(N["qHP", "Ba", 50]["mixing_meV_per_cage"]), 0)} meV/笼（Ba），小于室温的 26 meV。')}
{table(['结构', '电子/笼', 'HSE06 带隙 (eV)', 'PBE 带隙 (eV)', '价带顶', '导带底', '判断'], [[name(*k), num(f(r['electrons_per_cage']), 0), f'<b>{gap(*k, d=3)}</b>' if r['gap_HSE06_eV'] else '—', num(f(r['gap_PBE_dense_eV']), 3) if r['gap_PBE_dense_eV'] else '没有（带半满）', r['VBM_at'] or '—', r['CBM_at'] or '—', kind(r)] for k, r in G.items()], 'o')}
<p>PBE 带隙为负表示能带重叠；它随 k 点变化，讨论带隙时用 HSE06。Γ、X、U、Y 以外的位置用分数坐标表示。</p>
{fig('model', 'paper/si/figS4_two_site_model', '两条带的模型', '两条带的模型。(a, b) 灰线：两个笼相同；虚线：两个笼有能级差 D；彩线：DFT。(c) 模型的 PBE 带隙随 D 的变化；qTP2 棋盘排列还没有算，曲线是上限。')}
{sfig('paper/si/figS9_cage_weights', '带边态在哪个笼上（PROCAR）', '带边态在哪个笼上（PROCAR，PBE，160 个 k 点）。(a) Ca、Ba 填一半：带边投影在填金属的笼、空笼、金属原子上的份额。(b) Na 填满：两个笼和金属原子。(c) 笼 1 的份额；(d) 金属原子的份额；横轴是相对价带顶的能带偏移（0 = 价带顶，1 = 导带底）。百分比按所分类原子（笼碳 + 金属）的投影之和归一化，不是占总波函数；金属原子很低，主要权重在填金属的笼的碳原子上。')}
{fig('dos', 'report/figR2_density_of_states', '13 个网络结构的态密度', '已算网络的 PBE 态密度（每个笼），由密网格本征值加 25 meV 展宽得到。深色是占据态。零点是占据带的顶，金属则是费米能级。')}
<h3>金属怎么排列</h3>
<p>Ba 填一半时比较过三种排列，都有带隙，能量相差不到 10 meV，室温下很可能混在一起。这是初步值：后两种没有完全弛豫，正式结果要等以后的任务 06、07。</p>
{table(['Ba@qHP 50% 的排列', '能量 (meV/Ba)', 'PBE 带隙 (eV)', '剩余受力 (eV/Å)'], [[{'ordered chains (round 5 cell)': '直链（正式结果用的就是它）', 'zigzag chains (2x1)': '之字链', 'double rows (1x2)': '双排'}[r['arrangement']], num(f(r['energy_vs_ordered_meV_per_Ba']), 1), num(f(r['gap_PBE_eV']), 2), num(f(r['Fmax_eV_A']), 3)] for r in ARR], '')}
{fig('patterns', 'paper/si/figS7_filling_patterns', '25% 到 100% 填充的排列', '不同填充率的金属排列（VESTA 绘制）。标 start 的是待算任务的起始结构。')}

<h2 id="s8">8 功率因子</h2>
<p>单位都是 {PFU}，300 K，取较好的方向和最佳载流子浓度。两套弛豫时间的排名不同，引用时必须写明用的是哪一套。</p>
{transport()}
<p><b>没有带隙的结构：</b>Na、Cs@qHP 按填充后的电子数，10 fs 时 300 K 的功率因子只有 {span(min(met(300)), max(met(300)), 2)}，700 K 升到 {span(min(met(700)), max(met(700)), 1)}，差在 Seebeck 系数太小。即使再取走每笼 0.7 个电子，300 K 也只有 {span(*sorted(max(f(r["best_PF_uW_cmK2"]) for r in MET if r["metal"] == m and r["T_K"] == "300") for m in ("Na", "Cs")), 1)}。所以碱金属的结构只补能带和振动，不算形变势。</p>
<p>500 K 和 700 K 的值、Seebeck 系数、载流子浓度和弛豫时间见 {code('data/07_transport.csv')} 和 {code('data/15_metallic_networks.csv')}。</p>
<h3>固定 10 fs：只看能带</h3>
{fig('fixed', 'paper/si/figS5_fixed_relaxation_time', '固定弛豫时间下的功率因子', '弛豫时间固定为 10 fs，300 K。(a, b) 功率因子随载流子浓度的变化。(c, d) 每个结构在最佳浓度下的值；竖线是两种 HSE06 修正的范围，斜线是还没有算的。')}
{UL(f'<b>qTP2 高于 qHP。</b>最好的是 qTP2 的空穴：填 Sr {pf("qTP2", "Sr", 100, ho, FIX)}，填 Ca {pf("qTP2", "Ca", 100, ho, FIX)}，不填 {pf("qTP2", "none", 0, ho, FIX)}。范围重叠，不能说填金属提高了功率因子。',
    f'<b>qHP 填满后电子变好、空穴变差。</b>电子从 {pf("qHP", "none", 0, el, FIX)} 升到 {pf("qHP", "Ba", 100, el, FIX)}（Ba），空穴从 {pf("qHP", "none", 0, ho, FIX)} 降到 {pf("qHP", "Ba", 100, ho, FIX)}。填一半时空穴几乎为零，因为价带顶是一条很窄的带。')}
<h3>形变势理论（DPT）：每个结构用自己的弛豫时间</h3>
<p>对已有 9 点数据的结构加 ±0.5%、±1% 的应变；新任务用 0、±1% 五个点（Ba@qTP2），Ba@qHP 50% 仍是 9 点。能量的变化给出弹性模量 C₂D，带边的移动给出形变势 E₁，两者决定声学声子的散射：1/τ(E) = 2πk<sub>B</sub>T E₁² g(E) / (ħC₂D)，g 是态密度。各个方向的声学声子都会散射载流子，所以用合并了所有方向的等效 E₁。</p>
{fig('strain', 'report/figR3_strain_series', '已有 9 点应变数据的六个结构', '应变拟合。(a) 能量；(b, c) 沿 x、y 加应变时带边的移动，以片层两侧真空能级的平均值为零点；直线的斜率就是 E₁。Ba@qHP 50% 和 Ba@qTP2 的应变数据见 06、07 表；Ba@qTP2 只有 0、±1% 五个点，且 PBE 是金属，只能当估计。')}
{fig('two_times', 'paper/si/figS6_relaxation_times', '等效形变势，两种弛豫时间下的功率因子', '(a) 等效形变势。(b) 两种弛豫时间下的功率因子：空心为 10 fs，实心为 DPT。')}
{fig('reversal', 'paper/fig4_new_edges_scatter_differently', '填充前后的功率因子和变化的原因', '(a, d) 功率因子随载流子浓度的变化（DPT）；倍数是最大值之比。(b, e) 把总变化（彩色横线）拆成三个原因：能带形状、与声学声子的耦合、可散射到的态；柱子高于 1 表示有利。(c, f) 电子和空穴的比较，实线 DPT，虚线 10 fs。')}
{UL(f'<b>弛豫时间差别很大：</b>{num(min(TAU), 0)} 到 {num(max(TAU), 0)} fs，所以换用 DPT 后排名会变。',
    f'<b>qHP 的电子变好。</b>等效 E₁ 从 {num(E("qHP", "none", el))} 降到 {num(E("qHP", "Ca", el))}（Ca）和 {num(E("qHP", "Ba", el))} eV（Ba），功率因子是空网络的 {change("qHP", "Ca", el)} 倍和 {change("qHP", "Ba", el)} 倍。',
    f'<b>qTP2 的空穴变好，</b>是空网络的 {change("qTP2", "Ca", ho, 1)} 倍（Ca）和 {change("qTP2", "Sr", ho, 1)} 倍（Sr）；电子降到原来的约三分之一。',
    f'<b>擅长导电的载流子因此反转。</b>原来的带边被金属的电子填满，新的带边是另外几条带，散射也不同。',
    f'<b>不要写成“填充总是更好”。</b>空 qHP 的空穴（{pf("qHP", "none", 0, ho)}）仍然最高。',
    '<b>DPT 的绝对值只能当上限。</b>几百到几千远高于常见热电材料，很可能是因为没有计入极性光学声子、无序和极化子。',
    f'<b>Ba@qHP 50% 和 Ba@qTP2 的 DPT 只作参考。</b>Ba@qHP 50% 的两个带边都有很平的方向（Takagi 公式失效），电子沿 y 的 E₁ 只有 0.15 eV，拟合也差（R² 0.69）；电子沿 x 的 {pf("qHP", "Ba", 50, el)} 也只能当上限；Ba@qTP2 的 PBE 是金属（HSE06 0.14 eV），只有 0、±1% 三个点，空穴 y 的 {pf("qTP2", "Ba", 100, ho)} 是粗略估计，不参与排名。')}

<h2 id="s9">9 振动和热</h2>
{fig('heat', 'paper/fig5_heat_remains', '金属的振动频率、ZT 与晶格热导、文献中的晶格热导', '(a) 笼不动时金属的振动频率；蓝色区域低于 2 THz，是空 qHP 主要传热的范围（文献）。(b) 300 K 的 ZT，横轴是假设的晶格热导；实线 DPT，虚线 10 fs。(c) 晶格热导的文献值；斜线是还没有算的。')}
{UL(f'<b>Ba、Na、Cs 软，Ca、Y 硬。</b>频率（THz）：qHP 中 Ba {vib("qHP", "Ba")}、Na {vib("qHP", "Na")}、Cs {vib("qHP", "Cs")}、Sr {vib("qHP", "Sr")}、Ca {vib("qHP", "Ca")}、Y {vib("qHP", "Y")}；qTP2 中 Ba {vib("qTP2", "Ba")}、Sr {vib("qTP2", "Sr")}、Ca {vib("qTP2", "Ca")}。没有虚频，金属的位置是稳定的。已经弛豫的结构里还有 {len(novib)} 个没有算振动（任务号见 materials 页）。',
    '<b>低于 2 THz 的振动有机会散射传热的声子。</b>这只是频率相近，是否真的降低热导，要算过才知道。',
    f'<b>要达到 ZT = 1（300 K）：</b>按 DPT，晶格热导需低于约 {span(*limit("qHP", "Ba", el))}（Ba@qHP 的电子）或 {span(*limit("qTP2", "Ca", ho))} {KU}（Ca@qTP2 的空穴）；用固定的 10 fs，即使晶格热导降到 1，ZT 也只有 {ZT1("qHP", "Ba", el)} 和 {ZT1("qTP2", "Ca", ho)}。',
    '<b>文献值不能直接用。</b>空 qHP 的两组计算相差约 20–40 倍（3–6 对 102–137），所以要用同一方法自己算，并以空网络作对照。')}
{fig('zt', 'paper/si/figS8_ZT', '不同弛豫时间和温度下的 ZT', 'ZT 随假设的晶格热导的变化。(a, b) 固定 10 fs，300 K 和 700 K；(c) DPT，700 K。红线是 ZT = 1。')}

<h2 id="s10">10 引用这些数字时要注意</h2>
{UL(f'<b>结合能与色散修正（D3）有关。</b>加和不加 D3，qHP 中 Ca、Sr、Ba 相差 {span(*d3(AE), 2)} eV，碱金属相差 {span(*d3(ALK), 2)} eV；{len(STAY)} 种金属的符号都不变。Li（{bind("Li")} eV）只能算勉强。',
    f'<b>不能说“过渡金属都留不住”。</b>Sc、Y 在 qHP 中留得住（{bind("Sc")}、{bind("Y")} eV），在 qTP2 中留不住（{bind("Sc", "qTP2")}、{bind("Y", "qTP2")} eV），是仅有的两种留得住的过渡金属。它们每笼 3 个电子，Y@qHP、Sc@qHP 都是金属，所以只影响稳定性的结论，不影响热电的比较。费米能级处的两条带在布里渊区边界（<i>k</i><sub>x</sub> = 1/2）上只差 1–8 meV（Sc）和 5–32 meV（Y），和 Na、Cs@qHP 一样：两个笼相同，各出一条带，三个电子只能把它们填到一半。只要两个笼相同，换成 HSE06 也打不开带隙，所以不用补算。每个笼上的单电子会不会有自旋排列，和 Na@qHP 是同一个问题，还没有算（任务 20–22）。',
    '<b>Na@qHP 是金属，这是 PBE 的结果。</b>半满的带很窄，电子关联可能让它变成绝缘体；以后用任务 20–22 回答这个问题。',
    '<b>Ba@qHP 的带隙刚好在 0.2 eV：</b>HSE06 网格上为 0.203 eV，插值到密网格为 0.196 eV。',
    '<b>剪切模量不是自己算的。</b>DPT 中的剪切部分取自空网络的文献值（Peng，<i>Nano Lett.</i> 2023）；如果实际值低 30%，功率因子最多再低约 28%。',
    f'<b>有三个形变势拟合得不好：</b>空 qHP 的电子沿 y、Ba@qHP 的空穴沿 y（R² 约 0.83），Ba@qHP 50% 的电子沿 y（R² 0.69）。第二个的 DPT 功率因子（{pf("qHP", "Ba", 100, ho)}）只能参考。',
    '<b>各向异性很强。</b>填 Ca、Sr 的 qTP2，空穴沿 x 的功率因子（10 fs）只有沿 y 的 1/5–1/8，多晶样品会低很多。',
    '<b>Na@qTP2 是奇数电子金属（241 e）：</b>带 121 半满；0.88 eV 是带 120/121 的间隔，不是带隙；3_dense 用 ISMEAR=-5 时带 121 出现负占据，只是四面体方法对金属的假象，不影响金属性判断。35 只补了振动和密网格，没有 HSE/DPT。',
    '<b>厚度不一致。</b>这里用 7 Å，两组热导文献约用 8.8 Å，直接比较前要换算。')}

<h2 id="s11">11 还缺什么</h2>
<p><b>顺序：先把所有结构算到同一水平，比较相对趋势，再选几个结构做更精细的计算。</b></p>
<ol><li><b>稳定性：</b>每个结构要有弛豫后的结构、结合能和金属振动。还缺 {len(part) - 2} 个部分填充的结构（17 只完成部分弛豫）、{len(novib)} 个已弛豫结构的金属振动。</li>
<li><b>第一级（L1）电子输运：</b>有带隙的结构要密网格能带、HSE06 带隙和形变势；没有带隙的只要密网格能带。方法就是第 8 节的 BoltzTraP2 加形变势。</li>
<li><b>比较趋势，选结构：</b>HSE06 带隙不小于 0.2 eV；在同一种网络里比较 300 K 的功率因子，两种弛豫时间都看；相近时选金属振动低于 2 THz 的。每种网络选 1–2 个，加上空网络作对照。</li>
<li><b>只对选中的结构做第二级（L2）电子输运和晶格热导率。</b>L2 再加上极性光学声子和杂质的散射；整个网络的声子也在这一步算。</li></ol>
<h3>等计算的任务</h3>
{waiting()}
<p>没算完的 {sum(r["batch"] != "later" for r in PEND)} 个结构里，{sum(r["batch"] == "now" for r in PEND)} 个小晶胞继续排队；17 和 11 个大晶胞已停（on hold，2026-12-30），等决定。提交方法见 {code('inputs/stability_and_L1/README.md')}；“以后”的 5 个检查在 {code('inputs/later_checks/')}。</p>
<p><b>大晶胞换了做法。</b>超过 200 个原子的晶胞在 2 个节点上并行时，VASP 会随机算错：同一个晶胞算两遍，能量从第 2–4 个电子步起就不一样；17（Ba@qHP 25%）的 21 个收敛的离子步里有 4 步受力是错的，随后报 EDWAV（{code('calculations/round10_2026-12-29/report/task17_random_errors_2026-12-29.md')}）。所以 17 还没有结果。新输入只用 1 个节点，正式算之前先把同一个输入算两遍，一致才往下算，之后每个离子步都检查；还没有在集群上证实。12 个大晶胞各自先做这个测试，通不过的会自己停下；2026-12-30 起 17 和 11 个大晶胞已停，等决定。122 个原子以内的 319 个计算都查过，没有这个问题。</p>
<p>形变势用 5 个应变点（0、±1%）就够：把已有 9 点数据的 6 个结构改用 5 个点，每个结构最好的通道不变，300 K 时它的功率因子最多变 {num(five(), 0)}%。</p>
<h3>选出结构以后再做</h3>
{table(['计算', '为什么需要'], [
    ['L2 电子输运：选中的结构和对应的空网络', 'DPT 只含声学声子，绝对值偏高'],
    ['晶格热导率和整个网络的声子：同上', '没有它就没有 ZT；填金属有没有用，要和空网络比。声子同时检查整个网络稳不稳定'],
    ['25%、75% 的 HSE06 带隙', '这些结构先用相邻填充率的修正，入选的要直接算'],
], 't w')}
<p>其余失败的计算不用重算：Ti、V、Mn、Fe、Ni、Cu 的网络，Pd 的高自旋态和最早的 32 种金属筛选都不影响结论。</p>

<h2 id="s12">12 全部计算</h2>
<p>每个计算一行的索引在 {code('calculations/CALCULATION_INDEX.csv')}。“没有结果”包括不收敛、中断和没有启动，留作记录，不用于结论。</p>
{table(['文件夹', '内容', '计算数', '可用', '没有结果'], [[code(s), t, str(cnt[s, True] + cnt[s, False]), str(cnt[s, True]), str(cnt[s, False])] for s, t in STAGE] + [['<b>合计</b>', '', f'<b>{n_all}</b>', f'<b>{n_ok}</b>', f'<b>{n_all - n_ok}</b>']], 't o')}

<h2 id="s13">13 文件</h2>
{table(['内容', '位置'], [
    ['<b>每种材料一行</b>：结果、每一步的原始文件夹、缺哪个任务', code('materials/README.md')], ['弛豫后的结构（统一命名）', code('materials/structures/')],
    ['<b>数据总表</b>（Excel 和 CSV）', code('data/C60_data.xlsx') + '，说明见 ' + code('data/README.md')], ['每个计算的输入和输出', code('calculations/&lt;轮次&gt;/calculations/')], ['各轮的报告', code('calculations/&lt;轮次&gt;/report/')],
    ['功率因子、形变势、空能带分析', code('calculations/transport_screening_2026-12-25/') + '、' + code('calculations/transport_dpt_2026-12-25/') + '、' + code('calculations/empty_band_prediction_2026-12-26/')],
    ['图（矢量 PDF 和 600 dpi PNG）', code('figures/paper/') + '、' + code('figures/paper/si/') + '、' + code('figures/report/')], ['大文件（OUTCAR、vasprun.xml）', 'GitHub Releases：' + '、'.join(code(t) for t in ('round3b-2026-12-04', 'round5-2026-12-18', 'round7-2026-12-25'))],
    ['待算任务的输入', code('inputs/stability_and_L1/')], ['论文的主线和图', code('report/paper_report.html')],
], 't w')}'''
assert USED == FIG, [a for a, b in zip(USED, FIG) if a != b]
write('project_report', '笼内填金属的二维 C₆₀ 网络：计算总报告', body)
