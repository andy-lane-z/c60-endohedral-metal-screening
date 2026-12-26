#!/usr/bin/env python3
"""Outline report of the paper for J. Phys. Chem. Lett.: main line, title, abstract, paragraphs, figures with captions and meaning, rules of the journal, missing data.

usage (from anywhere):  python3 figures/make_paper_figures.py && python3 figures/make_si_figures.py && python3 report/make_paper_report.py    ->  report/paper_report.html

Captions are read from figures/paper/README.md, numbers in tables and text from the data files.
"""
import base64, csv, html as H, io, os, re
from decimal import ROUND_HALF_UP, Decimal
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); C = f'{ROOT}/calculations'; P = f'{ROOT}/figures/paper'
rows = lambda p: list(csv.DictReader(open(p)))
FS = {(r['network'], r['metal'], int(r['filling_pct'])): r for r in rows(f'{C}/filling_series_2026-12-25/data/filling_series.csv')}
B = {}
for r in rows(f'{ROOT}/figures/data/fig2_binding_energy_series.csv'): B.setdefault(r['metal'], {})[r['host']] = float(r['binding_eV'])
EB = f'{C}/empty_band_prediction_2026-12-26/data'
OV = {(r['network'], r['metal'], int(r['filling_pct'])): r for r in rows(f'{EB}/band_overlap.csv')}; HF = {(r['network'], r['metal']): r for r in rows(f'{EB}/half_filling.csv')}; HS = rows(f'{EB}/hse_check.csv')
AD = {float(r['electrons_per_cage']): float(r['qHP_minus_qTP2_eV']) for r in rows(f'{EB}/added_electrons.csv')}; RB = {r['metal']: float(r['DFT_qHP_minus_qTP_eV']) for r in rows(f'{C}/polymerisation_rigid_band_2026-12-25/data/rigid_band.csv')}
E1 = rows(f'{P}/data/fig2f_coupling_qHP.csv') + rows(f'{P}/data/fig2g_coupling_qTP2.csv'); CA = {(r['network'], r['metal'], r['carrier']): r for r in rows(f'{P}/data/fig4b_causes_qHP.csv') + rows(f'{P}/data/fig4e_causes_qTP2.csv')}
ZT = {(r['structure'], r['relaxation_time'], int(r['kappa_L_W_mK'])): (float(r['ZT_min']), float(r['ZT_max'])) for r in rows(f'{P}/data/fig5b_ZT.csv')}

num = lambda x, d=2: str(Decimal(str(round(x, 8))).quantize(Decimal(1).scaleb(-d), ROUND_HALF_UP)).replace('-', '−')
span = lambda a, b, d=0: num(a, d) if num(a, d) == num(b, d) else f'{num(a, d)}–{num(b, d)}'
gap = lambda n, m, q: float(FS[n, m, q]['gap_HSE_eV']); pf = lambda n, m, c, tau='_DPT': [float(FS[n, m, 100 if m != 'none' else 0][f'PF_{c}_300K{tau}_{k}']) for k in ('min', 'max')]; times = lambda n, m, c, d=0: span(*sorted(DP[f'{m}_{n}', h, c, WAY[n, 1][c]] / DP[f'{n}_pristine', h, c, WAY[n, 0][c]] for h in ('rigid', 'hsek')), d)
mev = lambda ks: span(min(1000 * float(OV[k]['rms_taken_eV']) for k in ks), max(1000 * float(OV[k]['rms_taken_eV']) for k in ks)); rel = lambda ks: span(*[f(100 * float(OV[k]['rms_taken_eV']) / float(OV[k]['width_empty_eV']) for k in ks) for f in (min, max)])
rms = lambda key, net=None, c=None: (lambda v: (sum(x * x for x in v) / len(v)) ** 0.5)([float(r[key]) - float(r['calculated_eV']) for r in E1 if (net is None or r['network'] == net) and (c is None or r['carrier'] == c)])
FULL = [k for k in OV if k[2] == 100]; Q, T = [k for k in FULL if k[0] == 'qHP'], [k for k in FULL if k[0] == 'qTP2']; AE = [k for k in Q if k[1] in ('Ca', 'Sr', 'Ba')]; ALK = [k for k in Q if k not in AE]
DP = {(r['system'], r['hse_treatment'], r['carrier'], r['direction']): float(r['PF_uW_cmK2']) for r in rows(f'{C}/transport_dpt_2026-12-25/data/dpt_summary.csv') if r['T_K'] == '300'}
WAY = {('qHP', 0): dict(n='x', p='y'), ('qHP', 1): dict(n='x', p='y'), ('qTP2', 0): dict(n='y', p='x'), ('qTP2', 1): dict(n='x', p='y')}          # better direction of each structure, as in Fig. 4
TODO = lambda t='待补': f'<span class="todo">{t}</span>'
NW = lambda t: f'<span class="nw">{t}</span>'
OK, PART, NO = '<span class="st ok">完成</span>', '<span class="st part">部分完成</span>', '<span class="st no">未做</span>'


