#!/usr/bin/env python3
"""Outline report of the paper: main line, one section per main figure (caption, how to read it, what it means), missing data.

usage (from anywhere):  python3 figures/make_paper_figures.py && python3 report/make_paper_report.py    ->  report/paper_report.html

Numbers in the tables and most numbers in the text are read from the data files, so they change with the data.
"""
import base64, csv, io, os
from decimal import ROUND_HALF_UP, Decimal
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); C = f'{ROOT}/calculations'; P = f'{ROOT}/figures/paper'
rows = lambda p: list(csv.DictReader(open(p)))
FS = {(r['network'], r['metal'], int(r['filling_pct'])): r for r in rows(f'{C}/filling_series_2026-12-25/data/filling_series.csv')}
DP = {(r['system'], r['hse_treatment'], r['T_K'], r['carrier'], r['direction']): r for r in rows(f'{C}/transport_dpt_2026-12-25/data/dpt_summary.csv')}
ZT = {(r['system'], r['hse_treatment'], r['T_K'], r['carrier'], r['direction'][0]): r for r in rows(f'{C}/transport_screening_2026-12-25/data/zt_vs_kappaL.csv')}
B = {(r['metal'], r['host']): float(r['binding_eV']) for r in rows(f'{ROOT}/figures/data/fig2_binding_energy_series.csv')}
RB = {r['metal']: r for r in rows(f'{C}/polymerisation_rigid_band_2026-12-25/data/rigid_band.csv')}
F5 = {}
for r in rows(f'{P}/data/fig5a_metal_frequencies.csv'): F5.setdefault((r['metal'], r['host']), []).append(float(r['freq_THz']))
flat = [float(r['E_eV']) for r in rows(f'{P}/data/fig3b_bands_Ca_qHP_50pct.csv') if r['kind'] == 'metal electrons']; FLAT = 1000 * (max(flat) - min(flat))

TODO = lambda t='待补': f'<span class="todo">{t}</span>'
num = lambda x, d=2: str(Decimal(str(round(x, 8))).quantize(Decimal(1).scaleb(-d), ROUND_HALF_UP)).replace('-', '−')
span = lambda a, b, d=0: num(a, d) if num(a, d) == num(b, d) else f'{num(a, d)}–{num(b, d)}'
gap = lambda n, m, q: float(FS[n, m, q]['gap_HSE_eV'])
two = lambda T, k, key, d: span(*sorted(float(T[(k[0], h) + k[1:]][key]) for h in ('rigid', 'hsek')), d)
pf = lambda n, m, q, c, T='300K': span(float(FS[n, m, q][f'PF_{c}_{T}_min']), float(FS[n, m, q][f'PF_{c}_{T}_max']), 0)
fr = lambda m, host='qHP': span(min(F5[m, host]), max(F5[m, host]), 1)


def table(head, body, cls='', first=True):
    h = ''.join(f'<th scope="col">{x}</th>' for x in head)
    b = ''.join('<tr>' + ''.join(f'<th scope="row">{x}</th>' if i == 0 and first else f'<td>{x}</td>' for i, x in enumerate(r)) + '</tr>' for r in body)
    return f'<div class="tw"><table class="{cls}"><thead><tr>{h}</tr></thead><tbody>{b}</tbody></table></div>'


def fig(n, name, alt, cap):
    im = Image.open(f'{P}/combined/{name}.png').convert('RGB'); im = im.resize((1800, round(1800 * im.height / im.width)), Image.LANCZOS); s = io.BytesIO(); im.save(s, 'PNG', optimize=True)
    return f'<figure><div class="fw"><img src="data:image/png;base64,{base64.b64encode(s.getvalue()).decode()}" alt="{alt}" width="{im.width}" height="{im.height}"></div><figcaption><b>图 {n}</b> {cap}</figcaption></figure>'


def note(how, items, head='含义'):
    return f'<div class="note"><h3>说明</h3><p>{how}</p><h3>{head}</h3><ul>' + ''.join(f'<li>{x}</li>' for x in items) + '</ul></div>'


STRAIN = {('qHP', 'Ba', 50)}      # strain series still pending (task 08); Sr/Ca@qTP2 done in round 8


