# 论文主图

    python3 figures/make_paper_figures.py [图号 …]   # 不写图号则全部重画，约 30 s；图 2、5a 的数字读自 figures/data/
    python3 report/make_paper_report.py              # 用这些图生成主线报告 report/paper_report.html

**待补数据：** 斜线区表示还没有数据。带隙和功率因子填进 `calculations/filling_series_2026-12-25/data/filling_series.csv`、形变势用 `run_dpt.py` 更新后重画，图 3g、3h、4c–f 的斜线区会自动换成数据。第 8 轮已并入 Sr、Ca@qTP2 的形变势（图 4e、4f）和 qTP2 金属模式（图 5a）；Ba@qHP 50% 形变势与 Ba 50% 排列的 SCF/DOS 仍待补；图 5b–d、6、7b、7c 是空框，要拿到结果后再写作图代码。

`combined/` 是拼好的整图（双栏宽 180 mm，PDF 矢量 + 600 dpi PNG），`panels/` 是单个小图，`data/` 是每个小图画出的全部数字。
配色：孤立笼 `#257de0`、qHP `#f47230`、qTP `#00b894`、金属 `#6b3fa0`（浅色 `#cbb8e3`）。

## 七张主图的规划

| 图 | 内容 | 状态 |
|---|---|---|
| 1 | 两种网络、填充率、30 种金属的筛选结果 | **完成** |
| 2 | 结合能、电离代价规律、聚合能及其原因 | **完成** |
| 3 | 电子计数、代表性能带、带隙随填充率 | 部分完成；等 25%、75% 和 qTP 50%（`inputs/transport_stage7_filling_inputs/`；25%、75% 只排了 PBE，HSE06 要另补） |
| 4 | 各填充率的功率因子、形变势、两种弛豫时间 | 部分完成；等第六、七阶段输入 |
| 5 | 金属振动、声子谱、金属的贡献 | (a) 完成；声子谱未开始 |
| 6 | 晶格热导随温度和填充率、按频率分解、声子寿命 | 空框，未开始 |
| 7 | ZT 随温度；总结图：热导比值对功率因子比值（相对无金属网络） | (a) 完成；其余等图 4 和图 6 |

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

**Figure 3 | Transferred electrons fill whole bands, so partly and fully filled networks can stay semiconducting.**
**a**–**f**, PBE bands of qHP without metal (**a**), with Ca in half (**b**) and all (**c**) of the cages, with Na in all cages (**d**), and of qTP without metal (**e**) and with Ca in all cages (**f**). Black, filled bands of the network; grey, empty bands; purple, bands that take the electrons of the metal. PBE gaps are given at the top right.
**g**, **h**, HSE06 gap against the fraction of filled cages. Dashed line, 0.2 eV, the limit used for selection. Hatched, not calculated yet.

**Figure 4 | Effect of filling on the power factor (300 K).**
**a**, **b**, Power factor against carrier density for a relaxation time of 10⁻¹⁴ s, along *x* or *y* as marked, with the HSE06 gap applied as a rigid shift.
**c**, **d**, Power factor of each structure at its own best carrier density and direction for the same relaxation time; filled symbols n type, open symbols p type, bars the range of two ways to apply the HSE06 correction.
**e**, Effective deformation potential of the band edge, which combines the scattering by longitudinal and transverse acoustic phonons of every direction. **f**, Power factor with the fixed relaxation time (open) and with that from deformation potential theory (filled), which includes acoustic phonons only and is an upper limit. In **e** and **f**, transport is along the better direction at fixed relaxation time (*x* for n type, *y* for p type; qTP without metal: *y* for n type, *x* for p type). An effective thickness of 7 Å is used. The shear modulus is that of the networks without metal (Peng, *Nano Lett.* 2023). Hatched, not calculated yet.

**Figure 5 | Metal vibrations.** **a**, Vibrational frequencies of the metal atoms with the carbon cage fixed: qHP (open, two metal atoms, six modes per cell) and qTP (filled, one metal atom, three modes per cell; only Ca, Sr, Ba). **b**–**d**, *Pending:* phonon dispersion without metal and of the best filled structure, and projected density of states.

**Figure 6 | Lattice thermal conductivity.** *Pending:* **a**, against temperature; **b**, against filling at 300 K; **c**, cumulative value against phonon frequency; **d**, phonon lifetimes.

**Figure 7 | Figure of merit.** **a**, *ZT* at 700 K for assumed values of the lattice thermal conductivity, relaxation time 10⁻¹⁴ s, mean of two ways to apply the HSE06 correction. *Pending:* **b**, *ZT* against temperature; **c**, power factor and lattice thermal conductivity relative to the network without metal; above the dashed line filling is favourable (if the electronic thermal conductivity is small).

## 投稿前要核对

- 图 1c 的 25%、75%（两种网络）和 qTP 50% 是待算结构的起始排列；算完后若弛豫改变了排列，要重画。
- 图 1d 的价电子数和图 3 的紫色能带都没有 Bader 电荷验证。
- 图 4b 只画了一种 HSE 修正；换另一种时，不填的 qTP（沿 x）略高于填 Sr 的，不能据此说填满更好。
- 图 2b 中 PBE+D3 的 Cs、Rb、K 不单调；去掉 D3 后单调。正文要写明这一点。