def table(head, body, cls='t', first=True):
    h = ''.join(f'<th scope="col">{x}</th>' for x in head); b = ''.join('<tr>' + ''.join(f'<th scope="row">{x}</th>' if i == 0 and first else f'<td>{x}</td>' for i, x in enumerate(r)) + '</tr>' for r in body)
    return f'<div class="tw"><table class="{cls}"><thead><tr>{h}</tr></thead><tbody>{b}</tbody></table></div>'


def img(path, alt, width=1800, cls='fw'):
    """embedded picture: PNG or JPEG, whichever is smaller"""
    im = Image.open(path).convert('RGB'); im = im.resize((width, round(width * im.height / im.width)), Image.LANCZOS); a, b = io.BytesIO(), io.BytesIO(); im.save(a, 'PNG', optimize=True); im.save(b, 'JPEG', quality=92, subsampling=0); k, s = ('png', a) if len(a.getvalue()) <= len(b.getvalue()) else ('jpeg', b)
    return f'<div class="{cls}"><img src="data:image/{k};base64,{base64.b64encode(s.getvalue()).decode()}" alt="{H.escape(alt)}" width="{im.width}" height="{im.height}"></div>'


def md(t):
    t = H.escape(t).replace('*k*B*T*', '<i>k</i><sub>B</sub><i>T</i>').replace('*C*₂D', '<i>C</i><sub>2D</sub>').replace('κL', 'κ<sub>L</sub>'); t = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', t); return re.sub(r'\*(.+?)\*', r'<i>\1</i>', t)


CAP = {m[1]: m[0] for m in re.findall(r'^(\*\*Figure (S?\d)\.\*\* .+)$', open(f'{P}/README.md').read(), re.M)}; assert set(CAP) == set('12345') | {f'S{i}' for i in range(1, 9)}


def fig(n, name, alt, see, mean, wait=''):
    return (f'<figure>{img(f"{P}/{name}.png", alt)}<figcaption lang="en">{md(CAP[str(n)])}</figcaption></figure><h3>怎么看</h3><p>{see}</p><h3>含义</h3><ul>' + ''.join(f'<li>{x}</li>' for x in mean) + '</ul>' + (f'<p class="box"><b>待补：</b>{wait}</p>' if wait else ''))


ABSTRACT = ('Metal atoms in the cages of two-dimensional C60 networks open a route to new semiconductors, but each filled network is usually treated as a separate case. '
            f'Density functional theory screening of 30 metals shows that much of its behavior follows from the empty network. Only the alkali metals and Ca, Sr, and Ba stay in the cages. Their valence electrons enter empty bands that keep their shape within {num(min(1000 * float(OV[k]["rms_taken_eV"]) for k in FULL), 0)}–{num(max(1000 * float(OV[k]["rms_taken_eV"]) for k in FULL), 0)} meV. '
            'These bands tell which network the metal stabilizes, at which electron counts a gap can open, and how strongly new band edges couple to acoustic phonons. '
            f'Filling is not doping: one electron per cage gives a metal when all cages are equal but a {num(gap("qHP", "Ca", 50), 1)} eV gap when Ca fills every second row. With acoustic phonon scattering, the better carrier type reverses in both networks. Electron counting on the empty network thus guides the choice of metal and network.')
WORDS = len(re.findall(r'\S+', ABSTRACT)); assert WORDS <= 150, WORDS
PLAN = [('1', '引言：二维 C₆₀ 网络和内嵌金属的 C₆₀ 都已有实验；往笼里放金属是调控网络的自然办法；已有计算只看了少数几种原子，每个结构都当作新材料', '—', 230), ('2', '引言：缺一条规则。金属的电子去了哪里？能不能从空网络推出填充后的性质？本文用 30 种金属、两种网络来回答。<b>这里不写结果</b>', '—', 170),
        ('3', '哪些金属留在笼里，代价和收益各是多少', '1', 280), ('4', '电子住进空网络已有的能带；Be、Mg 是反例', '2a–d，S2，S3', 320), ('5', '同样的电子在 qHP 中能量更低，所以金属更偏爱 qHP', '2e', 200), ('6', '填充不是掺杂：电子数相同，排列不同，结果不同；与 <i>J. Phys. Chem. C</i> 2026 那篇的分歧在这里讨论', '3，S4，S7', 400),
        ('7', '新带边受的散射可以从空网络预测；载流子类型反转', '2f–g，4，S5，S6', 450), ('8', '剩下的问题是热；给出 ZT 达到 1 所需的晶格热导', '5，S8', 250), ('9', '结论：三条规则、适用范围、下一步实验', '—', 220), (NW('方法'), 'Computational Methods（全文唯一允许的小标题），放在正文末尾', '—', 350)]