def filling_table():
    out = []
    for (n, m, q), r in FS.items():
        done = bool(r['PF_n_300K_min']); f = lambda k, d=2: num(float(r[k]), d) if r[k] else TODO()
        rng = lambda c: span(float(r[f'PF_{c}_300K_min']), float(r[f'PF_{c}_300K_max'])) if done else TODO()
        dpt = lambda c: span(float(r[f'PF_{c}_300K_DPT_min']), float(r[f'PF_{c}_300K_DPT_max'])) if r[f'PF_{c}_300K_DPT_min'] else TODO() if (n, m, q) in STRAIN else '未安排'
        out.append([f"{'qHP' if n == 'qHP' else 'qTP'}，{'不填' if m == 'none' else f'{m} {q}%'}", '—' if m == 'none' else f('binding_eV_per_metal'), f('gap_HSE_eV'), rng('n'), rng('p'), dpt('n'), dpt('p')])
    return table(['结构', '结合能<br>（eV/金属）', 'HSE06 带隙<br>（eV）', 'PF，n 型<br>固定 τ', 'PF，p 型<br>固定 τ', 'PF，n 型<br>形变势 τ', 'PF，p 型<br>形变势 τ'], out)


OK, PART, NO = '<span class="st ok">完成</span>', '<span class="st part">部分完成</span>', '<span class="st no">待计算</span>'
NAV = [('s1', '1 主线'), ('s2', '2 体系与设置'), ('s3', '3 网络与筛选'), ('s4', '4 稳定性'), ('s5', '5 能带'), ('s6', '6 功率因子'), ('s7', '7 振动'), ('s8', '8 晶格热导'), ('s9', '9 ZT'), ('s10', '10 引用时的限制'), ('s11', '11 待补清单'), ('s12', '12 文件')]
CSS = '''*{box-sizing:border-box}body{margin:0;background:#fff;color:#1d2530;font:16px/1.75 "Noto Sans CJK SC","Source Han Sans SC","PingFang SC","Microsoft YaHei",sans-serif}main{max-width:960px;margin:0 auto;padding:40px 24px 80px}h1{font-size:28px;line-height:1.35;margin:0 0 8px}h2{font-size:21px;margin:48px 0 12px;padding-top:16px;border-top:1px solid #d9dfe6}h3{font-size:16.5px;margin:26px 0 6px}p{margin:0 0 12px}.sub{color:#56616e;margin-bottom:24px}.tw{overflow-x:auto;margin:12px 0 18px}table{border-collapse:collapse;width:100%;font-size:14.5px;font-variant-numeric:tabular-nums}th,td{padding:7px 10px;border-bottom:1px solid #e1e6eb;text-align:right;vertical-align:top}th[scope=row]{text-align:left;font-weight:400}thead th{border-bottom:1.5px solid #7c8894;font-weight:600;text-align:right;vertical-align:bottom}thead th:first-child{text-align:left}table.t td,table.t thead th{text-align:left}figure{margin:18px 0 22px}img{display:block;max-width:100%;height:auto}figcaption{font-size:14px;color:#56616e;margin-top:8px}.fw{overflow-x:auto}.note{margin:0 0 26px}.note h3{margin:14px 0 4px}ul{margin:0 0 8px;padding-left:22px}code{font:13.5px Consolas,Menlo,monospace;overflow-wrap:anywhere}nav{font-size:14.5px;margin:0 0 8px}nav a{display:inline-block;margin-right:14px;color:#1d5fb0;text-decoration:none;white-space:nowrap}li{margin-bottom:6px}.todo{background:#fdf1cf;color:#6b4e00;padding:1px 6px;border-radius:3px;white-space:nowrap}.box{background:#fdf8ea;border:1px solid #ecdcae;border-radius:4px;padding:10px 14px;margin:0 0 22px;font-size:15px}.st{white-space:nowrap;font-weight:600}.ok{color:#0b7a55}.part{color:#8a5a00}.no{color:#56616e}table.o td:last-child{white-space:nowrap}@media(max-width:600px){.fw img{max-width:none;width:760px}main{padding:24px 16px 60px}h1{font-size:24px}table.o{min-width:640px}table.w{min-width:560px}}@media print{main{max-width:none;padding:0}h2{break-after:avoid}figure,tr{break-inside:avoid}}'''
box = lambda t: f'<p class="box"><b>待补：</b>{t}</p>'

