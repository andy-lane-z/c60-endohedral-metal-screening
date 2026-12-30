# 笼内填金属的二维 C₆₀ 网络

把 30 种金属放进 C₆₀ 笼里，组成二维 qHP、qTP2 网络，用第一性原理计算回答：哪些金属留得住，电子去了哪里，填几个笼、怎么排对带隙和热电性能有什么影响。

![哪些金属留得住](figures/paper/fig1_which_metals_stay.png)

## 从这里开始

| 想看什么 | 打开 |
|---|---|
| **结论、图、引用时的注意事项** | [`report/project_report.pdf`](report/project_report.pdf) |
| **每种材料一行：** 结果、原始文件夹、还缺什么 | [`materials/README.md`](materials/README.md) |
| **全部数字** | [`data/C60_data.xlsx`](data/C60_data.xlsx)，说明见 [`data/README.md`](data/README.md) |
| 现在的状态，下一步 | [`PROJECT_STATUS.md`](PROJECT_STATUS.md) |
| 等计算的任务和输入 | [`inputs/README.md`](inputs/README.md) |

## 主要结论（2026-12-30）

1. **30 种金属里 10 种留得住，20 种留不住，全部判定完了。** 留得住的是碱金属、Ca、Sr、Ba，以及 qHP 中的 Sc（−0.38 eV）和 Y（−0.70 eV）；Sc、Y 在 qTP2 中分别为 +1.14、+0.82 eV，都留不住。qHP 中的结合能：Ba −1.60、Sr −1.22、Ca −0.95、K −0.74、Y −0.70、Cs −0.65、Rb −0.62、Sc −0.38、Na −0.35、Li −0.02 eV。
2. **原因是容易失去电子，不是色散力。** 电子住进网络本来就有的空能带；qHP 的空能带更低，所以 qHP 更受益。
3. **填充率不是掺杂量。** 平均每笼 1 个电子时，Ca、Ba 填一半的 qHP 有 0.51、0.38 eV 的带隙，Na、Cs 填满的 qHP 是金属（后者只算了 PBE）。
4. **Ca、Sr、Ba 填满后仍有带隙（HSE06）：** qHP 为 0.33、0.25、0.20 eV，qTP2 为 0.46、0.34、0.14 eV。
5. **功率因子的排名取决于弛豫时间。** 固定 10 fs 时 qTP2 的空穴最高；用形变势理论（DPT）时，空 qHP 的空穴最高，其次是 Ba@qHP 的电子。DPT 只含声学声子，是上限。
6. **带边电子住在填金属的笼的碳原子上，不是金属原子上。** PROCAR 显示 Ca、Ba 填一半时 87–94% 的带边投影在含金属的笼上，空笼 6–11%，金属原子本身只有 0–3%；Na 填满时两个笼 47/53、54/46，金属 0%。这直接支持“电子住在填金属的笼里”的模型，但百分比是所分类原子的投影份额（每带约 0.51–0.54），不是总电荷，Bader 仍缺。
7. **还不能下结论的：** 哪种填充率最好（37 个结构里 13 个算完、8 个算了一部分、16 个还没有算；Ba@qHP 25% 只完成部分弛豫，有错误步）；ZT 能到多少（没有算过晶格热导）。

**进度：** 要比较的 37 个结构，13 个全部算完，8 个算了一部分，16 个还没有算。先补齐稳定性和 L1 电子输运，比较趋势，再选结构做 L2 和晶格热导率。17 和其余 11 个大晶胞已停（2026-12-30）：17 的 21 个收敛离子步里有 4 步受力是错的（两节点并行随机算错，见[说明](calculations/round10_2026-12-29/report/task17_random_errors_2026-12-29.md)），仍未收敛；大晶胞暂停，其余 12 个小晶胞继续排队。

## 目录

| 文件夹 | 内容 |
|---|---|
| [`report/`](report/README.md) | 总报告、论文主线报告（PDF 和 HTML） |
| [`materials/`](materials/README.md) | **材料总览：** 每个结构每一步的结果和原始文件夹，弛豫后的结构 |
| [`data/`](data/README.md) | **数据总表：** 15 个 CSV 和一个 Excel |
| [`figures/`](figures/README.md) | 全部图（PDF、PNG）和每张图的数据 |
| [`calculations/`](calculations/README.md) | 434 个计算的输入和输出，按轮次存放；分析脚本 |
| [`inputs/`](inputs/README.md) | 提交到集群的输入 |
| [`docs/`](docs/PROJECT_HISTORY.md) | 以前各轮的分析、更正和决定 |

有新结果后，运行 `bash report/update.sh`，重新生成索引、总表、材料总览、图和报告。

POTCAR、WAVECAR、CHGCAR 不入库。大文件在 [Releases](https://github.com/andy-lane-z/c60-endohedral-metal-screening/releases)：`round3b-2026-12-04`（3d 金属的 OUTCAR）、`round5-2026-12-18` 和 `round7-2026-12-25`（密网格的 vasprun.xml）。