CSS = '''*{box-sizing:border-box}body{margin:0;background:#fff;color:#1c2126;font:16px/1.75 "Noto Sans CJK SC","Source Han Sans SC","PingFang SC","Microsoft YaHei",sans-serif}main{max-width:980px;margin:0 auto;padding:40px 24px 80px}h1{font-size:28px;line-height:1.35;margin:0 0 8px}h2{font-size:21px;margin:48px 0 12px;padding-top:16px;border-top:1px solid #d9dde1}h3{font-size:16.5px;margin:22px 0 4px}p{margin:0 0 12px}.sub{color:#5c656e;margin-bottom:20px}.tw{overflow-x:auto;margin:12px 0 18px}table{border-collapse:collapse;width:100%;font-size:14.5px;font-variant-numeric:tabular-nums}th,td{padding:7px 10px;border-bottom:1px solid #e1e5e8;text-align:right;vertical-align:top}th[scope=row]{text-align:left;font-weight:400}thead th{background:#dbe8f5;border-bottom:0;font-weight:600;vertical-align:bottom}thead th:first-child,table.t td,table.t thead th{text-align:left}figure{margin:18px 0 14px}img{display:block;max-width:100%;height:auto}figcaption{font-size:14px;line-height:1.6;color:#5c656e;margin-top:8px}figcaption b{color:#1c2126}.fw,.fs{overflow-x:auto}ul,ol{margin:0 0 10px;padding-left:22px}li{margin-bottom:6px}code{font:13.5px Consolas,Menlo,monospace;overflow-wrap:anywhere}nav{font-size:14.5px;margin:0 0 18px}nav a{display:inline-block;margin-right:14px;white-space:nowrap}a{color:#1f62a5;text-decoration:none}a:hover{text-decoration:underline}.todo{background:#fdf1cf;color:#6b4e00;padding:1px 6px;border-radius:3px;white-space:nowrap}.box{background:#fdf8ea;border:1px solid #ecdcae;border-radius:4px;padding:10px 14px;margin:0 0 22px;font-size:15px}.warn{background:#fbeeec;border:1px solid #e6bdb8;border-radius:4px;padding:12px 16px;margin:0 0 22px;font-size:15px}.warn p:last-child,.key p:last-child{margin:0}.key{background:#eef4fa;border-left:4px solid #12406f;padding:12px 16px;margin:0 0 20px}.nw{white-space:nowrap}.st{white-space:nowrap;font-weight:600}.ok{color:#0b7a55}.part{color:#8a5a00}.no{color:#5c656e}.en{background:#f6f7f8;border-radius:4px;padding:12px 16px;margin:0 0 14px;font-size:15px;line-height:1.65}details{border-bottom:1px solid #e1e5e8;padding:8px 0}summary{cursor:pointer}details figure{margin:12px 0}.sw{display:inline-block;width:12px;height:12px;border-radius:2px;margin-right:5px;vertical-align:-1px}@media(max-width:600px){.fw img{max-width:none;width:760px}main{padding:24px 16px 60px}h1{font-size:24px}table.o{min-width:640px}table.w{font-size:14px}table.w th,table.w td{padding:6px 6px}}@media print{main{max-width:none;padding:0}h2{break-after:avoid}figure,tr{break-inside:avoid}}'''
NAV = [('s1', '1 主线'), ('s2', '2 题目和摘要'), ('s3', '3 段落安排'), ('s4', '4 图 1'), ('s5', '5 图 2'), ('s6', '6 图 3'), ('s7', '7 图 4'), ('s8', '8 图 5'), ('s9', '9 TOC 图和 SI'), ('s10', '10 与已有工作的关系'), ('s11', '11 投稿规范'), ('s12', '12 引用时的限制'), ('s13', '13 待补清单'), ('s14', '14 文件')]
L = lambda u, t: f'<a href="{u}">{t}</a>'; doi = lambda d, t: L(f'https://doi.org/{d}', t); GUIDE, AI, TOCG = 'https://researcher-resources.acs.org/publish/author_guidelines?coden=jpclcd', 'https://researcher-resources.acs.org/publish/aipolicy', 'https://pubsapp.acs.org/paragonplus/submission/toc_abstract_graphics_guidelines.pdf'
dDFT = lambda ms: (lambda v: span(min(v), max(v), 2))([-RB[m] for m in ms]); ztr = lambda s, t, k, d=1: span(*ZT[s, t, k], d)

