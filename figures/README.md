# 图

`python3 figures/make_figures.py` 从 `../calculations/` 读取数据，一次生成全部图：

- `panels/<小图>.pdf/.png`：每个小图单独一张（无字母标号），可直接拼版；
- `data/<小图>.csv`：该小图中画出的每个数字；
- `combined/<图>.pdf/.png`：拼好的多面板图（带 a、b、c 标号）。

PDF 为矢量（字体嵌入），PNG 为 600 dpi；宽度按双栏 180 mm / 单栏 88 mm 设计，字号 6.5–7.5 pt。

| 图 | 小图 | 内容 | 数据来源 |
|---|---|---|---|
| 1 | a | 32 种金属"置于笼心"优化的离子步数（按原分类着色） | `round0…/data/screening_summary.csv` |
| 1 | b | 笼心起点与偏心起点的最终金属偏移（对数轴） | 同上；偏心起点见图 5 |
| 2 | — | 30 种金属在孤立笼、qHP、qTP 中相对块体金属的结合能 | `round3a/3b/4` 的 per_metal 表；Li、Mg 为 pilot/round2 |
| 3 | a, b | 碱金属、碱土：结合能对电离代价 ΣI + E_coh（PBE+D3 与纯 PBE） | 同上 + pilot / round3a 的 OUTCAR |
| 3 | c | 过渡金属：E_bind − E_coh 对族数（3d、4d） | 同上 |
| 4 | — | 聚合能变化 ΔE_poly（每笼） | per_metal 表 |
| 5 | — | 金属偏离笼心的距离 | per_metal / cases 表 |
| 6 | a–f | PBE 能带：qHP、qTP（无金属）、Na、Ca、Ba（满填）、Ba 50% | `round4…/transport_stage1/*/2_bands`，`round6…/bands` |
| 7 | a | 带隙随填充率（PBE、HSE06） | `round6…/data/gap_comparison.csv` |
| 7 | b | 费米能附近 DOS | `round4…/data/transport_dos_near_ef.csv` |
| 8 | a–c | 300 K 的 n 型 \|S_xx\|、n 型 PF_xx、p 型 PF_yy 随载流子浓度（初步） | `transport_prelim_2026-12-21/btp2/` |
| 9 | — | 笼内金属的振动频率（Hessian） | `round4…/data/transport_hessian.csv` |
| S1 | a–h | Ca、Ba@qHP 的 ADP 应变拟合（能量、带边，碳核静电势为参考） | `round6…/calculations/adp_strain/` |
