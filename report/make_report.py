#!/usr/bin/env python3
"""Build report/project_report.html (self-contained: figures embedded) from calculations/ and figures/.

usage:  python3 figures/make_figures.py && python3 report/make_report.py
"""
import base64, csv, io, json, os, re
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
C, FIG = f'{ROOT}/calculations', f'{ROOT}/figures'


def rows(p):
    return list(csv.DictReader(open(p)))


def f(x, nd=2, sign=True):
    try:
        v = float(x)
    except (TypeError, ValueError):
        return '—'
    s = f'{v:+.{nd}f}' if sign else f'{v:.{nd}f}'
    return s.replace('-', '−')


def img(name, width=1800):
    im = Image.open(f'{FIG}/combined/{name}.png').convert('RGB')
    if im.width > width:
        im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    b = io.BytesIO(); im.save(b, 'PNG', optimize=True)
    return 'data:image/png;base64,' + base64.b64encode(b.getvalue()).decode()


def figure(name, cap, wide=True):
    alt = re.sub('<[^>]+>', '', cap.split('。')[0])
    return (f'<figure class="{"wide" if wide else "narrow"}"><img src="{img(name)}" alt="{alt}" '
            f'loading="lazy"><figcaption>{cap}<br><span class="src">单个小图：figures/panels/{name.split("_")[0]}*；'
            f'数据：figures/data/</span></figcaption></figure>')


def table(head, body, cls='stack'):
    th = ''.join(f'<th>{h}</th>' for h in head)
    tb = ''.join('<tr>' + ''.join(f'<td>{c}</td>' for c in r) + '</tr>' for r in body)
    return f'<div class="scroll"><table class="{cls}"><thead><tr>{th}</tr></thead><tbody>{tb}</tbody></table></div>'


# ---------------------------------------------------------------- data
IDX = rows(f'{C}/CALCULATION_INDEX.csv')
STAGES = [('round0_centre_start_32metals_2026-10', '2026-10', '原 32 金属"置于笼心"筛选（审计）'),
          ('pilot_2026-11-18', '11-18', 'Li、Mg 偏心起点 + 参考'),
          ('round2_2026-11-19', '11-19', 'Mg@qHP 自旋态，[Li@C60]⁺ 校准'),
          ('round3a_2026-11-23', '11-23', 's 区 8 种金属'),
          ('round3b_2026-12-04', '12-04', '3d 金属 Sc–Zn + Cs@qHP'),
          ('round4_2026-12-14', '12-14', '4d 孤立笼；输运第一阶段（能带、DOS、Hessian、HSE）'),
          ('round5_2026-12-18', '12-18', '50% 填充、HSE、无金属网络 ADP'),
          ('round6_2026-12-21', '12-21', 'HSE 0/50%、Ba50% 能带、Ca/Ba 满填 ADP'),
          ('round7_2026-12-25', '12-25', 'Ca/Sr/Ba@qTP 满填电子结构与 HSE、Ca50% 能带、Ca 沿 y 应变补点、Ba50% 排列（中断）')]
stage_rows = []
for s, d, what in STAGES:
    R = [r for r in IDX if r['stage'] == s]
    ok = sum(r['status'] == 'ok' for r in R)
    stage_rows.append([d, f'<code>calculations/{s}/</code>', what, len(R), ok, len(R) - ok])
n_all = len(IDX); n_ok = sum(r['status'] == 'ok' for r in IDX)

B = {}   # binding etc. per metal from the figure data (same numbers as the plots)
for r in rows(f'{FIG}/data/fig2_binding_energy_series.csv'):
    B.setdefault(r['metal'], {})[r['host']] = r['binding_eV']
for r in rows(f'{FIG}/data/fig4_polymerisation_effect.csv'):
    B.setdefault(r['metal'], {})['poly_' + r['host']] = r['dE_poly_eV_per_cage']
for r in rows(f'{FIG}/data/fig5_metal_position.csv'):
    B.setdefault(r['metal'], {})['disp_' + r['host']] = r['displacement_A']
PBE = {r['metal']: r['binding_pbe_only_eV'] for n in ('fig3a_alkali_ionisation_cost', 'fig3b_alkaline_earth_ionisation_cost')
       for r in rows(f'{FIG}/data/{n}.csv')}
COSTS = {r['metal']: r['ionisation_cost_eV'] for n in ('fig3a_alkali_ionisation_cost', 'fig3b_alkaline_earth_ionisation_cost')
         for r in rows(f'{FIG}/data/{n}.csv')}
ORDER = ['Ba', 'Sr', 'Ca', 'K', 'Cs', 'Rb', 'Na', 'Li', 'Mg', 'Be']
TMS = ['Sc', 'Ti', 'V', 'Cr', 'Mn', 'Fe', 'Co', 'Ni', 'Cu', 'Zn', 'Y', 'Zr', 'Nb', 'Mo', 'Tc', 'Ru', 'Rh', 'Pd', 'Ag', 'Cd']


def verdict(m):
    q = float(B[m].get('qHP', 99))
    return '<b class="ok">强候选</b>' if q < -0.9 else '候选' if q < 0 else '<span class="no">排除</span>'


sblock = [[m, f(COSTS.get(m), 2, False), f(B[m].get('iso')), '<b>' + f(B[m].get('qHP')) + '</b>', f(B[m].get('qTP2')),
           f(PBE.get(m)), f(B[m].get('poly_qHP')), f(B[m].get('poly_qTP2')),
           f(B[m].get('disp_qHP') or B[m].get('disp_iso'), 2, False), verdict(m)] for m in ORDER]
ECOH = {r['metal']: r for r in rows(f'{FIG}/data/fig3c_transition_metal_cohesive_energy.csv')}
tm = [[m, f(B.get(m, {}).get('iso')), f(B.get(m, {}).get('qHP')), f(B.get(m, {}).get('qTP2')),
       f(ECOH[m]['Ecoh_exp_eV'], 2, False) if m in ECOH else '—', f(ECOH[m]['binding_minus_Ecoh_eV'], 1) if m in ECOH else '—',
       f(B.get(m, {}).get('disp_iso'), 2, False)] for m in TMS]

T1 = {r['system']: r for r in rows(f'{C}/round4_2026-12-14/data/transport_stage1.csv')}
GAP = {}
for r in rows(f'{FIG}/data/fig7a_gap_vs_filling.csv'):
    GAP[(r['system'], r['filling_pct'], r['method'])] = r['gap_eV']
for r in rows(f'{FIG}/data/fig7c_gap_by_network.csv'):
    if r['host'] == 'qTP2' and r['metal'] != 'none':
        GAP[(r['metal'] + '@qTP', '100', r['method'][:3])] = r['gap_eV']
HES = {}
for r in rows(f'{FIG}/data/fig9_metal_modes.csv'):
    HES.setdefault(r['system'].replace('@qTP2', '@qTP'), []).append(float(r['freq_THz']))
elec = []
for key, lab, fill, ne in (('qHP_pristine', 'qHP（无金属）', '0', 0), ('qTP2_pristine', 'qTP（无金属）', '0', 0),
                           ('Ca_qHP_50', 'Ca@qHP 50%', '50', 2), ('Ba_qHP_50', 'Ba@qHP 50%', '50', 2),
                           ('Ca_qHP', 'Ca@qHP', '100', 4), ('Sr_qHP', 'Sr@qHP', '100', 4), ('Ba_qHP', 'Ba@qHP', '100', 4),
                           ('Ca_qTP2', 'Ca@qTP', '100', 2), ('Sr_qTP2', 'Sr@qTP', '100', 2), ('Ba_qTP2', 'Ba@qTP', '100', 2),
                           ('Na_qHP', 'Na@qHP', '100', 2), ('Cs_qHP', 'Cs@qHP', '100', 2)):
    sysn = 'qHP' if key == 'qHP_pristine' else key.split('_')[0] + ('@qTP' if key.endswith('qTP2') else '@qHP')
    pbe = GAP.get((sysn, fill, 'PBE')) or (T1[key]['pbe_gap'] if key in T1 else None)
    hse = GAP.get((sysn, fill, 'HSE')) or (T1[key]['hse_gap'] if key in T1 and T1[key]['hse_gap'] else None)
    if key in ('Na_qHP', 'Cs_qHP'):
        pbe_s, hse_s, nat = '金属', '—', '金属，N(E<sub>F</sub>) ' + f(T1[key]['n_ef_dense'], 0, False) + ' 态/eV/胞'
    else:
        pbe_s, hse_s = f(pbe, 3, False), f(hse, 3, False) if hse else '—'
        nat = '半导体' if hse or float(pbe) > 0.05 else '窄隙'
        if hse and float(hse) < 0.2:
            nat = '半导体，<span class="no">隙低于 0.2 eV</span>'
    fr = HES.get(sysn) if fill == '100' else None
    elec.append([lab, ne, pbe_s, '<b>' + hse_s + '</b>' if hse_s != '—' else hse_s, nat,
                 f'{min(fr):.1f}–{max(fr):.1f}' if fr else ('待算' if key[:2] in ('Ca', 'Sr', 'Ba') and key.endswith('qTP2') else '—')])

