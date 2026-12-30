# 论文图（J. Phys. Chem. Lett. 版）

    python3 figures/make_paper_figures.py [1 2 3 4 5 toc]     # 正文图；不写编号则全部重画，约 10 s
    python3 figures/make_si_figures.py [S1 … S8]              # Supporting Information 的图，约 10 s
    python3 figures/vesta_structures.py files                 # 由弛豫后的 POSCAR 写出 vesta/*.vesta
    python3 report/make_paper_report.py                       # 主线报告 report/paper_report.html

| 文件夹 | 内容 |
|---|---|
| 本文件夹 | 5 张正文图和 TOC 草图，PDF（矢量）+ PNG（600 dpi），宽 504 pt = 7.0 in，按最终尺寸画好 |
| `panels/` | 每个小图单独一张 |
| `data/`、`si/data/` | 每个小图画出的全部数字（CSV，可导入 Origin 重画） |
| `si/` | Fig. S1–S8 |
| `vesta/` | 12 个结构的 `.vesta` 文件和 VESTA 导出的图 |

**结构图全部由 VESTA 3.5.8 画出**，脚本只负责写 `.vesta` 文件和调用 VESTA 导出。双击 `vesta/` 里的文件即可在 VESTA 中旋转、改色，再用 File → Export Raster Image 导出。VESTA 的许可要求引用：Momma, K.; Izumi, F. *J. Appl. Crystallogr.* **2011**, *44*, 1272–1276。

**待补数据：** 图中的灰色斜线。带隙和功率因子填进 `calculations/filling_series_2026-12-25/data/filling_series.csv`，晶格热导填进 `figures/data/kappa_L_300K.csv`，重画后斜线自动换成数据。

