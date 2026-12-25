# 论文主图

    python3 figures/make_paper_figures.py        # 约 10 s；图 2 的数字读自 figures/data/，先运行过 make_figures.py 即可

`combined/` 是拼好的整图（双栏宽 180 mm，PDF 矢量 + 600 dpi PNG），`panels/` 是单个小图，`data/` 是每个小图画出的全部数字。
配色：孤立笼 `#257de0`、qHP `#f47230`、qTP `#00b894`、金属 `#6b3fa0`（浅色 `#cbb8e3`）。

## 七张主图的规划

| 图 | 内容 | 状态 |
|---|---|---|
| 1 | 两种网络、填充率、30 种金属的筛选结果 | **完成** |
| 2 | 结合能、电离代价规律、聚合能及其原因 | **完成** |
| 3 | 电子计数、代表性能带、带隙随填充率 | 等 25%、75%（`inputs/transport_stage7_filling_inputs/`） |
| 4 | 各填充率的功率因子、形变势、两种弛豫时间 | 等第五、六、七阶段输入 |
| 5 | 金属振动、声子谱、金属的贡献 | 未开始（qHP 的局部振动频率已有） |
| 6 | 晶格热导随温度和填充率、按频率分解、声子寿命 | 未开始 |
| 7 | ZT 随温度；总结图：热导比值对功率因子比值（相对无金属网络） | 未开始 |

## 图注（英文初稿）

**Figure 1 | Metals in the cages of two-dimensional C60 networks.**
**a**, **b**, Relaxed quasi-hexagonal (qHP, **a**) and quasi-tetragonal (qTP, **b**) monolayers with one Sr atom in every cage, seen along the layer normal (top) and in the layer plane (bottom, one row of cages). Bonds between cages are coloured: qHP has [2+2] bridges along *x* and single C–C bonds between the rows; qTP has [2+2] bridges along both directions, those along *y* being seen edge-on. Dashed lines, unit cells (two cages in qHP, one in qTP). Purple, Sr, which sits 1.0 Å from the cage centre.
**c**, Metal arrangements used for cage fillings of 0, 25, 50, 75 and 100 %; each circle is one cage.
**d**, The 30 metals screened with every cage filled. A metal is called bound if its binding energy relative to the bulk metal is negative in qHP; metals without a converged qHP calculation are classified by the isolated cage (or by qTP for Ni). The number of electrons is the number of valence *s* electrons.

**Figure 2 | Only s-block metals are bound in the cages, and electron transfer favours the qHP network.**
**a**, Binding energy per metal atom relative to the bulk metal (PBE+D3) in the isolated cage and in the two networks. Negative values mean that the metal is bound. 4*d* metals were calculated in the isolated cage only; missing 3*d* points did not converge.
**b**, **c**, Binding energy in the isolated cage against the cost of ionisation, the sum of the first one (**b**, alkali) or two (**c**, alkaline earth) ionisation energies and the cohesive energy of the metal (experimental values), with (filled) and without (open) the D3 dispersion correction.
**d**, Change of the polymerisation energy per cage caused by the metal; negative values mean that the metal favours the network over isolated cages.
**e**, Difference of the values in **d** between qHP and qTP. Dashed lines, rigid-band estimate: energy of one or two electrons per cage placed in the empty bands of the metal-free networks, relative to the vacuum level. Be and Mg do not follow the two-electron line, as expected if they keep their electrons.

## 投稿前要核对

- 图 1c 的 25%、75%（两种网络）和 qTP 50% 是待算结构的起始排列；算完后若弛豫改变了排列，要重画。
- 图 1d 的"给出几个电子"按价电子数计，还没有 Bader 电荷验证。
- 图 2b 中 PBE+D3 的 Cs、Rb、K 不单调；去掉 D3 后单调。正文要写明这一点。