DPTD = f'{C}/transport_dpt_2026-12-25/data'
DEF = {(r['system'], r['direction'], r['carrier']): r for r in rows(f'{DPTD}/deformation_potentials.csv')}
DPT = {(r['system'], r['hse_treatment'], int(r['T_K']), r['carrier'], r['direction']): r for r in rows(f'{DPTD}/dpt_summary.csv')}


def sci(x):
    m, e = f'{float(x):.1e}'.split('e')
    return f'{m}×10<sup>{int(e)}</sup>'.replace('-', '−')


adp = []
for key, lab in (('qHP_pristine', 'qHP（无金属）'), ('qTP2_pristine', 'qTP（无金属）'), ('Ca_qHP', 'Ca@qHP'), ('Ba_qHP', 'Ba@qHP')):
    for d in 'xy':
        c = [lab, d, f(DEF[key, d, 'n']['C2D_N_per_m'], 1, False)]
        for q in 'np':
            r = DEF[key, d, q]; bad = float(r['R2_vacmean']) < 0.9
            c += [f(r['E1_vacmean_eV']) + f' (R² {float(r["R2_vacmean"]):.2f})' + ('，<span class="no">拟合差</span>' if bad else ''),
                  '<span class="no">平带，公式不适用</span>' if 'flat band' in r['note'] else sci(r['tau_Takagi_300K_s'])]
        adp.append(c)

TS = f'{C}/transport_screening_2026-12-25/data'
PF = {(r['system'], r['hse_treatment'], int(float(r['T_K'])), r['carrier'], r['direction']): r
      for r in rows(f'{TS}/power_factor_summary.csv')}      # peaks with S of the right sign, |n| <= 1e14 cm-2
ZT = {(r['system'], r['hse_treatment'], int(float(r['T_K'])), r['carrier'], r['direction']): r for r in rows(f'{TS}/zt_vs_kappaL.csv')}


def pf(key, car, d, T=300, h='rigid'):
    return float(PF[(key, h, T, car, d)]['PF_uW_cmK2_tau1e_14'])


def span(a, b, nd=1):
    a, b = sorted((f'{a:.{nd}f}', f'{b:.{nd}f}'), key=float)
    return a if a == b else f'{a}–{b}'


SYS = [('qHP_pristine', 'qHP（无金属）'), ('Ca_qHP_50pct', 'Ca@qHP 50%'), ('Ba_qHP_50pct', 'Ba@qHP 50%'), ('Ca_qHP', 'Ca@qHP'),
       ('Sr_qHP', 'Sr@qHP'), ('Ba_qHP', 'Ba@qHP'), ('qTP2_pristine', 'qTP（无金属）'), ('Ca_qTP2', 'Ca@qTP'), ('Sr_qTP2', 'Sr@qTP'),
       ('Ba_qTP2', 'Ba@qTP')]
btp = []
for key, lab in SYS:
    cells = [lab]
    for side in ('n', 'p'):
        d = max((k[4] for k in PF if k[0] == key and k[1] == 'rigid' and k[2] == 300 and k[3] == side), key=lambda c: pf(key, side, c))
        r = PF[(key, 'rigid', 300, side, d)]
        cells += [f'<b>{pf(key, side, d):.1f}</b> / {pf(key, side, d, h="hsek"):.1f} ({d[0]})', f'{float(r["S_uVK"]):+.0f}'.replace('-', '−'),
                  f'{abs(float(r["n2D_cm2"])) / 1e13:.1f}']
    btp.append(cells)
FS = rows(f'{C}/filling_series_2026-12-25/data/filling_series.csv')          # one row per structure
HOSTN = {'qHP': 'qHP', 'qTP2': 'qTP'}
DPT_READY = {('qHP', 'Ba', '50')}         # strain inputs still pending (task 08); Sr/Ca@qTP2 done in round 8
fill = []
for r in FS:
    if r['status'] != 'calculated': continue
    rng = lambda q, tag, nd: span(float(r[f'PF_{q}_{tag}_min']), float(r[f'PF_{q}_{tag}_max']), nd) if r.get(f'PF_{q}_{tag}_min') else ('<span class="no">待算</span>' if (r['network'], r['metal'], r['filling_pct']) in DPT_READY else '—')
    fill.append([f'<b>{HOSTN[r["network"]]} 0%</b>（不填）' if r['metal'] == 'none' else f'{r["metal"]}@{HOSTN[r["network"]]} <b>{r["filling_pct"]}%</b>', f(r['binding_eV_per_metal'], 3) if r['binding_eV_per_metal'] else '—',
                 f'{float(r["a_A"]):.3f} × {float(r["b_A"]):.3f}', f(r['gap_HSE_eV'], 2, False), rng('n', '300K', 1) + f'（{r["n_direction"]}）', rng('p', '300K', 1) + f'（{r["p_direction"]}）',
                 rng('n', '700K', 1), rng('p', '700K', 1), rng('n', '300K_DPT', 0), rng('p', '300K_DPT', 0)])
n_todo = sum(r['status'] != 'calculated' for r in FS)
KL = (1, 3, 5, 10, 30, 100)
zt = []
for key, car, d, lab in (('Sr_qTP2', 'p', 'yy', 'Sr@qTP 100%，p 型，沿 y'), ('qTP2_pristine', 'n', 'yy', 'qTP 0%，n 型，沿 y'),
                         ('qTP2_pristine', 'p', 'xx', 'qTP 0%，p 型，沿 x'), ('Ba_qHP', 'n', 'xx', 'Ba@qHP 100%，n 型，沿 x'),
                         ('Ba_qHP_50pct', 'n', 'xx', 'Ba@qHP 50%，n 型，沿 x')):
    for T in (300, 700):
        a, b = (ZT[(key, h, T, car, d)] for h in ('rigid', 'hsek'))
        zt.append([lab, T] + [span(float(a[f'ZT_kappaL_{k}']), float(b[f'ZT_kappaL_{k}']), 2 if k < 30 else 3) for k in KL])
ARR = {'ordered chains (round 5 cell)': '有序直链（第 5 轮）', 'zigzag chains (2x1)': '之字链（2×1）', 'double rows (1x2)': '双排（1×2）'}
arr = [[ARR[r['arrangement']], f(r['PBE_gap_eV'], 3, False), f(r['dE0_vs_ordered_meV_per_Ba'], 1) if float(r['dE0_vs_ordered_meV_per_Ba']) else '0',
        f(r['Fmax_eVA'], 3, False)] for r in rows(f'{TS}/ba50_arrangements_preliminary.csv')]

dpt = []
for key, car, d, lab in (('qHP_pristine', 'n', 'x', 'qHP 0%'), ('Ca_qHP', 'n', 'x', 'Ca@qHP 100%'), ('Ba_qHP', 'n', 'x', 'Ba@qHP 100%'),
                         ('qHP_pristine', 'p', 'y', 'qHP 0%'), ('Ca_qHP', 'p', 'y', 'Ca@qHP 100%'), ('Ba_qHP', 'p', 'y', 'Ba@qHP 100%（拟合差）'),
                         ('qTP2_pristine', 'n', 'y', 'qTP 0%'), ('qTP2_pristine', 'p', 'y', 'qTP 0%'), ('qTP2_pristine', 'n', 'x', 'qTP 0%（不可信）'),
                         ('Sr_qTP2', 'n', 'x', 'Sr@qTP 100%'), ('Ca_qTP2', 'n', 'x', 'Ca@qTP 100%'),
                         ('Sr_qTP2', 'p', 'x', '<b>Sr@qTP 100%</b>'), ('Ca_qTP2', 'p', 'x', '<b>Ca@qTP 100%</b>'),
                         ('Sr_qTP2', 'p', 'y', 'Sr@qTP 100%（小 E1，上限）'), ('Ca_qTP2', 'p', 'y', 'Ca@qTP 100%（小 E1，上限）')):
    a, b, a7, b7 = (DPT[key, h, T, car, d] for T in (300, 700) for h in ('rigid', 'hsek'))
    g = lambda u, v, k, nd=0: span(float(u[k]), float(v[k]), nd)
    dpt.append([lab, f'{car}，{d}', f(a['E1_eV']), span(*(1e14 * float(q['tau_eff_at_PFmax_s']) for q in (a, b)), 0 if float(a['tau_eff_at_PFmax_s']) > 1e-13 else 1),
                span(pf(key, car, d * 2), pf(key, car, d * 2, h='hsek')), '<b>' + g(a, b, 'PF_uW_cmK2') + '</b>', g(a7, b7, 'PF_uW_cmK2'), g(a, b, 'kappa_e_W_mK', 1)]
               + [g(a, b, f'ZT_kappaL_{k}', 2) for k in (5, 30, 100)])