html = f'''<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>笼内填金属的二维 C60 网络：论文主线报告</title><style>{CSS}</style></head><body><main>
<h1>笼内填金属的二维 C₆₀ 网络：论文主线报告</h1><p class="sub">2026-12-25。七张主图：图 1、2 完成，图 3、4、5、7 画了已有数据，图 6 还没有数据。图中的灰色斜线和文中的 {TODO()} 表示这里等计算结果。</p>
<nav>{''.join(f'<a href="#{a}">{b}</a>' for a, b in NAV)}</nav>

<h2 id="s1">1 主线</h2>
<p><b>要回答的问题：</b>往二维 C₆₀ 网络的笼子里填金属，能不能在保住导电的同时压低导热，从而提高热电优值 ZT？</p>
<p>金属在笼内可能起两个作用：把电子给网络，以及在笼内晃动、散射传热的声子。第一个作用大部分已经算清；第二个作用还没有数据，论文最后能不能写“电、热输运解耦”取决于它。</p>
{table(['步骤', '要回答的问题', '目前的答案', '图', '状态'], [
    ['1 筛选', '哪些金属能留在笼里？', '30 种里 8 种：Li、Na、K、Rb、Cs 和 Ca、Sr、Ba', '1、2', OK],
    ['2 稳定性', '填金属对网络有什么影响？', 'qHP 明显更容易形成，qTP 几乎不变；主要原因是 qHP 的空能带更低', '2', OK],
    ['3 能带', '填多少时仍是半导体？', '填碱土金属 50%（qHP）和 100% 都有带隙；其余 ' + TODO(), '3', PART],
    ['4 电输运', '填充怎样改变功率因子（PF）？', 'qHP：n 型升高、p 型降低；qTP：填满与不填没有明确差别', '4', PART],
    ['5 振动', '金属在笼内够不够“软”？', 'Ba、Na、Cs 最软，最低 1.2–1.7 THz；完整声子谱 ' + TODO(), '5', PART],
    ['6 热导', '填金属能不能降低晶格热导 κ<sub>L</sub>？', TODO(), '6', NO],
    ['7 ZT', '哪种填充最好？', TODO() + ' 目前只知道 700 K 要 ZT ≈ 0.5，κ<sub>L</sub> 需降到约 5 W m⁻¹ K⁻¹', '7', NO],
], 't o')}
<p><b>填充率是结构，不是掺杂量。</b>0%、25%、50%、75%、100% 是五种不同的材料，每种都单独计算，并在各自最佳的载流子浓度下比较。</p>

<h2 id="s2">2 体系与计算设置</h2>
{table(['项目', 'qHP（准六方）', 'qTP（准四方）'], [
    ['每胞的笼数', '2', '1'],
    ['不填时的晶格常数 a / b（Å）', f"{num(float(FS['qHP', 'none', 0]['a_A']))} / {num(float(FS['qHP', 'none', 0]['b_A']))}", f"{num(float(FS['qTP2', 'none', 0]['a_A']))} / {num(float(FS['qTP2', 'none', 0]['b_A']))}"],
    ['笼间连接', 'x 方向 [2+2] 四元环；行与行之间为 C–C 单键', '两个方向都是 [2+2] 四元环'],
    ['弛豫的 k 网格', '4×3×1', '4×4×1'],
    ['比较填充率的金属', 'Ca、Ba（100% 另有 Sr）', 'Sr、Ca（100% 另有 Ba）'],
], 't w')}
<p>结构和能量用 PBE + D3(BJ)，截断能 520 eV；带隙用 HSE06。结合能以块体金属为零点，负值表示金属愿意留在笼里。功率因子由 BoltzTraP2 计算，片层厚度取 7 Å，并用两种弛豫时间 τ：固定值 10⁻¹⁴ s，以及按形变势理论逐个结构算出的值。后者只含声学声子散射，是上限。软件：VASP 6.4.3、BoltzTraP2。</p>

<h2 id="s3">3 图 1：两种网络、五种填充率、30 种金属</h2>
{fig(1, 'fig1_networks_and_filling', 'qHP 和 qTP 网络的结构、填充率示意和金属筛选结果', '(a, b) 每个笼都填 Sr 的 qHP 和 qTP 单层，上为俯视，下为侧视；虚线是晶胞。(c) 五种填充率下金属的排列，每个圆是一个笼。(d) 30 种金属的筛选结果。')}
{note('彩色粗线是笼与笼之间的键，qHP 为橙色，qTP 为绿色，全文配色相同。紫球是金属。(d) 中灰色表示金属不愿留在笼里，浅紫和深紫表示能留住，分别有 1 个和 2 个价电子。', [
    '<b>两种网络只差笼间怎么连。</b>所以把同一种金属放进两种网络，就能看出连接方式的作用。',
    '<b>金属不在笼心。</b>Sr 偏离笼心约 1.0 Å，偏向片层的一侧。',
    f"<b>30 种金属里只有 8 种留得住，都是碱金属和重碱土金属。</b>其中 Li 很勉强：在 qHP 中为 {num(B['Li', 'qHP'])} eV，在孤立笼和 qTP 中为 +{num(B['Li', 'iso'])} 和 +{num(B['Li', 'qTP2'])} eV。"])}
{box('(c) 中 25%、75% 和 qTP 的 50% 是计算的起始排列。弛豫后如果金属换了位置，要重画。')}

<h2 id="s4">4 图 2：谁能留在笼里，对网络有什么影响</h2>
{fig(2, 'fig2_binding_and_polymerisation', '结合能、电离代价和聚合能', '(a) 30 种金属在孤立笼、qHP、qTP 中的结合能。(b, c) 孤立笼中的结合能与电离代价的关系；实心含 D3 色散修正，空心不含。(d) 填金属引起的聚合能变化。(e) (d) 中 qHP 与 qTP 之差，虚线为能带估计。')}
{note('(b, c) 的横轴是“让金属失去价电子”的总代价：电离能之和加上块体金属的内聚能。(d) 中负值表示填金属后网络更容易由单个笼聚合而成。(e) 的虚线是把 1 或 2 个电子放进不填金属网络的空能带得到的估计。', [
    f"<b>过渡金属全部排除。</b>3d、4d 金属的结合能都是正值，从 +{num(B['Y', 'iso'], 1)}（Y）到 +{num(B['Ru', 'iso'], 1)} eV（Ru）；Mg、Be 也不行。",
    f"<b>能不能留住，看金属失去电子有多容易。</b>代价越低越稳定。qHP 中最稳的是 Ba（{num(B['Ba', 'qHP'])} eV），其次是 Sr（{num(B['Sr', 'qHP'])}）和 Ca（{num(B['Ca', 'qHP'])}）。",
    '<b>填金属让 qHP 更容易形成，对 qTP 几乎没有作用。</b>qHP 每个笼降低 0.54–0.69 eV（Ca、Sr、Ba）和 0.14–0.26 eV（碱金属），qTP 的变化都在 0.12 eV 以内。',
    f"<b>主要原因是 qHP 的空能带更低。</b>同样的电子放进 qHP 比放进 qTP 低 0.16 eV（1 个电子）或 0.50 eV（2 个电子）。这能解释 K、Rb、Cs 的全部差别，以及 Ca、Sr、Ba 的约 64–83%。Be、Mg 很难失去电子，没有这个效应。"])}

<h2 id="s5">5 图 3：填金属后是半导体还是金属</h2>
{fig(3, 'fig3_electron_counting_and_gaps', '不同填充率的能带和带隙', '(a–d) qHP 的能带：不填、Ca 50%、Ca 100%、Na 100%。(e, f) qTP 的能带：不填、Ca 100%。右上角是 PBE 带隙。(g, h) HSE06 带隙随填充率的变化。')}
{note('黑线是网络原有的满带，灰线是空带，紫线是接收金属电子的能带。PBE 会低估带隙，所以比较带隙时看 (g, h)。0.2 eV 虚线是筛选标准：带隙再小，高温下电子和空穴会同时导电，互相抵消热电势。', [
    '<b>电子刚好填满整条能带，就有带隙。</b>每条带装 2 个电子，每个 Ca 给 2 个。qHP 每胞两个笼：填一半时填满 1 条带，填满时填满 2 条带，两种都是半导体。',
    '<b>电子数相同，结果可以不同。</b>Na 100% 和 Ca 50% 每胞都是 2 个电子。Na 均匀分在两个相同的笼里，两条带都没有填满，是金属；Ca 只在其中一个笼里，两个笼不再相同，能带分开，出现带隙。',
    f"<b>填得越多，带隙越小。</b>qHP 从 {num(gap('qHP', 'none', 0))} eV 降到 {num(gap('qHP', 'Ca', 50))} / {num(gap('qHP', 'Ba', 50))} eV（50%，Ca / Ba），再到 {num(gap('qHP', 'Ca', 100))} / {num(gap('qHP', 'Sr', 100))} / {num(gap('qHP', 'Ba', 100))} eV（100%，Ca / Sr / Ba）。qTP 从 {num(gap('qTP2', 'none', 0))} 降到 {num(gap('qTP2', 'Ca', 100))} / {num(gap('qTP2', 'Sr', 100))} / {num(gap('qTP2', 'Ba', 100))} eV。",
    '<b>Ca、Sr 在两种网络中都过线。</b>Ba 在 qHP 中刚好在线上，在 qTP 中不过线。',
    f'<b>Ca 50% 的紫色能带几乎是平的，</b>宽度只有约 {FLAT:.0f} meV。空穴在平带里几乎不移动，所以它的 p 型功率因子接近零（图 4c）。'])}
{box('25%、75%（两种网络）和 qTP 的 50%。这些结构每胞的电子数也是偶数，可能有带隙，但要算过才知道。注意：已准备的任务对 25%、75% 只算 PBE，图 (g, h) 需要的 HSE06 带隙要另补。')}

<h2 id="s6">6 图 4：填金属对功率因子的影响</h2>
{fig(4, 'fig4_power_factor', '功率因子随载流子浓度、填充率和弛豫时间的变化', '300 K。(a, b) 功率因子随载流子浓度的变化，x、y 为输运方向。(c, d) 每种结构在各自最佳浓度下的功率因子；实心为 n 型，空心为 p 型，竖线是两种 HSE 修正之间的范围。(e) 形变势。(f) 两种弛豫时间下的功率因子。(a–d) 用 τ = 10⁻¹⁴ s。')}
{note('功率因子 PF 越高，电学性能越好。(e) 的形变势表示晶格伸缩时带边移动多少，越小，电子被声学声子散射得越弱。(f) 中空心点是固定 τ，实心点是形变势给出的 τ，两者之间的距离反映 τ 带来的不确定性。(e, f) 中 qHP n 型沿 x，其余沿 y。', [
    f"<b>qHP：n 型变好，p 型变差。</b>n 型从 {pf('qHP', 'none', 0, 'n')} 升到 13–17；p 型从 {pf('qHP', 'none', 0, 'p')} 降到 6–12，50% 时接近零（单位 μW cm⁻¹ K⁻²）。",
    f"<b>qTP：填满后没有明确变化。</b>p 型 Sr 100% 为 {pf('qTP2', 'Sr', 100, 'p')}，不填为 {pf('qTP2', 'none', 0, 'p')}，范围重叠。(b) 只画了其中一种 HSE 修正，换另一种时不填的反而略高，所以不能据此说填 Sr 更好。",
    f"<b>哪种网络更好，取决于弛豫时间和载流子类型。</b>固定 τ 时 qTP 的 p 型略高；换成形变势的 τ，n 型仍是 qHP 高：满填 Ca、Ba@qHP 为 {span(float(FS['qHP', 'Ca', 100]['PF_n_300K_DPT_min']), float(FS['qHP', 'Ba', 100]['PF_n_300K_DPT_max']))}，而 Sr、Ca@qTP 的 n 型（沿 x，E1 ≈ −3.5 eV，最可信的方向）只有 {span(float(FS['qTP2', 'Ca', 100]['PF_n_300K_DPT_min']), float(FS['qTP2', 'Sr', 100]['PF_n_300K_DPT_max']))}；不填的 qTP 为 {two(DP, ('qTP2_pristine', '300', 'p', 'y'), 'PF_uW_cmK2', 0)}（p 型）和 {two(DP, ('qTP2_pristine', '300', 'n', 'y'), 'PF_uW_cmK2', 0)}（n 型）。p 型不同：qHP 不填为 {span(float(FS['qHP', 'none', 0]['PF_p_300K_DPT_min']), float(FS['qHP', 'none', 0]['PF_p_300K_DPT_max']))}，Sr@qTP 为 {span(float(FS['qTP2', 'Sr', 100]['PF_p_300K_DPT_min']), float(FS['qTP2', 'Sr', 100]['PF_p_300K_DPT_max']))}（E1 仅 0.97 eV，上限），Ca@qTP 的形式值 {span(float(FS['qTP2', 'Ca', 100]['PF_p_300K_DPT_min']), float(FS['qTP2', 'Ca', 100]['PF_p_300K_DPT_max']))} 来自 E1 0.28 eV，是模型失效的信号，不能当预测。",
    '<b>填 Ca、Ba 减弱了 qHP 中电子受到的散射。</b>n 型的形变势从 2.98 降到 1.29 和 1.16 eV，按形变势计算的功率因子因此提高约 20 倍。',
    '<b>qTP 中 Sr、Ca 的 n 型沿 x 更可信，p 型沿 y 的 E1 很小。</b>E1(e) = −3.50（Sr）/ −3.47（Ca）eV 给出 τ ≈ 1.2–1.4×10⁻¹³ s、PF 113–162；p 型沿 y 的 E1 只有 +0.97（Sr）/ +0.28（Ca）eV，τ 被 1/E1² 放大到 2–25 ps，PF 只能当形式上限。Sr 在拉伸下 PBE 带边重叠（x +1%、y +0.5%、y +1%），Ca 始终有隙；输运用未应变能带。',
    '<b>形变势的结果是上限。</b>它没有计入极性光学声子、无序和极化子，正文应同时给出两种 τ 的结果。'])}
{filling_table()}
<p>PF 单位 μW cm⁻¹ K⁻²，300 K，取各自最佳的载流子浓度和方向。结合能用更密的 k 网格重算，与图 2 相差约 0.01 eV。“未安排”表示还没有准备应变计算，等前几列的结果出来再决定算不算。Sr、Ca@qTP 的 p 型 DPT 值沿 y，E1 只有 0.97 / 0.28 eV，是 1/E1² 放大的声学声子上限，不能当预测；其 n 型沿 x 的 126–162 / 113–147 更可信。Ba@qHP 50% 的 DPT 仍未算。</p>
{box('(c, d) 的部分填充结构；(e, f) 的 Sr、Ca@qTP 100% 和 Ba@qHP 50%。其中 Sr、Ca@qTP 最关键，它们决定 qTP 是否仍然领先。')}

<h2 id="s7">7 图 5：金属在笼内的振动</h2>
{fig(5, 'fig5_metal_vibrations_and_phonons', '金属在 qHP / qTP 笼内的振动频率和待补的声子谱', '(a) 金属的振动频率，计算时固定碳笼，只让金属动：空心为 qHP（每胞 2 个金属，6 个模式），实心为 qTP2（每胞 1 个金属，3 个模式）。(b, c) 不填金属和最佳填充结构的声子谱。(d) 按元素投影的声子态密度。')}
{note('每个点是一个振动模式；qHP 每胞两个金属共 6 个模式，qTP2 每胞一个金属共 3 个模式，频率接近的点会重叠。频率越低，金属在笼里越“软”。', [
    f"<b>Ba 最软，Ca 最硬。</b>qHP：Ba {fr('Ba')}，Na {fr('Na')}，Cs {fr('Cs')}，Sr {fr('Sr')}，Ca {fr('Ca')} THz；qTP2：Ba {fr('Ba', 'qTP2')}，Sr {fr('Sr', 'qTP2')}，Ca {fr('Ca', 'qTP2')} THz。qTP2 的金属模式比 qHP 软 0.3–0.5 THz。",
    '<b>偏离笼心不等于软。</b>Ca 偏离 1.08 Å 却最硬，因为它贴着笼壁；Cs 几乎在笼心，却很软。决定频率的是金属与笼壁结合得多紧。',
    '<b>面内软、面外硬。</b>三个金属都是两个面内模式最低、一个面外模式最高；Ba 在 qTP2 中的两个面内模式是 0.83/0.85 THz 的近简并双峰，方向偏离 x/y 约 27°。',
    '<b>为什么看低频：</b>晶格传热通常主要靠低频声子。金属的振动落在低频区，才有机会散射它们。Ba 既软又最稳定，但它的带隙处在临界（图 3g）；Sr@qTP 带隙 0.34 eV 且 1.36 THz，是另一个候选。',
    '<b>金属的位置是稳定的，</b>所有频率都是实数；但这只说明局部稳定，完整声子谱仍需计算。'])}
{box('(b–d) 需要完整的声子计算，能看出金属振动是否真的与传热的声子混合。qTP2 中 Sr、Ca、Ba 的频率已加入 (a)（第 8 轮）。')}

<h2 id="s8">8 图 6：晶格热导</h2>
{fig(6, 'fig6_lattice_thermal_conductivity', '晶格热导的四个待补小图', '计划的内容。(a) κ<sub>L</sub> 随温度的变化。(b) 300 K 的 κ<sub>L</sub> 随填充率的变化。(c) κ<sub>L</sub> 按声子频率的累积。(d) 声子寿命。')}
{note('这张图还没有数据，拿到结果后按下面的思路写。', [
    '<b>(a, b) 填金属后 κ<sub>L</sub> 降了没有，降多少。</b>这是全文的关键，必须与同一网络不填金属的结果比较。',
    '<b>(c) 降的是哪些频率。</b>如果减少的部分集中在金属振动的频率附近（qHP 中 Ba 为 1.2–3.1 THz），说明与金属的晃动有关。',
    '<b>(d) 为什么降。</b>同一频率的声子寿命变短，说明金属加强了散射；寿命不变而 κ<sub>L</sub> 降低，则主要是声子速度变慢。',
    '<b>如果 κ<sub>L</sub> 没有降，</b>论文改为强调稳定性规律和电子结构，标题不用“解耦”。'], '每个小图要回答什么')}
{box('全部四个小图。输入文件还没有准备，建议先算不填金属的 qHP 和 qTP：无论最后选哪种结构，都需要它们作对照。')}

<h2 id="s9">9 图 7：ZT 和总结</h2>
{fig(7, 'fig7_zt_and_map', '假设热导率下的 ZT 和待补的总结图', '(a) 700 K 的 ZT 随假设的 κ<sub>L</sub> 的变化，τ = 10⁻¹⁴ s。(b) 各结构的 ZT 随温度的变化。(c) 总结图：填金属后 κ<sub>L</sub> 和 PF 相对于不填时的比值。')}
{note('(a) 的功率因子和电子热导是算出来的，κ<sub>L</sub> 是假设值，用来判断热导要低到多少才够。(c) 的虚线表示 PF 与 κ<sub>L</sub> 同比例变化；点落在虚线上方，说明填金属有好处（电子热导远小于 κ<sub>L</sub> 时成立）。', [
    f"<b>要让 700 K 的 ZT 达到约 0.5，κ<sub>L</sub> 需要降到约 5 W m⁻¹ K⁻¹。</b>此时 Sr@qTP 100% 的 ZT 为 {two(ZT, ('Sr_qTP2', '700', 'p', 'y'), 'ZT_kappaL_5', 2)}，Ba@qHP 100% 只有 {two(ZT, ('Ba_qHP', '700', 'n', 'x'), 'ZT_kappaL_5', 2)}。",
    '<b>固定 τ 时，只要 κ<sub>L</sub> 相同，填满并不比不填好。</b>qTP 中两者接近，qHP 中填满的还略低。按这个 τ，填金属的好处只能来自 κ<sub>L</sub> 降低，这正是图 6 要回答的。',
    f"<b>τ 的影响很大。</b>同样取 κ<sub>L</sub> = 5，Ba@qHP 100% 用形变势的 τ 时 ZT 为 {two(DP, ('Ba_qHP', '700', 'n', 'x'), 'ZT_kappaL_5', 1)}。这是上限，没有画进图里。"])}
{box('(b, c) 等图 4 的部分填充结果和图 6 的 κ<sub>L</sub>。(c) 会给出全文结论：哪种填充最靠左上方，哪种就最好。')}

<h2 id="s10">10 引用时的限制</h2>
<ul><li><b>现在不能说哪种填充率最好。</b>qHP 只算了 0%、50%、100%，qTP 只算了 0% 和 100%。</li>
<li><b>功率因子的绝对值不可靠。</b>两种 τ 的结果相差几倍到一百多倍，其中一种是假设，另一种是上限。功率因子还与 7 Å 的厚度约定有关。</li>
<li><b>Ba 的带隙处在临界。</b>qHP 中 0.20 eV 正好在标准线上，HSE06 的 k 网格也较粗，不宜写“通过筛选”。</li>
<li><b>半导体结构仍需要额外的载流子</b>（约 10¹³ cm⁻²，例如用栅压），才能达到图中的最佳功率因子。填充率本身不提供这些载流子。</li>
<li><b>“给出几个电子”是按价电子数和能带填充判断的，</b>还没有用电荷分析（Bader）验证。</li>
<li><b>图 2b 中含 D3 的 K、Rb、Cs 不严格单调，</b>去掉 D3 后单调，正文要写明。</li>
<li><b>图 5a 固定了碳笼，</b>不能代替完整的声子谱，也不能直接推出热导率会降低。</li></ul>

<h2 id="s11">11 待补清单</h2>
{table(['图', '缺什么', '从哪里来'], [
    ['1c', '部分填充结构弛豫后的排列', '任务 09–18'],
    ['3g、3h', 'qTP 50% 的 HSE06 带隙', '任务 09、10'],
    ['3g、3h', '25%、75% 的 HSE06 带隙', '任务 11–18 只算 PBE；HSE06 要另准备输入'],
    ['4c、4d', '25%、75% 和 qTP 50% 的功率因子', '任务 09–18 的密网格结果'],
    ['4e、4f', 'Ba@qHP 50% 的形变势', '任务 08（输入已备好）'],
    ['5b–d、6', '完整声子谱和晶格热导', '还没有输入；先算不填金属的 qHP、qTP'],
    ['7b、7c', 'ZT 随温度的变化、总结图', '图 4 和图 6 完成后合成'],
], 't w')}
<p>任务 01–05 已完成（第 8 轮，<code>calculations/round8_2026-12-26/</code>）：Sr、Ca@qTP 的形变势和 qTP2 的金属振动已并入图 4、图 5 和第 6 节表格。任务 06、07（Ba 50% 的另外两种排列）在 ALGO = Normal 下电子发散（约 10⁸ eV；BRMIX / Sub-Space-Matrix is not hermitian），已停止并保留原始输出，改用 1b_scf_algo_all 重试；任务 08（Ba@qHP 50% 形变势）待算。任务 09–18 在任务包 2，先试跑 17 和 09。</p>

<h2 id="s12">12 文件</h2>
{table(['内容', '位置'], [
    ['整图（矢量 PDF 和 600 dpi PNG）', '<code>figures/paper/combined/</code>'],
    ['单个小图', '<code>figures/paper/panels/</code>'],
    ['每个小图的数据（CSV，可导入 Origin）', '<code>figures/paper/data/</code>'],
    ['英文图注', '<code>figures/paper/README.md</code>'],
    ['作图脚本', '<code>figures/make_paper_figures.py</code>'],
    ['本报告的脚本', '<code>report/make_paper_report.py</code>'],
    ['填充率数据表（带隙、功率因子）', '<code>calculations/filling_series_2026-12-25/data/filling_series.csv</code>'],
    ['全部计算结果的总报告', '<code>report/project_report.html</code>'],
], 't')}
</main></body></html>'''
open(f'{HERE}/paper_report.html', 'w').write(html); print('report/paper_report.html', round(len(html) / 1e6, 2), 'MB')
