# 输入包（提交到集群用）

每个文件夹都是当时生成的一套完整输入（INCAR / POSCAR / KPOINTS / run.slurm / POTCAR_SPEC），其中有各自的 README。
**算完的结果不在这里**，在 `../calculations/` 对应轮次中。

| 输入包 | 用途 | 状态 | 结果位置 |
|---|---|---|---|
| `full_screen_inputs/` | 28 种金属的结构优化（块体、孤立笼、qHP、qTP2） | s 区与 3d 已算；4d 网络部分不再需要 | `round3a_2026-11-23/`、`round3b_2026-12-04/` |
| `round3c_4d_isolated_inputs/` | 4d 金属只算孤立笼 | 已算 | `round4_2026-12-14/calculations/4d_isolated/` |
| `transport_stage1_inputs/` | 7 个体系的 SCF、能带、密网格 DOS、Hessian、HSE | 已算 | `round4_2026-12-14/calculations/transport_stage1/` |
| `transport_stage2_inputs/` | 25/50/75% 填充、HSE、无金属网络 ADP | 已算（25/75% 发散） | `round5_2026-12-18/` |
| `transport_stage3_inputs/` | HSE（0/50%）、Ba50% 能带、Ca/Ba 满填 ADP | 已算 | `round6_2026-12-21/` |
| `transport_stage4_inputs/` | Ca y+1% 静态、Ca50% 能带、Ba75% SCF 诊断；BoltzTraP2 + ADP 批处理脚本 | 已算（Ba75% 的 T1/T2/T3 因 node909 的 MPI 故障未启动，不再重投） | `round7_2026-12-25/calculations/stage4/` |
| `electronic_screening_inputs/` | 电子筛选：Ca/Sr/Ba@qTP2 满填（SCF、能带、密网格、HSE）；Ba@qHP 50% 两种超胞排列 | A 组 12/12 已算；B 组弛豫 EDWAV 中断，改由第五阶段做单点 | `round7_2026-12-25/calculations/electronic/` |
| `transport_stage5_inputs/` | Ba@qHP 50% 两种排列的单点 + DOS；Ca/Sr/Ba@qTP2 金属振动 | **部分完成**：金属振动 3/3 已算；Ba50% 单点 + DOS 在 ALGO=Normal 下发散（~10⁸ eV），保留原始输出，改用 1b_scf_algo_all 重试 | `round8_2026-12-26/`（振动）；Ba50% 待重试 |
| `transport_stage6_dpt_inputs/` | Sr@qTP2、Ca@qTP2、Ba@qHP 50% 的应变系列，用于 DPT 弛豫时间 | **部分完成**：Sr@qTP2、Ca@qTP2 已算；Ba@qHP 50% 待算 | `round8_2026-12-26/`；`transport_dpt_2026-12-25/` |
| `transport_stage7_filling_inputs/` | 部分填充：Ca、Ba@qHP 25%、75%；Sr、Ca@qTP2 25%、50%、75%（弛豫 → SCF → 密网格，qTP2 50% 另加 HSE） | **待提交**，先交两个试跑 | — |
| `transport_stage8_check_inputs/` | 论文的两个补充计算：Sr@qHP 填 50%（弛豫 → SCF → 能带 → 密网格 → HSE）；Na@qHP 的三种自旋状态（两个笼相反、无磁矩、相同），PBE 起步，HSE06 | **待提交** | — |

**待提交的任务已整理成任务包**（每个任务一个文件夹，带检查、提交、查看进度、打包结果的脚本和说明）：`task_package/`。
还没算的在两个包里，互不影响：`C60_next_tasks_2026-12-26`（任务 06–18，第五至七阶段）和 `C60_tasks_19-22_Sr50_Na_spin`（任务 19–22，第八阶段）。
生成：`python3 inputs/task_package/make_package.py 输出文件夹 包名`。
`task_package/cage_weights.py` 在集群上把 PROCAR 算成小表（每条能带有多少在哪个笼上），不用传 PROCAR。

POTCAR 不入库。在要提交的目录下运行：

    for d in $(find . -name POTCAR_SPEC -printf '%h\n'); do (cd "$d"; for p in $(cat POTCAR_SPEC); do cat $POTDIR/$p/POTCAR; done > POTCAR); done