for lab, s, q, d in (('Ba@qHP 50%', 'Ba_qHP_50pct', 'n', 'x'), ('Ca@qHP 50%', 'Ca_qHP_50pct', 'n', 'x')):
    dpt.append([lab, f'{q}，{d}', '<span class="no">待算</span>', '—', span(pf(s, q, d * 2), pf(s, q, d * 2, h='hsek'))] + ['—'] * 6)
tau = {k: float(r['tau_eff_at_PFmax_s']) for k, r in DPT.items() if k[2] == 300}
tau_ratio = lambda skip: max(v for k, v in tau.items() if not skip(k)) / min(v for k, v in tau.items() if not skip(k))
TR_ALL, TR_OK = tau_ratio(lambda k: False), tau_ratio(lambda k: (k[0] == 'qTP2_pristine' and k[3:] == ('n', 'x')) or (k[0] in ('Sr_qTP2', 'Ca_qTP2') and k[3:] == ('p', 'y')))
print('tau ratio', round(TR_ALL), round(TR_OK))

# ---------------------------------------------------------------- page
NAV = [('summary', '结论'), ('method', '方法'), ('data', '数据'), ('trap', '对称性陷阱'), ('stability', '稳定性'),
       ('rules', '稳定性规律'), ('poly', '聚合'), ('position', '金属位置'), ('electronic', '电子结构'), ('vib', '振动'),
       ('transport', '输运'), ('filling', '填充率'), ('laws', '规律汇总'), ('missing', '缺少的数据'), ('files', '文件')]