> **投稿前先看：** ACS 的 [AI 政策](https://researcher-resources.acs.org/publish/aipolicy)（2026-11-06）不允许用生成式 AI 制作“代表研究结果的图”，TOC 图也不能是 AI 生成的。本文件夹的作图脚本由 AI 编写，请先问编辑能否使用；若不能，用 `data/` 里的 CSV 和 `vesta/` 里的文件自己重画。`toc_layout_sketch` 只是排版示意，必须由作者重画。

## 五张正文图

| 图 | 一句话 | 状态 |
|---|---|---|
| 1 `fig1_which_metals_stay` | 30 种金属里，只有碱金属和 Ca、Sr、Ba 愿意留在笼里 | 完成 |
| 2 `fig2_empty_bands_predict` | 金属的电子住进空网络已有的能带，所以空网络能预测填充后的行为 | 完成 |
| 3 `fig3_filling_is_not_doping` | 电子数相同，排列不同，一个是金属，一个是半导体 | 等 25%、75% 和 qTP2 50% 的带隙 |
| 4 `fig4_new_edges_scatter_differently` | 填充后带边换了一批，散射随之改变，擅长导电的载流子类型反转 | 完成 |
| 5 `fig5_heat_remains` | 剩下的问题是晶格热导 | 等晶格热导；若迟迟不到，移到 SI |

## 图注（英文初稿）

**Figure 1.** Metals that stay in the cages. (a, b) Relaxed qHP network with Ba and qTP2 network with Sr in every cage, seen 42° away from the layer normal (drawn with VESTA). Gray, carbon; navy, bonds between cages. Headers: number of metals with a negative binding energy among those calculated in that network. (c) Binding energy per metal atom relative to the bulk metal (PBE+D3), the lowest of the values calculated for the isolated cage, qHP, and qTP2. A metal with a negative value stays in the cage; Li (pale) is marginal. Y stays only in qHP (−0.70 eV; qTP2: +0.82 eV) and Sc only in qHP (−0.38 eV; qTP2: +1.14 eV). (d) Binding energy against the experimental cohesive energy of the bulk metal. An atom that gains nothing in the cage would lie on the dashed line, and its distance from this line is the energy gained in the cage (arrows for Ba and Y).

**Figure 2.** Electrons of the metal enter bands that the empty network already has. (a–d) PBE bands of Ca- and Ba-filled qHP and qTP2 (color) on the bands of the empty networks (gray). The bands that take the electrons (dark gray, thick colored lines) are aligned by their mean energy, zero is their top in the filled network, and the number is the root-mean-square difference that remains. (e) Energy of electrons in the empty bands of metal-free qHP relative to qTP2 (gray line) and the DFT difference of the change in linking energy caused by the metal (symbols). Be and Mg keep their electrons and are placed at zero. (f, g) Effective acoustic deformation potential *E*₁ of the filled networks along *x* and *y* against the value read from the strained empty network at the edges of the gap above two added electrons per cage. Pale symbols and values in parentheses use the band edges of the empty network without added electrons instead.

**Figure 3.** Filling is not doping. (a, d) qHP with Na in every cage and with Ca in every second row of cages (drawn with VESTA); both have two metal electrons per cell. (b, e) Energy levels of the two cages of the cell in a two-site model made of the two lowest empty bands of the metal-free network. The energy difference of 0.30 eV is fitted to the PBE bands in (f). (c, f) PBE bands (color) on those of the empty network (gray), aligned by the mean energy of the two bands of the pair. Zero is the Fermi level in (c) and the top of the filled band in (f); the band gap is blue. (g, h) HSE06 gap against the share of filled cages. Dashed line: 0.2 eV, about 8 *k*B*T* at 300 K. Na is placed at zero because its pair of bands touches by symmetry. Hatched: not calculated yet.

**Figure 4.** The new band edges scatter carriers differently (300 K). (a, d) Power factor against carrier density for electrons in qHP along *x* and holes in qTP2 along *y*, with relaxation times from deformation potential theory (DPT) and the HSE06 gap applied as a rigid shift. Gray, empty network; labels, change of the maximum. (b, e) Change of the best power factor on filling (colored lines; geometric mean of two treatments of the HSE06 gap) and its three factors: band shape (the ratio at a fixed relaxation time), coupling to acoustic phonons (*E*₁²/*C*₂D), and the remaining factor, which follows the density of states available for scattering. Bars above 1 raise the power factor. (c, f) Best power factors of electrons and holes with DPT (solid) and with a fixed relaxation time of 10 fs (dashed). Each structure is taken along its better direction: *x* for electrons and *y* for holes, except empty qTP2 (*y* and *x*). Headers: range from the two treatments of the gap. DPT includes only acoustic phonons and gives an upper limit. Layer thickness, 7 Å.

**Figure 5.** What remains is heat. (a) Vibrational frequencies of the metal atom with the carbon cage fixed. Shaded: below 2 THz, the range that carries most of the lattice heat in empty qHP (ref: Dong et al.). (b) *ZT* at 300 K against an assumed lattice thermal conductivity κL, for the best electron (Ba@qHP) and hole (Ca@qTP2) conductors among the filled networks. Solid, relaxation time from DPT; dashed, 10 fs. (c) κL at 300 K. Diamonds, published calculations for empty qHP (left *x*, right *y*; refs: Dong et al., upper pair; Mortazavi, lower pair); star, experiment on few-layer sheets (ref: Meirzadeh et al.). Hatched: not calculated yet.

**TOC graphic（只是排版示意，须由作者重画）：** 左边是填金属的网络，右边是空网络的能带（灰）和填充后的能带（彩），中间一个箭头 2 e⁻。

### Supporting Information

**Figure S1.** Binding energy of 30 metals relative to the bulk metal in the isolated cage, qHP, and qTP2 (PBE+D3). Missing symbols were not calculated or did not converge.

**Figure S2.** Which metals give their electrons away. (a, b) Binding energy in the isolated cage against the cost of ionization, the sum of the first one (a) or two (b) ionization energies and the cohesive energy (experimental values), with and without the D3 dispersion correction. (c) Change of the linking energy of the cages caused by the metal; negative values favor the network. (d) Filled *s* level of Be and Mg and the lowest band of the network, which stays empty and keeps its width. (e) PBE gap expected from the bands of the empty network at the same electron count (gray) and calculated for the filled network (symbols); negative values are band overlaps.

**Figure S3.** Bands of the other filled networks on those of the empty network, drawn as in Figure 2a–d. Numbers: root-mean-square difference of the bands that take the electrons.

**Figure S4.** Two-site model for networks with every second cage filled. (a, b) The two lowest empty bands of qHP (gray), the same bands with an energy difference *D* between filled and empty cages (dashed), and the PBE bands of the half-filled networks (color). (c) PBE gap of the model against *D*. For qTP2 with a checkerboard arrangement, which is not calculated yet, the model gives an upper limit.

**Figure S5.** Power factor at 300 K with a fixed relaxation time of 10 fs. (a, b) Against carrier density. (c, d) At the best carrier density of each structure against the share of filled cages; vertical lines, range from two treatments of the HSE06 gap. Hatched: not calculated yet.

**Figure S6.** (a) Effective deformation potential, which combines longitudinal and transverse acoustic phonons of all directions. (b) Power factor for a fixed relaxation time (open) and with DPT (filled).

**Figure S7.** Arrangements of the metal atoms for filled shares of 25–100% (drawn with VESTA). “Start” marks starting structures of calculations that have not been done yet.

**Figure S8.** *ZT* against an assumed lattice thermal conductivity, with a fixed relaxation time of 10 fs at (a) 300 K and (b) 700 K and with (c) DPT at 700 K.

**Figure S9.** Where the band-edge states live (PROCAR, PBE, 160 *k*-points). (a) Ca@qHP 50% and Ba@qHP 50%: share of the band-edge projection on the metal-containing cage (blue), the empty cage (gray) and the metal atom (orange). (b) Na@qHP 100%: share on the two cages and the metal atom. (c) Share on cage 1 (the metal-containing cage in Ca/Ba; one of the two cages in Na) and (d) on the metal atom against the band offset from the VBM (0 = VBM, +1 = CBM). Percentages are shares of the classified atomic projection (cage carbons + metal), not fractions of the total wavefunction.

## 重画时用的规格（与正文图一致）

| 项目 | 数值 |
|---|---|
| 宽度 | 504 pt（7.0 in）；单栏图 ≤ 240 pt；高度连图注 ≤ 660 pt |
| 字体 | Arial / Helvetica（脚本用等宽度的 Liberation Sans）；轴标题 7.5 pt，刻度 6.5 pt，小图标号 9 pt 粗体；最小 5.4 pt，上下标 4.55 pt（ACS 下限 4.5 pt） |
| 线宽 | 坐标框 0.9 pt，数据 1.4–1.6 pt，空网络 3 pt；最细 0.5 pt（ACS 下限 0.5 pt） |
| 颜色 | 碱金属 `#239b76`，Ca `#d4691f`，Sr `#2f78bd`，Ba `#a3336b`，不填 `#878f98`；笼 `#5c656e`，笼间键 `#12406f`；标题条 `#dbe8f5` |
| 符号 | 碱金属 ▼，Ca ●，Sr ▲，Ba ■，不填 ◆；实心 = 电子，空心 = 空穴 |

## 投稿前要核对

- 图 2：qTP2 的吻合是定量的（误差只有带宽的 2–3%）；qHP 只能说是半定量（Na、Cs 17–23%，Ca、Sr、Ba 33–50%）。正文要写明。
- 图 2f：qHP 空穴的 E₁ 预测得不好，与直接用原来的带边相当。
- 图 3b、3e 是模型，能级差 D 是拟合值；图 S9 的 PROCAR 权重证明带边态在填金属的笼上（Ca 87/87%，Ba 89/94%；空笼 6–11%，金属原子 0–3%；Na 填满时两笼 47/53、54/46，金属 0%），但主要在笼的碳原子上，不是金属原子；百分比按所分类原子归一化，不是总电荷（Bader 仍缺）。
- 图 3a–c：Na@qHP 没有带隙是 PBE 的结果。半满的带只有 0.12 eV 宽，审稿人会问是不是 Mott 绝缘体；对称性只排除“能带绝缘体”。
- 图 4：结论建立在形变势理论上。用固定的 10 fs 时，只有 qHP 的载流子类型会反转。
- 图 4 的剪切模量取自不填金属网络的文献值（Peng, *Nano Lett.* 2023）。
- 图 5c：两组文献计算值的层厚约为 8.8 Å，本文功率因子用的是 7 Å；算 ZT 或直接比较时要换算成同一厚度。
- 图 S7 的 25%、75% 和 qTP2 50% 是起始结构；弛豫后若金属换了位置，要重画。
- 图 S2a：含 D3 时 Cs、Rb、K 不单调，去掉 D3 后单调。
