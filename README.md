# C60 内嵌金属与二维 qHP / qTP 富勒烯网络

30 种金属（碱金属、碱土、3d、4d）内嵌于 C60 笼并组装为二维 qHP、qTP 网络的第一性原理计算：结构与能量、电子结构、
金属振动、形变势和输运。

**先看这里：**

- **[report/project_report.html](report/project_report.html)**：总报告（下载后用浏览器打开）。包括全部数据、图、结论、规律，以及还缺哪些数据。
- **[report/paper_report.html](report/paper_report.html)**：论文主线报告（*J. Phys. Chem. Lett.* 版）。包括主线、题目、摘要、五张正文图和图注、投稿规范核对、待补清单。
- **[PROJECT_STATUS.md](PROJECT_STATUS.md)**：项目状态、下一步、各轮更正记录（各方同步用）。

## 目录

| 文件夹 | 内容 |
|---|---|
| [`calculations/`](calculations/README.md) | 全部已完成的计算（输入 + 输出），按轮次分文件夹；`CALCULATION_INDEX.csv` 是全部 372 个计算的索引 |
| [`figures/paper/`](figures/paper/README.md) | **论文图**：5 张正文图、8 张 SI 图、TOC 草图、VESTA 结构文件和英文图注 |
| [`figures/`](figures/README.md) | 总报告用的图：`panels/` 每个小图单独一张，`data/` 每个小图的作图数据，`combined/` 拼好的图；脚本 `make_figures.py` |
| [`inputs/`](inputs/README.md) | 提交到集群用的输入包（transport stage 1–4、electronic screening 等；第 7 轮已运行） |
| `report/` | 总报告（`make_report.py`）和论文主线报告（`make_paper_report.py`） |

重新生成图和报告：

    python3 figures/make_figures.py && python3 report/make_report.py
    python3 figures/make_paper_figures.py && python3 figures/make_si_figures.py && python3 report/make_paper_report.py

新一轮数据上传后重建计算索引：

    python3 calculations/build_index.py

POTCAR、WAVECAR、CHGCAR 不入库（VASP 许可 / 体积）。部分大文件在 GitHub Releases：`round3b-2026-12-04`（3d 的 OUTCAR）、
`round5-2026-12-18`（50% 填充的密网格 vasprun.xml）、`round7-2026-12-25`（qTP2 满填的 3 个密网格 vasprun.xml）。

## 主要结论（截至 2026-12-26）

1. 原 32 金属"置于笼心"的筛选不能说明稳定性：笼心受力按对称性为零。改用偏心起点。
2. 只有 s 区金属能稳定内嵌：qHP 中 Ba −1.60、Sr −1.22、Ca −0.95、K −0.74、Cs −0.65、Rb −0.62、Na −0.35、Li −0.02 eV/金属；
   Mg、Be 和全部 3d、4d 金属不稳定。
3. 稳定性由金属失去电子的代价决定。转移的电子住进网络原有的空能带；qHP 的空能带更低，所以更受益。
   只看不填金属的网络，就能预测填充后的能带形状和新带边的形变势，见 [`calculations/empty_band_prediction_2026-12-26/`](calculations/empty_band_prediction_2026-12-26/README.md)。
4. 碱土填充 qHP 在 HSE06 下是窄隙半导体（0.20–0.51 eV），碱金属填充是金属；qHP 电子是准一维的。
5. 初步输运：Ba@qHP n 型功率因子约 17 μW cm⁻¹ K⁻²（τ = 10⁻¹⁴ s）。晶格热导尚未计算，还没有 ZT。
6. qTP2 满填 Ca/Sr/Ba 的 HSE06 隙为 0.462 / 0.338 / 0.141 eV（间接，VBM 在 Y、CBM 在 U）；PBE 下 Ba@qTP2 是金属。
   按 0.2 eV 的筛选标准 Ca、Sr 通过，Ba 不通过。**Sr/Ca@qTP2 的 p 型功率因子是目前最高的**（≈ 94% 填充，300 K 23–27 μW cm⁻¹ K⁻²，
   τ = 10⁻¹⁴ s），见 [`calculations/transport_screening_2026-12-25/`](calculations/transport_screening_2026-12-25/README.md)。qTP2 的 HSE 隙对 Ca/Sr 大于 qHP、对 Ba 小于 qHP。
7. 满填 Ca/Ba@qHP 的 ADP 用核处静电势参考重算（Ca y 补上第 5 个应变点）：C2D 183.3/148.2（Ca x/y）、192.9/147.9 N/m（Ba x/y）；
   E1 很小，ADP 迁移率只作上限；Ba y 的带边拟合 R² 0.40–0.77，不可用。Ba 50% 的两种新排列（之字链、双排）在弛豫后期
   EDWAV 中断（24/32 步，Fmax 0.025/0.031 eV/Å）；由末步得到初步值：两种排列都有带隙，与有序排列的能差 < 10 meV/Ba。

8. 满填 Sr/Ca@qTP2 的形变势（第 8 轮）：C2D 143.3 / 145.6（Sr x/y）、144.2 / 146.5 N/m（Ca x/y）；E1(e) −3.50 / −3.47 eV（x）、−3.83 / −3.57 eV（y），比 qHP 满填大 2–3 倍。
   用 DPT 的 τ（计入所有方向的声子），p 型沿 y 的 PF 为 368–491（Sr）/ 459–514（Ca）μW cm⁻¹ K⁻²，约为不填时的 2–3 倍；n 型沿 x 为 113–146 / 108–140。
   qHP 中最高的是不填的 p 型 2308–2449 和满填 Ba 的 n 型 1207–1653。这些都是只含声学声子的上限。Sr@qTP2 在拉伸下 PBE 带边重叠（x +1%、y +0.5%、y +1%），Ca 始终有隙。
9. qTP2 金属局部振动（第 8 轮，笼固定）：Ca 3.19 / 3.34 / 8.27、Sr 1.36 / 1.42 / 4.60、Ba 0.83 / 0.85 / 2.95 THz，无虚频；qTP2 比 qHP 软 0.3–0.5 THz。
   Ba 最软但 qTP2 带隙仅 0.141 eV；Sr@qTP2（带隙 0.338 eV，1.36 THz）与 Ba@qHP（0.203 eV，1.23 THz）是 κ_L 的首选候选。Ba 50% 两种排列的 SCF/DOS（06/07）在 ALGO=Normal 下电子发散
   （约 10⁸ eV；BRMIX / Sub-Space-Matrix not hermitian），已停止并保留原始输出，改用 1b_scf_algo_all 重试；暂无确认的带隙与排列能差。

第 7 轮（输运第四阶段 + 电子筛选）见 [`calculations/round7_2026-12-25/README.md`](calculations/round7_2026-12-25/README.md)；
第 8 轮（Sr/Ca@qTP2 形变势 + qTP2 金属振动）见 [`calculations/round8_2026-12-26/README.md`](calculations/round8_2026-12-26/README.md)。