html = f'''<title>内嵌金属 C60 网络报告</title>
<meta name="claude:search" content="计算材料研究的总报告：30 种金属内嵌于 C60 笼并组装为二维 qHP、qTP 网络的第一性原理结果。按章节给出方法、稳定性、电子结构、振动和初步热电输运的数据表与论文图，并列出规律和尚缺的数据。白色背景，图带细边框。">
<meta name="claude:viewport-fit-sides" content="cover">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter+Tight:wght@300;600&family=Inter:wght@400;600&display=swap" rel="stylesheet">
<style>
:root{{color-scheme:light;--bg:#ffffff;--ink:#1d1a22;--mute:#5f5668;--rose:#b0306a;--dusk:#6d5a85;--line:#e4dde9;--card:#f6f2f8}}
:root[data-theme=light],:root[data-theme=dark]{{color-scheme:light}}
*{{box-sizing:border-box;min-width:0}}
html{{scroll-padding-top:24px}}
body{{margin:0;background:var(--bg);color:var(--ink);font:16px/1.6 Inter,"PingFang SC","Microsoft YaHei","Noto Sans CJK SC",system-ui,sans-serif;overflow-x:clip}}
.band{{padding-block:clamp(28px,4vw,56px);padding-left:max(5vw,16px,env(safe-area-inset-left,0px));padding-right:max(5vw,16px,env(safe-area-inset-right,0px))}}
.in{{max-width:1240px;margin:0 auto}}
h1{{font:300 clamp(32px,5vw,52px)/1.08 "Inter Tight",Inter,"PingFang SC","Microsoft YaHei",sans-serif;margin:0 0 14px}}
h2{{font:600 clamp(22px,2.6vw,30px)/1.2 "Inter Tight",Inter,"PingFang SC","Microsoft YaHei",sans-serif;margin:0 0 12px}}
h3{{font-size:17px;margin:26px 0 8px}}
p,li{{max-width:75ch}}
.lead{{font-size:18px;color:var(--mute);max-width:70ch}}
.mute{{color:var(--mute)}} .ok{{color:var(--rose)}} .no{{color:var(--dusk)}}
b{{font-weight:600}}
.kpis{{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,190px),1fr));gap:12px;margin:26px 0}}
.kpi{{border-top:1px solid var(--line);padding-top:10px}}
.kpi .v{{font:300 clamp(30px,4vw,42px)/1.05 "Inter Tight",Inter,sans-serif;color:var(--rose)}}
.kpi .l{{font-size:14px;color:var(--mute)}}
nav.scroll{{display:flex;gap:6px;overflow-x:auto;padding-block:10px;border-block:1px solid var(--line)}}
nav.scroll a{{flex:none;color:var(--ink);text-decoration:none;padding:10px 12px;border-radius:6px;font-size:14px}}
nav.scroll a:hover,nav.scroll a:focus-visible{{background:var(--card);outline:2px solid var(--dusk)}}
section+section{{border-top:1px solid var(--line)}}
figure{{margin:22px 0;background:#fff;border:1px solid var(--line);border-radius:8px;padding:14px;color:#222}}
figure img{{width:100%;height:auto;display:block}}
figure.narrow{{max-width:620px}}
figcaption{{font-size:14px;line-height:1.5;margin-top:10px;color:#333}}
figcaption .src{{color:#777;font-size:13px}}
.scroll{{overflow-x:auto}}
table{{border-collapse:collapse;width:100%;font-size:14px;margin:12px 0}}
th,td{{text-align:left;padding:7px 10px;border-bottom:1px solid var(--line);vertical-align:top}}
th{{color:var(--mute);font-weight:600}}
code{{overflow-wrap:anywhere;font-size:13px;color:var(--rose)}}
.grid2{{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,420px),1fr));gap:24px}}
.note{{border-left:3px solid var(--rose);padding:6px 14px;background:var(--card);border-radius:0 6px 6px 0}}
ol.laws li{{margin-bottom:10px}}
.pri{{display:inline-block;font-size:12px;padding:1px 8px;border-radius:10px;border:1px solid var(--dusk);color:var(--ink);white-space:nowrap}}
.pri.a{{border-color:var(--rose);color:var(--rose)}}
@media(max-width:600px){{table{{font-size:13px}}.stack thead{{display:none}}.stack tr{{display:grid;padding-block:10px;border-bottom:1px solid var(--line)}}.stack td{{display:flow-root;border:0;padding:3px 0;padding-inline-start:8em;text-align:start}}.stack td::before{{content:attr(data-l);float:inline-start;width:7.5em;margin-inline-start:-8em;white-space:normal;color:var(--mute)}}.stack td:empty{{display:none}}}}
</style>
<script>new MutationObserver(()=>{{for(const c of document.querySelectorAll('.stack td:not([data-l])')){{let i=0,p=c;while(p=p.previousElementSibling)i+=p.colSpan;c.dataset.l=c.closest('table').rows[0].cells[i]?.textContent||''}}}}).observe(document,{{childList:true,subtree:true}})</script>

<header class="band" id="summary"><div class="in">
<p class="mute">计算总报告 · 截至 2026-12-25 · 数据全部来自仓库 <code>calculations/</code></p>
<h1>只有 s 区金属能稳定留在 C60 笼内；哪种填充的热电性能最好，取决于弛豫时间和晶格热导</h1>
<p class="lead">30 种金属（碱金属、碱土、3d、4d）内嵌于孤立 C60 以及二维 qHP、qTP 网络，PBE+D3 结构优化、PBE / HSE06 电子结构、
金属振动、形变势和 BoltzTraP2 输运。晶格热导尚未计算，所以目前只能给出 ZT 随假设的晶格热导如何变化。</p>
<div class="kpis">
<div class="kpi"><div class="v">{n_all}</div><div class="l">个 VASP 计算已入库，{n_ok} 个可用</div></div>
<div class="kpi"><div class="v">8 / 30</div><div class="l">种金属在 qHP 中相对块体金属稳定（全为 s 区）</div></div>
<div class="kpi"><div class="v">−1.60 eV</div><div class="l">最稳定：Ba@qHP（每个金属）</div></div>
<div class="kpi"><div class="v">0.14–1.52</div><div class="l">eV，HSE06 带隙（碱土填充 100% 到 0%，两种网络）</div></div>
<div class="kpi"><div class="v">{span(pf('Sr_qTP2', 'p', 'yy'), pf('Sr_qTP2', 'p', 'yy', h='hsek'), 0)}</div><div class="l">μW cm⁻¹ K⁻²，Sr@qTP（每笼都填）的 p 型 PF，已算结构中最高的一组（300 K，沿 y，假设 τ = 10⁻¹⁴ s）</div></div>
</div>
{figure('fig2_binding_energy_series', '图 2　30 种金属在孤立 C<sub>60</sub>、qHP、qTP 网络中相对块体金属的结合能（每个金属，PBE+D3）。负值为稳定。只有碱金属和重碱土（Ca、Sr、Ba）为负；Be、Mg 和全部 3d、4d 金属为正。')}
<nav class="scroll">{''.join(f'<a href="#{a}">{b}</a>' for a, b in NAV)}</nav>
</div></header>

<section class="band"><div class="in">
<h2>主要结论</h2>
<ol class="laws">
<li><b>原 32 金属筛选的"20 个稳定"不成立。</b>金属放在笼心时受力按对称性为零，优化器无法离开这个驻点；改用偏心起点后，大多数金属离开笼心（图 1）。</li>
<li><b>候选只有 s 区：</b>qHP 中 Ba −1.60、Sr −1.22、Ca −0.95、K −0.74、Cs −0.65、Rb −0.62、Na −0.35、Li −0.02 eV；Mg、Be 和全部过渡金属不稳定（+0.5 到 +6.3 eV）。</li>
<li><b>稳定性由"失去电子的代价"决定：</b>s 区与电离能之和 + 块体结合能单调相关；过渡金属的结合能 ≈ 块体结合能 − 笼壁成键稳定化。去掉 D3 结论不变。</li>
<li><b>转移电子有拓扑选择性：</b>碱土金属使 qHP 聚合有利 1.1–1.4 eV/2 笼，对 qTP 几乎无影响。</li>
<li><b>带隙由电子计数决定：</b>每笼 0、1、2 个电子（0%、50%、100% 碱土填充）都有隙。HSE06 下 qHP 为 1.47、0.38–0.51、0.20–0.33 eV；qTP 无金属时 1.52 eV，满填 Ca 0.46、Sr 0.34、Ba 0.14 eV。碱金属满填（每笼 1 个电子）是金属。</li>
<li><b>填充率是结构变量：</b>不填、填 25%、50%、75% 和每个笼都填，是不同的材料，各自在自己的最佳载流子浓度下比较。已算的有 qHP 0%、50%、100% 和 qTP 0%、100%；<b>qHP 的 25%、75% 和 qTP 的 25%、50%、75% 还没有结果，所以现在不能说哪种填充最好</b>。</li>
<li><b>已算的点里，填充对两种网络的作用不同（固定 τ = 10⁻¹⁴ s，300 K）：</b>qHP 的 n 型功率因子从 11–13 升到 14–15（50%）和 13–17（100%），p 型从 15 降到 50% 时的几乎为零，满填时为 6–12。qTP 满填与不填基本相同（p 型 23–30 对 20–28，n 型 19–24 对 19–21，μW cm⁻¹ K⁻²）。</li>
<li><b>固定 τ 时 qTP 高于 qHP：</b>带隙合格（≥ 0.2 eV）的结构中，满填的 Sr、Ca@qTP（p 型，23–27）与不填的 qTP（p 型，20–28）最高，qHP 最好的是满填 Ba（n 型，15–17，带隙刚好在线上）。Ba@qTP 带隙只有 0.14 eV，不合格。</li>
<li><b>弛豫时间改用形变势理论（DPT）后，排序会变：</b>已有应变数据的 6 个结构中，可靠方向的 τ 为 6×10⁻¹⁴–2×10⁻¹² s（去掉 qTP 的 p-y 小 E1 形式值后，仍相差约 {TR_OK:.0f} 倍）。300 K 时 n 型仍是 qHP 高：满填 Ca、Ba@qHP 的 n 型为 927–1637，而 Sr、Ca@qTP 的 n 型（沿 x，E1 ≈ −3.5 eV，最可信）只有 113–162；满填 Ca、Ba 的 qHP n 型比不填的高约 20 倍，因为形变势小得多。p 型不同：qHP 不填 2005–2127，Sr@qTP 1635–2177（E1 仅 0.97 eV，上限），Ca@qTP 的形式值 2×10⁴ 来自 E1 0.28 eV，是模型失效的信号。所有部分填充结构还没有应变计算。DPT 只含声学声子，给出的是上限。</li>
<li><b>只看功率因子还不能证明"填金属有用"：</b>固定 τ 时 qTP 填不填差别很小，填金属的价值可能要靠降低晶格热导来体现，而晶格热导还没有算。若 τ = 10⁻¹⁴ s，700 K 要 ZT ≈ 0.5，晶格热导需 ≲ 5 W m⁻¹ K⁻¹；τ 更长时要求会放宽。</li>
<li><b>还不能下"好热电材料"的结论：</b>缺晶格热导、可信的弛豫时间和有限温度稳定性（见"缺少的数据"）。</li>
</ol>
</div></section>

<section class="band" id="method"><div class="in">
<h2>研究问题与计算方法</h2>
<p>问题：哪些金属能放进 C<sub>60</sub> 笼内并作为二维 qHP / qTP 网络的构筑单元？笼内金属能否同时提供载流子（电输运）并散射声子（热输运）？
范围：只研究笼内金属；只做二维网络（qHP 每胞 2 笼，qTP2 每胞 1 笼；qTP1 是一维链，不做）。30 种金属的筛选中每个笼都放一个金属；对留下的 Ca、Sr、Ba 再比较只填一部分笼的结构。</p>
{table(['项目', '设置'], [
    ['程序与泛函', 'VASP 6.4.3；结构与能量 PBE + D3(BJ)（IVDW = 12）；带隙 HSE06（AEXX 0.25，D3 参数 VDW_A1 0.383 / A2 5.685 / S8 2.310）'],
    ['基组', 'PAW_PBE_54，ENCUT 520 eV，PREC Accurate，LASPH，LREAL = F'],
    ['收敛', 'EDIFF 1E-5；EDIFFG −0.02 eV/Å（块体用能量判据 1E-4 eV）'],
    ['起点', '金属偏离笼心：孤立笼 1.0 Å（指向六元环），网络 0.8 Å（沿法向）；碳随机位移 0.02 Å'],
    ['孤立 C<sub>60</sub>', '22 Å 立方盒，Γ 点，NUPDOWN 固定多个自旋态取最低，IDIPOL = 4'],
    ['网络', 'c = 25 Å 固定（真空 ≥ 16 Å），只弛豫 a、b，IDIPOL = 3；k 4×3×1（qHP）/ 4×4×1（qTP2）；原胞'],
    ['能量参考', '块体金属（每原子）；结合能 = E(网络+金属) − E(空网络) − n·E(块体)；同时给出"仅 PBE"一列'],
    ['输运', '密网格 PBE 本征值 → BoltzTraP2，片层有效厚度 7 Å；弛豫时间用两种：固定 τ = 10⁻¹⁴ s（10 个体系横向比较），以及形变势理论 DPT（有应变数据的体系）；HSE 修正用两种做法对照：导带整体平移（剪刀值 = 同一批 k 点上 HSE 隙 − PBE 隙），或把 HSE − PBE 的差随 k 插值后逐带修正'],
], cls='')}
</div></section>

<section class="band" id="data"><div class="in">
<h2>计算数据一览</h2>
<p>全部 {n_all} 个计算的输入和输出都在仓库 <code>calculations/</code>，逐个计算的索引是 <code>calculations/CALCULATION_INDEX.csv</code>（路径、金属、宿主、任务、填充率、自旋、是否正常结束、Fmax、能量、磁矩、状态），按物理量查找见 <code>calculations/README.md</code>。
"失败"包括 SCF 不收敛、作业取消和未启动；它们都留作记录，不进入结果。</p>
{table(['日期', '文件夹', '内容', '计算数', '可用', '失败 / 待算'], stage_rows)}
<p class="mute">后处理（无新 VASP 计算）：<code>calculations/transport_screening_2026-12-25/</code> 是固定 τ 的功率因子、ZT 和 Ba 50% 排列结果（10 个体系）；<code>calculations/transport_dpt_2026-12-25/</code> 是形变势理论（DPT）的弛豫时间和由此得到的输运（6 个体系）；<code>calculations/filling_series_2026-12-25/</code> 是不同填充率结构的对照表；<code>calculations/transport_prelim_2026-12-21/</code> 是更早的一版，只有 Na、Cs@qHP 仍引用它。
大文件在 GitHub Release：round3b 的 OUTCAR 在 <code>round3b-2026-12-04</code>，50% 密网格 vasprun.xml 在 <code>round5-2026-12-18</code>，qTP 满填密网格 vasprun.xml 在 <code>round7-2026-12-25</code>。</p>
</div></section>

<section class="band" id="trap"><div class="in">
<h2>方法问题：笼心起点是对称性陷阱</h2>
<p>原筛选把金属放在 I<sub>h</sub>-C<sub>60</sub> 的笼心（反演中心），受力按对称性为零。32 个计算的金属位移全都 ≤ 0.001 Å，20 个"通过"中 18 个在 5 个离子步内停止，4 个只走了一步。
这说明 20/6/6 只是计算状态的分类，不能区分极小点、鞍点和极大点。改用偏心起点后，Li、K、Rb、Ca、Sr、Ba 和前过渡金属都离开笼心 0.4–1.8 Å。</p>
{figure('fig1_centre_start_symmetry_trap', '图 1　(a) 笼心起点优化在停止前走的离子步数，按原分类着色。(b) 同一金属笼心起点（空心）与偏心起点（实心）的最终偏离笼心距离，对数轴；小于 10<sup>−6</sup> Å 的值画在 10<sup>−6</sup>。')}
</div></section>

<section class="band" id="stability"><div class="in">
<h2>稳定性：哪些金属能留在笼内</h2>
<p>结合能为每个金属原子相对块体金属的能量（eV），负值表示内嵌比块体金属 + 空网络更稳定。聚合能效应 ΔE<sub>poly</sub> 是金属使笼间成键变化的能量（eV/笼），负值表示金属让聚合更有利。</p>
<h3>s 区（10 种）</h3>
{table(['金属', '电离代价 ΣI+E<sub>coh</sub>', '孤立 C₆₀', 'qHP', 'qTP', '孤立 C₆₀ 仅 PBE<sup>*</sup>', 'ΔE<sub>poly</sub> qHP (eV/笼)', 'ΔE<sub>poly</sub> qTP (eV/笼)', '离笼心 (Å)', '判断'], sblock)}
<p class="mute">* "仅 PBE"：从孤立笼结合能的每一项能量中扣除 D3 得到。离笼心距离取 qHP 中的值。结合能单位 eV/金属。</p>
<h3>过渡金属（20 种）</h3>
{table(['金属', '孤立 C₆₀', 'qHP', 'qTP', 'E<sub>coh</sub>（实验）', 'E<sub>bind</sub> − E<sub>coh</sub>', '离笼心 (Å)'], tm)}
<p class="mute">3d 网络 25 个计算 SCF 不收敛（Fe、Mn、V 没有网络结果）；4d 只算孤立笼。网络与孤立笼只差约 0.5 eV，而过渡金属结合能为 +0.5 到 +6.3 eV，补算不会改变结论。</p>
</div></section>

<section class="band" id="rules"><div class="in">
<h2>稳定性的规律</h2>
<p>s 区：每一族内电离代价越低越稳定；碱土给出 2 个电子而电离代价不高，最稳定。去掉 D3 后 K、Rb、Cs、Ca、Sr、Ba 的结合能更负，所以稳定性不来自色散。
过渡金属：E<sub>bind</sub> − E<sub>coh</sub> 是笼提供的稳定化。前过渡金属（Sc–V、Y–Nb）贴壁成键，得到 2–4 eV；从 Cr/Mo 起只剩约 0.4 eV，因此结合能 ≈ 块体结合能，全部为正。</p>
{figure('fig3_stability_descriptors', '图 3　(a, b) 碱金属、碱土金属孤立笼结合能对电离代价（前 k 级电离能之和 + 块体结合能，实验值），实线 PBE+D3，虚线仅 PBE。(c) 过渡金属的 E<sub>bind</sub> − E<sub>coh</sub> 对族数，实线 3d，虚线 4d。')}
</div></section>

<section class="band" id="poly"><div class="in">
<h2>转移电子稳定 qHP，不稳定 qTP</h2>
<p>qHP 在中性时能量偏高（不含 D3 时每笼 +1.6 eV），金属转移电子后变得有利；qTP 几乎不受影响。
碱土（每笼 2 个电子）使 qHP 聚合有利 0.5–0.7 eV/笼，碱金属 0.15–0.26 eV/笼，qTP 都在 ±0.1 以内。这与实验上 qHP 由 Mg 插层富勒烯盐制得一致。</p>
<p><b>原因在空能带的位置。</b>qHP 的几条最低空带又低又窄，转移来的电子都能放进低能态；qTP 只有一条较宽的低空带，第二个电子要放到更高的能量。
把电子按刚性能带填进无金属网络的空带（以真空能级为零点），qHP 比 qTP 每笼低 0.16 eV（1 个电子）、0.50 eV（2 个电子）。DFT 的 ΔE<sub>poly</sub> 之差：K、Rb、Cs 为 0.14–0.16 eV，Na、Li 为 0.22、0.28 eV，Ca、Sr、Ba 为 0.61–0.78 eV；Be、Mg 接近零，与它们很难失去电子一致。
所以刚性能带能解释重碱金属的全部、碱土的约 64–83%。笼间键长变化不到 0.02 Å，而且各组方向不一，不能说电子加强了笼间键。数据：<code>calculations/polymerisation_rigid_band_2026-12-25/</code>。</p>
{figure('fig4_polymerisation_effect', '图 4　金属对聚合能的影响 ΔE<sub>poly</sub>（每笼）。负值表示金属使网络聚合更有利。', wide=False)}
</div></section>

<section class="band" id="position"><div class="in">
<h2>金属在笼中的位置</h2>
<p>重碱土偏心，且随离子增大而减小（Ca 1.1–1.25、Sr 1.0、Ba 0.7 Å）；Li 偏心 1.3–1.5 Å；K、Rb 浅偏心约 0.5 Å；Na、Cs、Mg、Be 居中。
前过渡金属贴壁（1.4–1.8 Å），后过渡金属居中。同一金属在孤立笼、qHP、qTP 中位置相差 &lt; 0.2 Å，网络基本不改变金属的位置。Sr 的起点处受力已很小，位置可能是平坦势能面上的停顿。</p>
{figure('fig5_metal_position', '图 5　弛豫后金属偏离笼心的距离。')}
</div></section>

<section class="band" id="electronic"><div class="in">
<h2>电子结构：带隙由电子计数决定</h2>
<p>碱土满填时每笼转移 2 个电子，恰好填满 C<sub>60</sub> t<sub>1u</sub> 衍生导带中的整数条，费米能落在隙中；碱金属每笼 1 个电子，费米能落在窄带中间，是金属。
50% 碱土填充时电荷集中在一个笼上，两个笼不等价，能带分裂出隙。PBE 严重低估带隙，HSE06 下所有碱土填充都有隙。
qHP 的最低导带沿 Γ–Y 几乎是平带（整段起伏 16 meV），电子只能沿 x 方向输运；碱土满填后价带顶是一条 30–110 meV 宽的窄带。</p>
<p>满填的 qTP 不同：价带顶在 Y、导带底在 U，是间接隙；最高的价带在 PBE 下有约 0.5 eV 宽，比满填 qHP 的价带宽得多，与 qTP 空穴功率因子高一致。带隙按 Ca &gt; Sr &gt; Ba 减小。
按 HSE 隙 ≥ 0.2 eV 的标准，Ca、Sr@qTP 通过；Ba@qTP 不通过（PBE 下已是半金属，图 S2）。Ba@qHP 刚好在线上：4×3×1 网格为 0.203 eV，插值到密网格约 0.196 eV，不能算明确通过。</p>
{figure('fig6_band_structures', '图 6　PBE 能带（Γ–X–U–Y–Γ）。(a) qHP，(b) qTP（无金属），(c) Na@qHP，(d) Ca@qHP，(e) Ba@qHP（满填），(f) Ba@qHP 50%，(g) Ca@qHP 50%，(h) Ca@qTP，(i) Sr@qTP（满填）。黑色为占据带，橙色为空带；半导体以价带顶为零点，金属以费米能为零点。')}
{figure('fig7_gap_and_dos', '图 7　(a) qHP 带隙随碱土填充率的变化，实线 HSE06，虚线 PBE。(b) 费米能附近的 PBE 态密度。(c) 两种网络 0% 与 100% 填充的带隙，实心 HSE06，空心 PBE；负值表示能带重叠，点线为 0.2 eV 的筛选标准。')}
{table(['体系', '每胞转移电子', 'PBE 隙 (eV)', 'HSE06 隙 (eV)', '性质', '金属振动 (THz)'], elec)}
<p class="mute">HSE06 网格：qHP 4×3×1（7 个 k 点），qTP 4×4×1（10 个 k 点）。qHP 50% 为间接隙、100% 为直接隙（Γ），满填 qTP 为间接隙（Y→U），数值不宜过细比较。无金属 qTP 的 HSE 来自第 4 轮，qHP 来自第 5、6 轮，满填 qTP 来自第 7 轮。</p>
{figure('figS2_bands_Ba_qTP2', '图 S2　Ba@qTP（满填）的 PBE 能带，以费米能为零点。价带顶（Y）高于导带底（U 附近），能带重叠约 0.12 eV；HSE06 下打开 0.14 eV 的隙。', wide=False)}
</div></section>

<section class="band" id="vib"><div class="in">
<h2>振动：软的是 Ba、Cs、Na，不是"所有偏心金属"</h2>
<p>笼固定、只让金属动的局部 Hessian：所有频率都是实数，金属位置局部稳定。Ca 偏心最多却最硬（qHP 3.5–8.3 THz，qTP2 3.2–8.3 THz），因为它贴着笼壁成键；Ba 也偏心，却最软（qHP 最低 1.23 THz，qTP2 最低 0.83 THz）；居中的 Na、Cs 也软（1.6–2.1 THz）。
qTP2 中的金属模式整体比 qHP 软 0.3–0.5 THz；三个金属都是两个面内模式最低、一个面外模式最高（Ba 在 qTP2 中为 0.83/0.85 THz 的近简并双峰）。
决定频率的是金属与笼壁的成键强弱，而不是偏心本身。低频"摇荡"模式可能散射声子、降低晶格热导，但这需要完整声子计算来确认。</p>
{figure('fig9_metal_modes', '图 9　笼内金属的振动频率（Hessian，笼固定）：空心 qHP，实心 qTP2；上方标出金属偏离笼心的距离（qHP / qTP2）。', wide=False)}
</div></section>

<section class="band" id="transport"><div class="in">
<h2>输运</h2>
<h3>形变势理论（DPT）的弛豫时间</h3>
<p>对每个体系沿 x、y 各加 ±0.5%、±1% 应变：总能的二次拟合给出弹性常数 C<sub>2D</sub>，带边随应变的斜率给出形变势 E<sub>1</sub>，再由
τ = ħ<sup>3</sup>C<sub>2D</sub> / (k<sub>B</sub>T m<sub>d</sub> E<sub>1</sub><sup>2</sup>) 得到弛豫时间。所有体系用同一个能量零点：片层上下两侧真空能级的平均值；带边固定在未应变时的 k 点上跟踪。</p>
{table(['体系', '方向', 'C<sub>2D</sub> (N/m)', 'E<sub>1</sub> 电子 (eV)', 'τ 电子, 300 K (s)', 'E<sub>1</sub> 空穴 (eV)', 'τ 空穴, 300 K (s)'], adp)}
<p class="mute">更正：本报告以前的版本对 Ca、Ba@qHP 用碳原子核处静电势作零点，沿 x 得到 |E<sub>1</sub>| 0.3–0.6 eV，偏小，τ 因此偏大 4–13 倍。金属偏心使片层带偶极，应变引起的偶极电势在上下两侧反号、远处为零，所以两侧平均才是公共零点；换用后沿 x 的拟合 R² 也从 0.93–1.00 提高到 0.99–1.00。</p>
{figure('figS1_adp_strain_fits', '图 S1　Ca@qHP（a–d）、Ba@qHP（e–h）的应变拟合：总能对应变（二次拟合给 C<sub>2D</sub>）和带边对应变（线性拟合给 E<sub>1</sub>，图上标 R²；以两侧真空能级平均值为零点）。')}
<h3>用 DPT 弛豫时间得到的功率因子</h3>
<p>把 τ 代入 BoltzTraP2 时不再假设能带是抛物线：1/τ(E) = 2πk<sub>B</sub>T E<sub>1</sub><sup>2</sup> g(E) / (ħC<sub>2D</sub>)，g 为态密度；对单个抛物能谷与上面的公式相同。每个结构取自己的最佳载流子浓度（10<sup>14</sup> cm<sup>−2</sup> 以内）；百分数是填充率。</p>
{table(['体系', '载流子、方向', 'E<sub>1</sub> (eV)', 'τ (10⁻¹⁴ s)', 'PF，固定 τ', 'PF，DPT 300 K', 'PF，DPT 700 K', 'κ<sub>e</sub> 300 K', 'ZT，κ<sub>L</sub> = 5', 'ZT，κ<sub>L</sub> = 30', 'ZT，κ<sub>L</sub> = 100'], dpt)}
<p class="mute">PF 单位 μW cm⁻¹ K⁻²，κ 单位 W m⁻¹ K⁻¹；ZT 为 300 K，κ<sub>L</sub> 是假设值；范围来自两种 HSE 修正。Ca@qHP 50% 和 25%、75% 的应变输入还没有准备；Sr/Ca@qTP 已加入（第 8 轮），其 p 型 y 的 DPT 值是小 E1 上限，不能当预测。</p>
<ul>
<li><b>这些数值是上限，不能当作预测值。</b>几百到几千的 PF 远高于常见热电材料（约几十），很可能是因为只计入声学声子，τ 偏长。金属带正电、笼带负电，极性光学声子散射预计不可忽略，但还没有算。</li>
<li><b>排序对 τ 和载流子类型都很敏感。</b>固定 τ 时不填的 qTP（p，y）和 Sr、Ca@qTP（p，y）最高；用 DPT 后，n 型仍是 qHP 高（满填 Ca、Ba 927–1637 对 Sr、Ca@qTP 的 126–162），p 型则 qHP 不填（2005–2127）与 Sr@qTP（1635–2177，E1 小、上限）接近，Ca@qTP 的形式值 2×10⁴ 不可信。</li>
<li><b>填金属改变了 qHP 的形变势。</b>n 型沿 x 的 E<sub>1</sub> 从 −2.98 eV（不填）减小到 −1.29（Ca）和 −1.16 eV（Ba），τ 增大约 20 倍；p 型沿 y 的 PF 则从约 2000 降到 600–1100。部分填充的结构必须自己算，不能插值。</li>
<li><b>E<sub>1</sub> 接近零时 DPT 失去意义。</b>qTP 电子沿 x 的 E<sub>1</sub> 只有 −0.38 eV；Sr、Ca@qTP 空穴沿 y 的 E<sub>1</sub> 只有 +0.97 / +0.28 eV，τ 被 1/E<sub>1</sub><sup>2</sup> 放大到 2–25 ps，PF 只能当形式上限。Ba@qHP 空穴沿 y 的拟合 R² 只有 0.83，也只供参考。</li>
<li><b>不能用无金属网络的形变势代替填金属的：</b>在 qHP 上检验，Ca 沿 y 的导带 E<sub>1</sub> 连符号都相反（−1.47 对 +1.34 eV）。Sr、Ca@qTP 已在第 8 轮单独计算：E1(e) −3.50 / −3.47 eV（x），−3.83 / −3.57 eV（y）。Sr@qTP 在拉伸下 PBE 带边重叠（x +1.0%、y +0.5%、y +1.0%），Ca 始终有隙；输运用未应变能带。</li>
</ul>
<h3>固定弛豫时间下的 Seebeck 系数与功率因子</h3>
<p>为了在同一条件下比较全部 10 个体系，这里 τ 都取同一个值。BoltzTraP2，PBE 密网格能带加 HSE 修正，常数 τ = 10<sup>−14</sup> s，片层有效厚度 7 Å，载流子浓度 10<sup>14</sup> cm<sup>−2</sup> 以内、Seebeck 符号与载流子类型一致时的最大值。
下表为 300 K。每格两个数是两种 HSE 修正的结果（导带平移 / 随 k 修正），差别反映 HSE 处理方式的不确定度；S 和载流子浓度取前一种。</p>
<p>载流子浓度与填充率是两回事：0%、50%、100% 的碱土填充都恰好填满整数条能带，本身是半导体；要到功率因子的峰值，每种结构都需要再加约 10<sup>13</sup> cm<sup>−2</sup> 的载流子（例如栅压）。</p>
{table(['体系', 'n 型最大 PF', 'S (μV/K)', 'n (10¹³ cm⁻²)', 'p 型最大 PF', 'S (μV/K)', 'p (10¹³ cm⁻²)'], btp)}
<p class="mute">PF 单位 μW cm⁻¹ K⁻²，与 τ 成正比；括号内为方向。Na、Cs@qHP 是金属，S 只有约 −27 μV/K，PF &lt; 1，不列入。</p>
{figure('fig8_transport_vs_density', '图 8　300 K 下 Seebeck 系数和功率因子随载流子浓度的变化（导带平移的 HSE 修正）。上排 qHP：(a) n 型 |S<sub>xx</sub>|，(b) n 型 PF<sub>xx</sub>，(c) p 型 PF<sub>yy</sub>，实线无金属和满填，虚线 50% 填充。下排 qTP：(d) p 型 |S<sub>yy</sub>|，(e) p 型 PF<sub>yy</sub>，(f) n 型 PF<sub>yy</sub>。所有 PF 图用同一纵轴范围。')}
<ul>
<li><b>满填 qTP 的空穴最好：</b>Sr 24.9–26.9、Ca 23.3–25.4，都沿 y。不填的 qTP 沿 x 为 20.4–27.9，两者的范围重叠，不能说填金属提高了 PF。Ba@qTP 的 PF 也高，但两种修正相差大（23.9 / 30.4），带隙又低于 0.2 eV，不合格。</li>
<li><b>qHP：</b>n 型沿 x、p 型沿 y 最好，与能带的准一维性一致。n 型最高的是满填 Ba@qHP（15.0–17.1），50% 的 Ca、Ba 约 14–15，不填的 10.6–12.5。</li>
<li><b>各向异性强：</b>300 K 时满填 qTP 的空穴在垂直方向（x）的 PF 只有沿 y 的 1/5–1/7，700 K 时差别更大（1/8–1/17），多晶或多畴样品会低很多。</li>
<li>50% 填充的 p 型几乎不导电：价带顶是一条来自金属的很窄的能带。</li>
<li><b>高温：</b>700 K 时 Sr、Ca@qTP 的带隙仍有 5.6、7.7 k<sub>B</sub>T，PF 继续升到 40–45；满填 Ba@qHP 只有约 3 k<sub>B</sub>T，Ca@qHP 的 p 型 PF 从约 10–12 降到约 6。</li>
</ul>
<h3>需要多低的晶格热导</h3>
<p>τ 固定后，ZT 只取决于晶格热导 κ<sub>L</sub>。下表的 κ<sub>L</sub> 是<b>假设值</b>，不是计算结果；τ 固定为 10<sup>−14</sup> s，因此只说明量级；τ 更长时，同样的 ZT 允许更高的 κ<sub>L</sub>。</p>
{table(['体系', 'T (K)'] + [f'κ<sub>L</sub> = {k}' for k in KL], zt)}
<p class="mute">κ<sub>L</sub> 单位 W m⁻¹ K⁻¹。相同 κ<sub>L</sub> 下，700 K 时满填 Sr@qTP 与不填的 qTP 的 ZT 相近：在 qTP 中，填金属主要要靠降低 κ<sub>L</sub> 才有好处。</p>
</div></section>

<section class="band" id="filling"><div class="in">
<h2>不同填充率的结构比较</h2>
<p>不填、填一部分笼和每个笼都填是不同的结构：晶格、能带、带隙和形变势都不同，所以每种填充率都要单独计算再比较。
下表每行是一个算过的结构，功率因子取它自己的最佳载流子浓度和较好的方向。</p>
{table(['结构', '结合能 (eV/金属)', 'a × b (Å)', 'HSE 隙 (eV)', 'n 型 PF 300 K', 'p 型 PF 300 K', 'n 型 700 K', 'p 型 700 K', 'n 型 DPT 300 K', 'p 型 DPT 300 K'], fill)}
<p class="mute">PF 单位 μW cm⁻¹ K⁻²；前四列 PF 固定 τ = 10⁻¹⁴ s，后两列用 DPT 的 τ（上限）；括号内为方向；范围来自两种 HSE 修正。0.0 表示该类型在 10<sup>14</sup> cm<sup>−2</sup> 以内几乎没有可用的功率因子。DPT 两列取与 300 K 固定 τ 相同的方向；“待算”为输入已备好，“—”为没有安排。qTP 的 Sr、Ca 的 p 型 DPT 值沿 y，E1 仅 0.97 / 0.28 eV，是形式上限；其 n 型沿 x 的 126–162 / 113–147 更可信。</p>
{figure('fig10_filling_series', '图 10　不同填充率结构的功率因子（300 K，τ = 10⁻¹⁴ s，各取自己的最佳载流子浓度）。(a) qHP n 型，(b) qHP p 型，(c) qTP n 型，(d) qTP p 型。每个点是一个单独计算的结构，竖条是两种 HSE 修正的范围；同一填充率的不同金属左右错开。灰色区域是还没有计算结果的填充率。')}
<h3>已经能看出的</h3>
<ul>
<li><b>稳定性几乎不随填充率变化。</b>qHP 中 50% 与 100% 的每个金属结合能：Ca −0.940 / −0.953 eV，Ba −1.585 / −1.605 eV。50% 的能量比"一半满笼、一半空笼"的平均值高 6（Ca）、10 meV/笼（Ba），小于室温 k<sub>B</sub>T（26 meV），所以能量上没有明显偏向哪种填充。</li>
<li><b>qHP 的带隙随填充率减小：</b>1.47 → 0.51 / 0.38 → 0.33 / 0.20 eV（0% → 50% → 100%，Ca / Ba）。同时 a、b 都略微变长（0.3–0.8%）。</li>
<li><b>qHP 填金属利于 n 型、不利于 p 型。</b>50% 的 p 型几乎不导电，因为价带顶是一条来自金属的很窄的能带。50% 与 100% 的 n 型在 300 K 很接近，700 K 时 100% 更高（14–18 对 13）。</li>
<li><b>qTP 填满与不填的 PF 相近，</b>填金属把最好的 p 型方向从 x 换成 y。</li>
</ul>
<h3>还缺的：25%、50%、75%</h3>
<p>qHP 的 25%、75% 算过两轮，都在第一个离子步发散（密度混合时电荷来回振荡），不是结构问题。同样大小的 Ba 50% 超胞改用直接最小化（ALGO = All）后收敛，所以新输入全部改用它；但这在 25%、75% 上还没有验证，先交两个试跑。qTP 的部分填充以前没有算过。
{n_todo} 个结构的输入已备好（<code>inputs/transport_stage7_filling_inputs/</code>）：Ca、Ba@qHP 的 25%、75%，Sr、Ca@qTP 的 25%、50%、75%。25%、75% 的晶胞有 240 个碳原子，先只算 PBE；它们是半导体还是金属，要等计算结果。</p>
<h3>金属怎么排列</h3>
<p>同一填充率可以有不同排列。Ba 50%@qHP 的三种排列都有带隙，能量相差小于室温 k<sub>B</sub>T，所以 50% 的带隙不依赖某一种有序排列，室温下金属很可能无序分布。这是<b>初步值</b>，取自中断的弛豫的最后一步；正式单点尚未运行。</p>
{table(['Ba 50% 的排列', 'PBE 隙 (eV)', '能量差 (meV/Ba)', 'Fmax (eV/Å)'], arr, cls='')}
<p class="mute">本节的结合能取自静态计算（qHP 8×6×1，qTP 8×8×1）；以前的版本用弛豫时的较粗网格，50% 的结合能因此低约 10 meV（Ca −0.951，Ba −1.596 eV）。Sr@qHP 的部分填充没有安排，Ca、Ba 已覆盖两端。</p>
</div></section>

<section class="band" id="laws"><div class="in">
<h2>规律汇总</h2>
<ol class="laws">
<li><b>对称性陷阱：</b>放在高对称驻点的原子受力为零，力判据的优化不能说明稳定性；必须从偏心起点出发，必要时算 Hessian。</li>
<li><b>内嵌稳定性 = 进笼得到的稳定化 − 离开块体的代价。</b>s 区由电离代价（ΣI + E<sub>coh</sub>）描述；过渡金属块体结合能太大，贴壁成键也抵消不了。</li>
<li><b>D3 不是稳定性来源：</b>重碱金属、重碱土去掉 D3 后更稳定。</li>
<li><b>拓扑选择性：</b>qHP 的最低空带比 qTP 又低又窄，转移电子因此稳定 qHP，对 qTP 几乎无作用；电子转移、网络稳定化、导电性三者同步。</li>
<li><b>位置：</b>重碱土偏心，偏心量随离子增大而减小；网络几乎不改变金属位置。</li>
<li><b>电子计数：</b>整数条能带填满处出现带隙（每笼 0、1、2 个电子）；qHP 的带隙按 0%、50%、100% 减小但不闭合；满填时两种网络的带隙都按 Ca &gt; Sr &gt; Ba 减小；碱金属满填是金属。</li>
<li><b>输运各向异性：</b>qHP 导带沿 Γ–Y 是平带，n 型沿 x、p 型沿 y；满填 qTP 的空穴沿 y，垂直方向的 PF 只有 1/5–1/7（300 K）。</li>
<li><b>振动软硬由金属–笼壁成键决定，</b>不是由偏心决定：Ba、Cs、Na 软，Ca 硬。</li>
<li><b>热电：</b>固定 τ 时功率因子主要由碳骨架决定，qTP 高于 qHP；填碱土使 qHP 的 n 型提高约 10–40%（300 K），对 qTP 影响很小。有隙的碱土填充优于金属性的碱金属填充。</li>
<li><b>填金属的 qHP 声学散射较弱</b>（E<sub>1</sub> 0.6–1.3 eV，无金属 qHP 为 1.0–3.0 eV），迁移率更可能由光学声子或其他散射机制限制。</li>
</ol>
</div></section>

<section class="band" id="missing"><div class="in">
<h2>还缺什么数据</h2>
<p>目前 Sr、Ca@qTP（满填）只是初步领先，还没有最终选定：要先补齐部分填充的结构和形变势（第 1 步），再给选出的结构算晶格热导（第 2 步）。<span class="pri">重要</span> 补全规律；<span class="pri">可选</span> 只在审稿需要时做。结构稳定性部分失败的计算（3d 网络 25 个、Pd 高自旋 1 个、原 32 金属筛选 6 个、pilot 05）<b>不需要重算</b>：都是已排除的过渡金属或已被替代的旧计算。</p>
{table(['优先级', '缺少的数据', '为什么需要', '怎么算 / 状态'], [
    ['<span class="pri a">第 1 步</span>', '部分填充的结构：Ca、Ba@qHP 25%、75%；Sr、Ca@qTP 25%、50%、75%', '填充率是要比较的结构变量；没有这些点就不能说填多少最好', '每个结构：弛豫 → SCF → 密网格 DOS（qTP 50% 另加 HSE）。输入已备好（<code>inputs/transport_stage7_filling_inputs/</code>），待提交；先交两个试跑'],
    ['<span class="pri a">第 1 步</span>', 'Sr、Ca@qTP（满填）和 Ba 50%@qHP 的形变势', '弛豫时间用 DPT 时，每个候选必须有自己的 C<sub>2D</sub> 和 E<sub>1</sub>；排序和先算谁的 κ<sub>L</sub> 都取决于它', '每个体系 9 个应变点（弛豫 + 静态）。输入已备好（<code>inputs/transport_stage6_dpt_inputs/</code>），待提交'],
    ['<span class="pri a">第 1 步</span>', 'Ba 50% 两种排列的正式带隙和能量', '现有数值取自中断的弛豫，双排的 k 网格也与有序排列不等价', '两个单点 + DOS，不再弛豫。输入已备好（<code>inputs/transport_stage5_inputs/</code>），待提交'],
    ['<span class="pri a">第 1 步</span>', 'Ca、Sr、Ba@qTP 的金属振动', '确认金属位置在 qTP 中局部稳定；低频模式的高低也用来决定先算 Sr 还是 Ca 的 κ<sub>L</sub>', '3 个局部 Hessian，同一输入包，待提交'],
    ['<span class="pri a">第 2 步</span>', '晶格热导 κ<sub>L</sub>：Sr@qTP + 无金属 qTP（对照）', '没有 κ<sub>L</sub> 就没有 ZT；填金属是否有用取决于它能否降低 κ<sub>L</sub>，必须有同一网络的对照。Sr 的结合能（−0.51 eV）比 Ca（−0.17 eV）稳得多，每胞只有 61 个原子。最终选哪个金属、哪种填充率，等第 1 步结果确认', 'AIMD → 机器学习力场 → phono3py / HNEMD。之后再做选出的 qHP 结构。未开始'],
    ['<span class="pri a">第 2 步</span>', '完整声子谱与有限温度稳定性', '动力学稳定性；网络和金属在室温以上保持完整', '与上一项同一套 AIMD / 力场'],
    ['<span class="pri a">第 2 步</span>', '声学声子以外的散射', 'DPT 只含声学声子，τ 是上限；功率因子与 τ 成正比，κ<sub>e</sub> 也是', '对选出的结构加极性光学声子散射（如 AMSET，需要介电常数和 Born 电荷）。未安排'],
    ['<span class="pri">重要</span>', '更密网格的 HSE', '现为 4×3×1 / 4×4×1；Sr、Ca@qTP 的带边在 Y、U，已在网格上，不急', '只对最终选出的结构做一次 6×6×1 复核；25%、75% 若带隙在 0.2 eV 附近，再补 HSE。未安排'],
    ['<span class="pri">重要</span>', 'Ba@qHP 空穴沿 y 的 E<sub>1</sub>', '固定 k 点跟踪后电子已可用（R² 1.00），空穴 R² 仍只有 0.83', '加密应变点（±0.25%、±0.75%）。只有 Ba@qHP 的 p 型进入候选时才需要'],
    ['<span class="pri">重要</span>', '电荷转移量（Bader）', '定量支持"电子计数"和"拓扑选择性"规律', '需带 AECCAR0/2 的 SCF（Ca、Sr、Ba、Na、Cs@qHP 和 Ca、Sr、Ba@qTP）。未运行'],
    ['<span class="pri">可选</span>', 'K、Rb、Li@qHP 的电子结构', '按电子计数（每胞 2 个电子）应与 Na、Cs 一样是金属，S 小', '各 1 个 SCF + DOS 确认即可。低优先'],
    ['<span class="pri">可选</span>', 'Na、Cs@qHP 的自旋极化 / +U', '半满平带，N(E<sub>F</sub>) 大，可能有磁性', '2 个自旋极化 SCF。低优先'],
    ['<span class="pri">可选</span>', '笼外（exo）竞争位', '只在论证"能否合成"时需要', '每个金属每个网络 2 个计算。按当前目标不做'],
    ['<span class="pri">可选</span>', '3d 失败网络、Y@qHP；Sr 径向扫描', '只为补全矩阵', '不会改变结论。低优先'],
])}
</div></section>

<section class="band" id="files"><div class="in">
<h2>文件位置</h2>
{table(['内容', '位置'], [
    ['全部计算（输入 + 输出）', '<code>calculations/&lt;轮次&gt;/calculations/</code>'],
    ['计算索引', '<code>calculations/CALCULATION_INDEX.csv</code>，说明 <code>calculations/README.md</code>'],
    ['各轮汇总表', '<code>calculations/&lt;轮次&gt;/data/</code>'],
    ['各轮报告', '<code>calculations/&lt;轮次&gt;/report/</code>'],
    ['单个小图（PDF + 600 dpi PNG）', '<code>figures/panels/</code>'],
    ['作图数据', '<code>figures/data/&lt;小图&gt;.csv</code>'],
    ['拼好的图', '<code>figures/combined/</code>'],
    ['作图脚本', '<code>figures/make_figures.py</code>；本报告 <code>report/make_report.py</code>'],
    ['待算的输入包', '<code>inputs/</code>（见 <code>inputs/README.md</code>）'],
    ['项目状态与下一步', '<code>PROJECT_STATUS.md</code>'],
], cls='')}
</div></section>
'''
open(f'{HERE}/project_report.html', 'w').write(html)
print('report/project_report.html', round(len(html) / 1e6, 2), 'MB')