html = f'''<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>空网络的能带预测填充后的行为：JPCL 论文主线报告</title><style>{CSS}</style></head><body><main>
<h1>空网络的能带预测填充后的行为</h1><p class="sub">笼内填金属的二维 C₆₀ 网络，J. Phys. Chem. Lett. 论文主线报告，2026-12-26。图 1、2、4 完成；图 3、5 的灰色斜线等计算结果。结构图全部由 VESTA 画出。</p>
<nav>{''.join(f'<a href="#{a}">{b}</a>' for a, b in NAV)}</nav>
<div class="warn"><p><b>投稿前必须先处理：</b>ACS 不允许用生成式 AI 制作代表研究结果的图、数据分析或结果解读，TOC 图也不能由 AI 生成。本报告的图、“空能带”分析和主线都有 AI 参与，不能直接投。做法见第 11 节。</p></div>

<h2 id="s1">1 主线</h2>
<div class="key"><p><b>一句话：</b>往笼里放金属，只是给网络加电子；电子住进的是空网络本来就有的能带。所以看空网络，就能预先知道哪种网络更受益、填几个电子时可能有带隙、新带边的载流子受多强的散射。</p></div>
<h3>思路怎么拔高</h3>
{table(['', '原来', '现在'], [
    ['要回答的问题', '哪种金属、哪种填充率的 ZT 最高？', '填充后的性质，能不能从空网络直接读出来？'],
    ['文章结构', '筛选 → 带隙 → 功率因子 → 热导 → ZT，逐项报数据', '一条规律，多项独立检验，外加一个反例'],
    ['没有晶格热导时', '没有结论', '仍可成文，图 5 移到 SI'],
    ['能预测什么', '只说明算过的结构', '给出可检验的预测，例如 qTP2 填一半时的带隙'],
], 't w')}
<p>这样改也是期刊的要求：JPCL 不收“主要是报告数据”或“器件性能评估”的文章，理论文章要对实验上存在的体系给出新的物理认识。</p>
<h3>五个论断和证据</h3>
{table(['论断', '证据', '图', '状态'], [
    ['只有容易失去电子的金属留在笼里', '30 种里 8 种：碱金属和 Ca、Sr、Ba', '1', OK],
    ['电子住进空网络已有的能带', f'能带形状只差 {mev(FULL)} meV；Be、Mg 不交出电子，网络的能带就仍然空着', NW('2a–d'), OK],
    ['所以空网络能预测填充后的行为', f'哪种网络更受益：预测 {num(-AD[2.0])} eV，DFT {dDFT(["Ca", "Sr", "Ba"])} eV。带边的形变势：误差 {num(rms("expected_from_empty_bands_eV"))} eV，不用这个规律时 {num(rms("edges_of_empty_network_eV"))} eV', NW('2e–g'), OK],
    ['填充不是掺杂', f'同样每胞 2 个电子：Na 填满是金属，Ca 填一半有 {num(gap("qHP", "Ca", 50))} eV 带隙', '3', PART],
    ['擅长导电的载流子类型反转', f'qHP 的电子变好（Ca {times("qHP", "Ca", "n")} 倍，Ba {times("qHP", "Ba", "n")} 倍），空穴变差；qTP2 相反', '4', OK],
], 't o')}

<h2 id="s2">2 题目和摘要</h2>
<h3>题目（建议用第一个）</h3>
<ol lang="en"><li><b>The Empty Bands of Two-Dimensional Fullerene Networks Predict Their Stability and Transport after Metal Filling</b></li><li>Electron Counting Links Stability, Band Gap, and Carrier Scattering in Metal-Filled Fullerene Networks</li><li>Filling Is Not Doping: Electron Counting in Metal-Filled Two-Dimensional Fullerene Networks</li></ol>
<p>第一个直接说出新认识，不含“first、novel、study”等期刊要求避开的词。第三个更抓人，但只覆盖图 3。</p>
<h3>摘要草稿（{WORDS} 词，上限 150 词）</h3>
<p class="en" lang="en">{ABSTRACT.replace('C60', 'C<sub>60</sub>')}</p>
<p>数字都来自现有数据。请用自己的话重写后再用（见第 11 节）。</p>
<h3>投稿信要写的四点</h3>
{table(['要点', '可以写什么'], [
    ['意义', '二维 C₆₀ 网络已经合成；给出一条不用逐个计算就能挑选填充金属的规则'],
    ['新的物理认识', '填充后的稳定性、带隙和散射来自同一组空能带；部分填充时，起作用的是金属的排列，不是电子的平均数'],
    ['原创性', '30 种金属、两种网络放在一起比较；笼内填金属的网络此前没有散射和热电的计算（截至目前的检索）'],
    ['时效', '2026 年刚有论文认为“填满可以代表部分填充”，本文的结果与此不同'],
], 't w')}
<p>栏目建议选 Physical Insights into Materials and Molecular Properties。</p>

<h2 id="s3">3 段落安排</h2>
{table(['段', '写什么', '图', NW('约多少词')], [[a, b, c, str(d)] for a, b, c, d in PLAN], 't o')}
<p>合计约 {sum(d for *_, d in PLAN)} 词（期刊建议 1500–4000 词）。正文不加小标题；引言不超过两段，不写结果；结论写在最后一段。</p>

<h2 id="s4">4 图 1：哪些金属留在笼里</h2>
{fig(1, 'fig1_which_metals_stay', 'Ba@qHP 和 Sr@qTP2 的结构、30 种金属的结合能表、结合能对内聚能', '(a, b) 是弛豫后的真实结构，彩色球是金属。(c) 按元素周期表排列，彩色格子表示留得住。(d) 横轴是把一个原子从块体金属里拿出来的代价；点离虚线越远，说明进笼后得到的能量越多。', [
    f'<b>30 种里只有 8 种留得住。</b>最稳的是 Ba（{num(B["Ba"]["qHP"])} eV），其次是 Sr（{num(B["Sr"]["qHP"])}）和 Ca（{num(B["Ca"]["qHP"])}）；Li 只有 {num(B["Li"]["qHP"])} eV，很勉强。',
    '<b>光看进笼的收益不够。</b>Y 的收益（3.9 eV）比 Ba（3.5 eV）还大，但块体 Y 的内聚能高得多，所以留不住。',
    '<b>留得住的都是容易失去电子的金属。</b>这就引出下一个问题：电子去了哪里？'])}

<h2 id="s5">5 图 2：电子住进空网络已有的能带</h2>
{fig(2, 'fig2_empty_bands_predict', '填充后的能带与空网络能带的重叠、电子偏爱的网络、形变势的预测', '(a–d) 灰线是空网络的能带，彩线是填金属后的能带，两者重合就说明能带没有变。(e) 灰线只由空网络算出，符号是填金属后的 DFT 结果。(f, g) 点落在对角线上表示预测准确；浅灰点是不用这个规律时的结果。', [
    f'<b>qTP2 中几乎完全重合，</b>误差只有带宽的 {rel(T)}%。qHP 中 Na、Cs 为 {rel(ALK)}%，Ca、Sr、Ba 为 {rel(AE)}%，只能说半定量，正文要写明。',
    f'<b>金属偏爱 qHP，主要因为 qHP 的空能带更低。</b>每笼 2 个电子时，空能带给出 {num(-AD[2.0])} eV，DFT 为 {dDFT(["Ca", "Sr", "Ba"])} eV。Be、Mg 不交出电子，也就没有这种偏爱。',
    f'<b>新带边的散射也能预测。</b>形变势的误差从 {num(rms("edges_of_empty_network_eV"))} 降到 {num(rms("expected_from_empty_bands_eV"))} eV（qTP2 为 {num(rms("expected_from_empty_bands_eV", "qTP2"))}，qHP 为 {num(rms("expected_from_empty_bands_eV", "qHP"))}）。qHP 的空穴除外，预测没有改善。'])}

<h2 id="s6">6 图 3：填充不是掺杂</h2>
{fig(3, 'fig3_filling_is_not_doping', 'Na 填满和 Ca 填一半的结构、能级、能带，以及带隙随填充率的变化', '上下两行每胞都有 2 个金属电子，只是金属的排列不同。(b, e) 是只含两个能级的模型。(c, f) 粗彩线是接收电子的两条带。(g, h) 汇总 HSE06 带隙，虚线 0.2 eV 是筛选标准。', [
    '<b>两个笼相同，就没有带隙。</b>qHP 的对称性让两条带在布里渊区边界重合；每胞 2 个电子只能把这一对带填满一半。',
    f'<b>两个笼不同，带隙就出现。</b>Ca 只填一半的笼时，按模型，填 Ca 的笼能级更低，两个电子都住在那里。HSE06 带隙为 {num(gap("qHP", "Ca", 50))} eV（Ba 为 {num(gap("qHP", "Ba", 50))} eV）。所以填充率不能换算成掺杂浓度。',
    f'<b>填满时，离子越小带隙越大：</b>qHP 中 Ca {num(gap("qHP", "Ca", 100))}、Sr {num(gap("qHP", "Sr", 100))}、Ba {num(gap("qHP", "Ba", 100))} eV；qTP2 中 {num(gap("qTP2", "Ca", 100))}、{num(gap("qTP2", "Sr", 100))}、{num(gap("qTP2", "Ba", 100))} eV。族决定电子数，周期决定带隙大小。',
    f'<b>可检验的预测：</b>qTP2 填一半 Ca（棋盘排列）时，模型给出的 PBE 带隙最多 {num(float(HF["qTP2", "Ca"]["gap_model_eV"]))} eV。任务 10 直接检验它；任务 09（Sr）应落在 Ca 和 Ba（{num(float(HF["qTP2", "Ba"]["gap_model_eV"]))} eV）之间。'],
    '25%、75% 和 qTP2 50% 的带隙。准备好的任务对 25%、75% 只算 PBE，要画进 (g, h) 还需另补 HSE06。')}

<h2 id="s7">7 图 4：带边换了一批，散射随之改变</h2>
{fig(4, 'fig4_new_edges_scatter_differently', '填充前后的功率因子、变化的三个原因、电子和空穴的比较', '(a, d) 灰线是空网络，彩线是填充后，倍数是最大值之比。(b, e) 把总变化（彩色横线）拆成三个因子相乘，柱子高于 1 表示有利。(c, f) 比较同一结构中电子和空穴哪个好。', [
    f'<b>qHP 的电子变好：</b>功率因子提高 {times("qHP", "Ca", "n")} 倍（Ca）和 {times("qHP", "Ba", "n")} 倍（Ba）。Ba 主要靠耦合变弱（×{num(float(CA["qHP", "Ba", "n"]["coupling"]), 1)}），Ca 的耦合变弱和可散射到的态减少各占约 ×3。',
    f'<b>qTP2 的空穴变好：</b>提高 {times("qTP2", "Ca", "p", 1)} 倍（Ca）和 {times("qTP2", "Sr", "p", 1)} 倍（Sr），几乎全部来自耦合变弱。',
    '<b>擅长的载流子类型反转。</b>空 qHP 的空穴更好，填满后电子更好；qTP2 正好相反。原因是原来的带边已被填满，新的带边是另外几条带。',
    f'<b>不要写成“填充总是更好”。</b>空 qHP 的空穴（{span(*pf("qHP", "none", "p"))} μW cm⁻¹ K⁻²）仍然最高。所有绝对值都是上限，因为只算了声学声子。'])}

<h2 id="s8">8 图 5：剩下的问题是热</h2>
{fig(5, 'fig5_heat_remains', '金属振动频率、ZT 随晶格热导的变化、文献中的晶格热导', '(a) 点落在蓝色区域，表示金属的振动与主要传热的声子频率相同。(b) 横轴是假设的晶格热导，看 ZT 何时达到 1（红线）。(c) 是文献值和待算的结构。', [
    '<b>Ba、Cs、Na 和 qTP2 中的 Sr 有机会散射传热的声子，</b>Ca 太硬。这只是频率相近，是否真的降低热导要算过才知道。',
    f'<b>给出明确的目标。</b>按形变势，300 K 时 ZT 达到 1 需要晶格热导低于约 30（Ba@qHP）或 10 W m⁻¹ K⁻¹（Ca@qTP2）；用固定的 10 fs，即使降到 1 也只有 {ztr("Ba@qHP, electrons", "1e-14 s", 1)} 和 {ztr("Ca@qTP2, holes", "1e-14 s", 1)}。',
    '<b>文献值分歧很大。</b>空 qHP 的两组计算相差约 20–40 倍，所以必须用同一方法自己算空网络作对照。'],
    'Ba@qHP、空 qTP2、Ca@qTP2、Sr@qTP2 的晶格热导，输入文件还没有准备。如果迟迟没有结果，这张图移到 SI，正文用 4 张图。')}

<h2 id="s9">9 TOC 图和 SI 图</h2>
<h3>TOC 图：只是排版示意，必须由作者重画</h3>
<figure style="max-width:520px">{img(f'{P}/toc_layout_sketch.png', 'TOC 图的排版示意', 1000, 'fs')}<figcaption>左边是填了金属的网络，中间箭头表示给出 2 个电子，右边灰线是空网络的能带、彩线是填充后的能带。要求：3.25 × 1.75 in，无衬线字体，字号至少 6 pt，不能重复正文的图，不能由 AI 生成。</figcaption></figure>
<h3>Supporting Information 的 8 张图（点开查看）</h3>
''' + ''.join(f'<details><summary><b>图 {k}</b> {t}</summary><figure>{img(f"{P}/si/{f}.png", t, 1500)}<figcaption lang="en">{md(CAP[k])}</figcaption></figure></details>' for k, f, t in (
    ('S1', 'figS1_binding_energies', '30 种金属在三种环境中的结合能'), ('S2', 'figS2_ionization_and_networks', '哪些金属交出电子：电离代价、对网络的影响、Be 和 Mg、预期的带隙'), ('S3', 'figS3_more_bands', '其余填充结构的能带重叠'), ('S4', 'figS4_two_site_model', '两个能级的模型'),
    ('S5', 'figS5_fixed_relaxation_time', '固定弛豫时间（10 fs）的功率因子'), ('S6', 'figS6_relaxation_times', '形变势，以及两种弛豫时间的比较'), ('S7', 'figS7_filling_patterns', '25–100% 填充的排列'), ('S8', 'figS8_ZT', '不同弛豫时间和温度下的 ZT'))) + f'''

<h2 id="s10">10 与已有工作的关系</h2>
{table(['文献', '做了什么', '本文怎么写'], [
    [doi('10.1021/acs.jpcc.6c02579', 'Pereira Junior 等，<i>J. Phys. Chem. C</i> <b>2026</b>, <i>130</i>, 7900'), 'N、Ce、Sr 放进 qHP，填 25–100%，PBE', '<b>最接近，必须正面讨论。</b>他们认为填满可以代表部分填充，Sr 填 50%、75% 都是金属。本文 Ca、Ba 填 50% 有带隙。注意：本文没有算 Sr 50%，PBE 下 Sr 填满的带隙也几乎为零'],
    [doi('10.1021/acs.jpclett.2c02702', 'Yu 等，<i>J. Phys. Chem. Lett.</i> <b>2022</b>, <i>13</i>, 11622'), '空网络的光学、力学和热电性质', '同一期刊，必引。他们报道空网络的空穴迁移率大，与本文空 qHP 空穴最好一致'],
    [doi('10.1063/5.0211458', 'Wang 等，<i>J. Appl. Phys.</i> <b>2024</b>, <i>136</i>, 015101'), '用应变调控空 qHP 的热电性质', '应变是另一种调控手段，引言中对比'],
    [doi('10.1038/s41586-022-04771-5', 'Hou 等，<i>Nature</i> <b>2022</b>, <i>606</i>, 507') + '；' + doi('10.1038/s41586-022-05401-w', 'Meirzadeh 等，<i>Nature</i> <b>2023</b>, <i>613</i>, 71'), '合成单层和少层网络', '说明体系在实验上存在'],
    [doi('10.1246/cl.1996.453', 'Kubozono 等，<i>Chem. Lett.</i> <b>1996</b>, <i>25</i>, 453') + '；' + doi('10.1038/nchem.698', 'Aoyagi 等，<i>Nat. Chem.</i> <b>2010</b>, <i>2</i>, 678'), '提取 Ca@C₆₀、Sr@C₆₀；得到 Li@C₆₀ 盐的晶体', '说明内嵌金属的 C₆₀ 可以制得；还没有人把它们连成网络'],
    [doi('10.1038/nphys2600', 'Parameswaran 等，<i>Nat. Phys.</i> <b>2013</b>, <i>9</i>, 299') + '；' + doi('10.1103/PhysRevLett.117.096404', 'Watanabe 等，<i>Phys. Rev. Lett.</i> <b>2016</b>, <i>117</i>, 096404'), '晶体对称性限制哪些电子数能成为能带绝缘体', '图 3a–c 的理论依据'],
    [doi('10.1103/PhysRevB.55.13465', 'Fabrizio、Tosatti，<i>Phys. Rev. B</i> <b>1997</b>, <i>55</i>, 13465'), 'C₆₀ 盐中的 Mott–Jahn–Teller 绝缘体', '讨论 Na@qHP 的电子关联时引用'],
    [doi('10.1016/j.ijheatmasstransfer.2023.123943', 'Dong 等，<i>Int. J. Heat Mass Transfer</i> <b>2023</b>, <i>206</i>, 123943') + '；' + doi('10.1016/j.carbon.2023.118293', 'Mortazavi，<i>Carbon</i> <b>2023</b>, <i>213</i>, 118293'), '空网络的晶格热导', '图 5c；两组结果相差约 20–40 倍'],
    [doi('10.1021/acs.nanolett.2c04497', 'Peng，<i>Nano Lett.</i> <b>2023</b>, <i>23</i>, 652'), '空网络的稳定性和弹性', '本文的剪切模量取自这里'],
    [doi('10.1107/S0021889811038970', 'Momma、Izumi，<i>J. Appl. Crystallogr.</i> <b>2011</b>, <i>44</i>, 1272'), 'VESTA 3', '结构图的图注必须引用'],
], 't o')}

<h2 id="s11">11 投稿规范</h2>
<h3>AI 使用规定：最要紧</h3>
<p>{L(AI, 'ACS 的 AI 政策')}（2026-11-06）把生成文字、图、代码或数据的工具都算作生成式 AI。允许润色文字、翻译、协助检索；不允许用来做数据或结果、代表研究结果的图、科学推理和结果解读、大段评论。是否违规由编辑判断。</p>
{table(['本项目里 AI 参与的部分', '投稿前怎么做'], [
    ['作图脚本（图 1–5、S1–S8）', '先写信问编辑，说明脚本由 AI 编写、数据来自自己的 DFT 计算。若不允许，用 CSV 在 Origin 里自己重画，规格表在图注文件里'],
    ['VESTA 结构图', '用 <code>figures/paper/vesta/</code> 里的文件，自己在 VESTA 中打开、调视角、导出'],
    ['“空能带”分析和主线', '自己独立重做一遍关键数字（图 2、3），解读和正文用自己的话写'],
    ['TOC 图', '自己画，不能用这里的草图'],
    ['致谢', '写明工具名称和版本、用途、涉及的部分'],
], 't w')}
<h3>其他要求</h3>
{table(['项目', f'要求（{L(GUIDE, "作者指南")}）', '现在', '状态'], [
    ['篇幅', '1500–4000 词，3–5 张图', f'计划约 {sum(d for *_, d in PLAN)} 词，5 张图', OK],
    ['摘要', '≤ 150 词，一段，不含引用', f'{WORDS} 词', OK],
    ['题目', '首字母大写；不用 first、novel、study 等词；说出新进展', '三个备选都符合', OK],
    ['正文', '不加小标题；引言 1–2 段，不写结果；结论在最后一段', '第 3 节已按此安排', OK],
    ['图的尺寸', '宽 ≤ 504 pt，高连图注 ≤ 660 pt，字 ≥ 4.5 pt，线 ≥ 0.5 pt', '宽 504 pt，高 189–359 pt，字 ≥ 5.4 pt（上下标 ≥ 4.55 pt），线 ≥ 0.5 pt', OK],
    ['图的可读性', '不能只靠颜色区分；坐标轴写明变量和单位', '每种金属另有固定的符号', OK],
    ['TOC 图', f'{L(TOCG, "3.25 × 1.75 in，原创，不重复正文的图")}', '只有草图', NO],
    ['参考文献', '每条单独编号，写出题目', '第 10 节已核对的可直接用', PART],
    ['SI', '单独的文件；正文末尾写一段内容说明', '图和图注已有', PART],
    ['投稿信', '意义、原创性、新认识、时效；至少 5 位推荐审稿人', '第 2 节有要点', PART],
], 't o')}

<h2 id="s12">12 引用时的限制</h2>
<ul><li><b>qHP 只是半定量。</b>填 Ca、Sr、Ba 时，能带形状的误差是带宽的 {rel(AE)}%；qTP2 只有 {rel(T)}%。</li>
<li><b>空网络不能给出带隙大小，</b>只说明填几个电子时可能有带隙。带隙大小由离子决定。</li>
<li><b>“两个电子都在填金属的笼里”还没有直接证据。</b>目前靠一个只有一个拟合参数的模型，需要 PROCAR 证明。</li>
<li><b>Na@qHP 是金属，这是 PBE 的结果。</b>半满的带只有 {num(float(OV["qHP", "Na", 100]["width_filled_eV"]))} eV 宽，电子关联可能让它变成 Mott 绝缘体。对称性只排除“能带绝缘体”，正文要这样写。</li>
<li><b>载流子类型反转依赖弛豫时间。</b>按形变势，两种网络都反转；用固定的 10 fs，只有 qHP 反转。</li>
<li><b>形变势的结果是上限。</b>没有计入极性光学声子、无序和极化子；剪切模量取自空网络的文献值。</li>
<li><b>Ba 的带隙处在临界</b>（qHP {num(gap("qHP", "Ba", 100))} eV），不宜写“通过筛选”。</li>
<li><b>层厚不一致。</b>本文用 7 Å，两组热导文献约用 8.8 Å，比较时要换算。</li></ul>

<h2 id="s13">13 待补清单</h2>
{table(['顺序', '做什么', '用处', '费用'], [
    ['1', '在集群上对 Ca、Ba@qHP 50% 和 Na@qHP 的能带目录运行 <code>cage_weights.py</code>，传回小表', '直接证明电子在哪个笼里（图 3）', '不用重算'],
    ['2', '第一批任务 17、09、06、07、08', '试跑部分填充；09 是对图 3 模型的第一次检验', '输入已备好'],
    ['3', '其余任务 10–16、18', '图 3g、3h 和图 S5 的斜线', '输入已备好'],
    ['4', '任务 19：Sr@qHP 50%（弛豫、SCF、能带、密网格、HSE06）', '直接回应 <i>J. Phys. Chem. C</i> 2026 那篇', '输入已备好'],
    ['5', '任务 20–22：Na@qHP 两个笼自旋相反、没有磁矩、自旋相同（HSE06）', '回答“是不是 Mott 绝缘体”', '输入已备好'],
    ['6', '晶格热导：空 qHP、空 qTP2、Ba@qHP、Ca 或 Sr@qTP2', '图 5c；没有它也能投稿', TODO('输入未准备')],
], 't o')}

<h2 id="s14">14 文件</h2>
{table(['内容', '位置'], [
    ['正文图和 TOC 草图（矢量 PDF 和 600 dpi PNG）', '<code>figures/paper/</code>'], ['单个小图', '<code>figures/paper/panels/</code>'], ['SI 图', '<code>figures/paper/si/</code>'],
    ['每个小图的数据（CSV，可导入 Origin）', '<code>figures/paper/data/</code>、<code>figures/paper/si/data/</code>'], ['结构文件和 VESTA 导出的图', '<code>figures/paper/vesta/</code>'], ['英文图注和作图规格', '<code>figures/paper/README.md</code>'],
    ['“空能带”分析的数据和说明', '<code>calculations/empty_band_prediction_2026-12-26/</code>'], ['全部计算结果的总报告', '<code>report/project_report.html</code>'],
])}
<h3>在 VESTA 里打开结构图</h3>
<ol><li>安装 {L('https://jp-minerals.org/vesta/en/', 'VESTA 3')}，双击 <code>figures/paper/vesta/qHP_Ba100.vesta</code>。</li><li>用鼠标转动；颜色和半径在 Objects → Properties 中修改。</li><li>File → Export Raster Image 导出，放大倍数选 4 以上。</li></ol>
<p>文件里是由弛豫结构重复出来的一片网络，不是晶胞，不要拿去做计算。</p>
</main></body></html>'''
open(f'{HERE}/paper_report.html', 'w').write(html); print('report/paper_report.html', round(len(html) / 1e6, 2), 'MB;', 'abstract', WORDS, 'words; text', sum(d for *_, d in PLAN), 'words planned')
