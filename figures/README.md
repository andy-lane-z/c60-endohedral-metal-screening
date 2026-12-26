# 图

**论文图在 `paper/`**（正文图 `make_paper_figures.py`，SI 图 `make_si_figures.py`，样式 `paper_style.py`，结构图 `vesta_structures.py`；图注和规格见 `paper/README.md`）。本页其余内容是总报告用的图。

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
| 6 | a–i | PBE 能带：qHP、qTP（无金属）、Na、Ca、Ba@qHP（满填）、Ba 50%、Ca 50%@qHP、Ca、Sr@qTP（满填） | `round4…/transport_stage1/*/2_bands`，`round6…/bands`，`round7…/stage4/Ca_qHP_50pct_bands`，`round7…/electronic/A_qTP2_*/2_bands` |
| 7 | a | 带隙随填充率（PBE、HSE06） | `round6…/data/gap_comparison.csv` |
| 7 | b | 费米能附近 DOS | `round4…/data/transport_dos_near_ef.csv` |
| 7 | c | 两种网络 0% 与 100% 填充的带隙（PBE、HSE06） | `round6…/data/gap_comparison.csv`（qHP），`transport_screening_2026-12-25/data/scissors.csv`（qTP） |
| 8 | a–c | qHP，300 K：n 型 \|S_xx\|、n 型 PF_xx、p 型 PF_yy 随载流子浓度 | `transport_screening_2026-12-25/btp2/*_rigid.csv.gz` |
| 8 | d–f | qTP，300 K：p 型 \|S_yy\|、p 型 PF_yy、n 型 PF_yy | 同上 |
| 9 | — | 笼内金属的振动频率（Hessian）：qHP（空心）与 qTP2（实心） | `round4…/data/transport_hessian.csv`、`round8…/data/hessian_qTP2.csv` |
| 10 | a–d | 不同填充率结构的功率因子（300 K，各取自己的最佳载流子浓度）：qHP n、qHP p、qTP n、qTP p；竖条为两种 HSE 修正的范围，灰色为尚未计算 | `filling_series_2026-12-25/data/filling_series.csv`（固定 τ）|
| S1 | a–h | Ca、Ba@qHP 的应变拟合（能量、带边，两侧真空能级平均值为参考） | `round6…/calculations/adp_strain/`；Ca 沿 y +1%：`round7…/stage4/` |
| S2 | — | Ba@qTP（满填）的 PBE 能带 | `round7…/electronic/A_qTP2_Ba_full_filling/2_bands` |

## 绘图数据列说明（重新绘图用）

每个 `data/*.csv` 对应 `panels/` 里同名小图，一张小图画出的所有数字都在里面。下表是列名和单位。

| 文件 | 列 | 说明 |
|---|---|---|
| `fig1a` | metal, classification, ionic_steps, final_fmax_eVA | 笼心起点：原分类（pass/pending/fail）、离子步数、末步最大力 (eV/Å) |
| `fig1b` | metal, disp_centre_start_A, disp_offcentre_start_A | 笼心起点与偏心起点优化后金属偏离笼心 (Å)；原图用对数轴 |
| `fig2` | metal, host, binding_eV | 结合能 = E(M@宿主) − E(宿主) − E(块体金属每原子)，eV/金属；host = iso / qHP / qTP2；负值 = 稳定 |
| `fig3a`、`fig3b` | metal, ionisation_cost_eV, binding_pbe_d3_eV, binding_pbe_only_eV | 电离代价 ΣI + E_coh（实验值）对孤立笼结合能；PBE+D3 与去掉 D3 两组 |
| `fig3c` | metal, group, binding_eV, Ecoh_exp_eV, binding_minus_Ecoh_eV | 过渡金属：族数 3–12，E_bind − E_coh |
| `fig4` | metal, host, dE_poly_eV_per_cage | 聚合能变化（每笼）：负值 = 金属使网络更稳定 |
| `fig5` | metal, host, displacement_A | 金属偏离笼心 (Å) |
| `fig6a–i`、`figS2` | k_index, k_dist_invA, k_label, band, occupied, E_minus_ref_eV, energy_reference, pbe_gap_eV | PBE 能带，只存 E_ref 附近 ±8 条带。k_label 非空处是高对称点（Γ–X–U–Y–Γ），画竖线用；occupied = 价带/导带着色；有带隙时以 VBM 为零点，金属和半金属（Na@qHP、Ba@qTP）以 E_F 为零点 |
| `fig7a` | system, method, filling_pct, gap_eV | 带隙随填充率，method = PBE / HSE06 |
| `fig7b` | system, E_minus_EF_eV, dos | E_F 附近 DOS（states eV⁻¹ cell⁻¹） |
| `fig7c` | host, metal, filling_pct, method, gap_eV | 两种网络的带隙；负值 = 能带重叠 |
| `fig8a–f` | system, carrier, component, T_K, n2D_cm2, quantity, value, unit | BoltzTraP2 输运，300 K，剪刀值取同一批 k 点上的 HSE 隙 − PBE 隙；n2D 为载流子面密度 (cm⁻²)；S 为绝对值 (μV/K)，PF 单位 μW cm⁻¹ K⁻²（τ = 10⁻¹⁴ s，有效厚度 7 Å） |
| `fig9` | system, host, freq_THz, metal_offset_A | 笼内金属振动频率（Hessian）与金属偏心；host = qHP / qTP2（qTP2 只有 Ca、Sr、Ba） |
| `fig10a–d` | host, metal, filling_pct, carrier, direction, PF_min_uW_cmK2, PF_max_uW_cmK2 | 每行一个计算过的结构；min/max 为两种 HSE 修正；direction 为 PF 较大的方向；单位同 fig8 |
| `figS1a–h` | metal, direction, strain_pct, dE_meV（或 dVB_meV, dCB_meV） | ADP 应变：总能变化（meV/胞）与带边移动（固定在未应变带边的 k 点，以两侧真空能级平均值为参考）；E1 = 带边对应变的斜率 |

原图配色：宿主 孤立笼 `#257de0` / qHP `#f47230` / qTP `#00b894`；Ca `#257de0`、Ba `#f47230`、Sr `#00b894`，无金属 `#4d4d4d`。字体 Liberation Sans（与 Arial 字宽相同），6.5–7.5 pt。`make_figures.py` 要读仓库里的 `calculations/`，单独拿出来不能运行；重新绘图直接读 `data/*.csv` 即可。
