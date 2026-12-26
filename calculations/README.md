# 计算数据总目录

所有已完成的 VASP 计算（输入 + 输出）都在这里，按计算轮次分文件夹；每个计算文件夹包含
INCAR / POSCAR / KPOINTS / OSZICAR / CONTCAR / OUTCAR.gz / vasp.log / Slurm 记录（POTCAR、WAVECAR、CHGCAR 不入库）。

- **`CALCULATION_INDEX.csv`**：全部 372 个计算的一行一条索引（路径、金属、宿主、任务类型、填充率、自旋、
  是否正常结束、离子步数、末步 SCF 步数、Fmax、能量、磁矩、状态）。用 Excel 打开后按列筛选即可找到任何计算。
  新数据上传后运行 `python3 calculations/build_index.py` 重建。
- 状态：`ok` = 正常结束、末步 SCF 未到 NELM、弛豫的 Fmax ≤ 0.02 eV/Å；`check` = 结束但 SCF 到 NELM 或力偏大；
  `failed` = 未正常结束；`no_outcar` = 任务未启动（集群环境错误）或尚未上传。

## 按轮次

| 文件夹 | 内容 | 计算数（ok / 失败） | 报告 |
|---|---|---|---|
| `round0_centre_start_32metals_2026-10/` | 原始 32 金属"置于笼心"筛选及审计（对称性陷阱） | 32（26 / 6） | `report_centre_start_audit.md` |
| `network_reference/` | qHP、qTP 网络的参考结构（POSCAR） | — | — |
| `pilot_2026-11-18/` | Li、Mg 偏心起点：孤立笼、qHP、qTP2、块体与空笼参考 | 12（11 / 1） | `report/` |
| `round2_2026-11-19/` | Mg@qHP 自旋态重算，[Li@C60]⁺ 校准 | 3（3 / 0） | `report/` |
| `round3a_2026-11-23/` | s 区：Na K Rb Cs Ca Sr Ba Be | 35（35 / 0） | `report/` |
| `round3b_2026-12-04/` | 3d：Sc–Zn，另加 Cs@qHP（OUTCAR 在 Release `round3b-2026-12-04`） | 68（43 / 25） | `report/` |
| `round4_2026-12-14/` | 4d 孤立笼（Y–Cd）；输运第一阶段：7 个体系的 SCF、能带、密网格 DOS、金属 Hessian、HSE | 61（58 / 3） | `report/` |
| `round5_2026-12-18/` | 50% 填充（Ca、Ba）；HSE；无金属网络的 ADP 应变；25/75% 失败记录 | 52（45 / 7） | `report/` |
| `round6_2026-12-21/` | HSE（无金属、Ca50%、Ba50%）；Ba50% 能带；Ca/Ba@qHP 满填 ADP 应变；25/75% 重跑记录 | 46（39 / 7） | `report/` |
| `round7_2026-12-25/` | 输运第四阶段：Ca@qHP y+1% 静态、Ca 50% 能带、Ba 75% SCF 诊断（启动失败）；电子筛选 A 组 Ca/Sr/Ba@qTP2 满填（PBE/HSE）；B 组 Ba 50% 两种排列（EDWAV 未完成） | 24（15 / 9） | `report/` |
| `round8_2026-12-26/` | 输运第五阶段：Sr/Ca@qTP2 形变势应变系列（各 9 点）；qTP2 金属局部 Hessian（Ca/Sr/Ba）；Ba 50% 两排列 SCF/DOS 待重试 | 39（39 / 0） | `report/` |
| `transport_prelim_2026-12-21/` | 本地 BoltzTraP2 后处理（9 个体系，HSE 剪刀，常数 τ）和 ADP 拟合 | 后处理 | `README.md` |
| `polymerisation_rigid_band_2026-12-25/` | 为什么转移电子稳定 qHP 而不稳定 qTP：刚性能带估计与 DFT 聚合能之差的对比 | 后处理 | `scripts/rigid_band.py` |
| `filling_series_2026-12-25/` | 不同填充率结构的对照表（结合能、晶格、带隙、PF；待算的填充率也列出） | 后处理 | `scripts/collect.py` |
| `transport_dpt_2026-12-25/` | 形变势理论（DPT）的弛豫时间，以及由此得到的 PF、ZT（6 个体系） | 后处理 | `README.md` |
| `empty_band_prediction_2026-12-26/` | 空网络的能带能预测填充后的什么：能带形状、网络偏好、形变势、半填充模型（论文新主线） | 后处理 | `README.md` |
| `transport_screening_2026-12-25/` | 电子筛选：10 个体系的 PF（含 Ca/Sr/Ba@qTP2，两种 HSE 修正）、ZT 对 κ_L、Ba 50% 三种排列的初步带隙和能差 | 后处理 | `README.md` |

## 按物理量查找

| 需要的数据 | 位置 |
|---|---|
| 结合能、聚合能、金属位移（逐金属汇总） | `round3a_2026-11-23/data/round3a_per_metal.csv`（s 区），`round3b_2026-12-04/data/round3b_per_metal.csv`（3d），`round4_2026-12-14/data/4d_isolated_per_metal.csv`（4d），Li/Mg：`pilot_2026-11-18/data/`、`round2_2026-11-19/data/` |
| 每个结构优化的收敛、自旋、应力、键数 | 各轮 `data/*_cases.csv`；总表 `CALCULATION_INDEX.csv` |
| 弛豫后的结构 | 每个计算文件夹的 `CONTCAR` |
| 块体金属参考 | `*/calculations/<M>/0_REF_<M>_bulk_metal/` |
| PBE 能带（Γ–X–U–Y–Γ） | `round4_2026-12-14/calculations/transport_stage1/<体系>/2_bands/`；Ba 50%：`round6_2026-12-21/calculations/bands/Ba_qHP_50pct/`；Ca 50%：`round7_2026-12-25/calculations/stage4/Ca_qHP_50pct_bands/`；qTP2 满填：`round7_2026-12-25/calculations/electronic/A_qTP2_*_full_filling/2_bands/` |
| 密网格本征值、DOS（BoltzTraP 输入） | `round4_2026-12-14/calculations/transport_stage1/<体系>/3_dense_dos_boltztrap/`，50%：`round5_2026-12-18/calculations/filling_50pct/`（vasprun.xml 在 Release `round5-2026-12-18`），qTP2 满填：`round7_2026-12-25/calculations/electronic/A_qTP2_*_full_filling/3_dense_dos_boltztrap/`（vasprun.xml 在 Release `round7-2026-12-25`） |
| HSE06 带隙 | `round4_2026-12-14/data/transport_stage1.csv`（100%），`round6_2026-12-21/data/gap_comparison.csv`（0/50/100% 汇总），`round7_2026-12-25/data/qTP2_full_filling.csv`（qTP2 满填） |
| 金属振动频率（Hessian） | qHP：`round4_2026-12-14/data/transport_hessian.csv`；qTP2：`round8_2026-12-26/data/hessian_qTP2.csv`（对比：`hessian_comparison.csv`） |
| ADP 应变（C2D、E1） | 无金属网络：`round5_2026-12-18/data/adp_summary.csv`；Ca/Ba@qHP：`round6_2026-12-21/calculations/adp_strain/`，拟合：`transport_prelim_2026-12-21/adp_*_qHP.json`；补 Ca y+1% 后的 5 点拟合（核处参考）：`round7_2026-12-25/data/adp_stage4_core.csv` 和 `adp_Ca_qHP.json` / `adp_Ba_qHP.json` |
| Seebeck、电导、功率因子 | `transport_screening_2026-12-25/btp2/btp2_<体系>_rigid.csv.gz`（10 个体系，固定 τ，剪刀值已更正，报告和论文图用这一版）；汇总 `transport_screening_2026-12-25/data/`；DPT τ：`transport_dpt_2026-12-25/data/dpt_summary.csv`（6 个体系）；Na、Cs@qHP 只在旧版 `transport_prelim_2026-12-21/btp2/` |
| 形变势 E1 / DPT 弛豫时间 | `transport_dpt_2026-12-25/data/deformation_potentials.csv`、`dpt_summary.csv`（6 个体系）；应变原始数据：`round5/6/7/8` 的 `adp_strain`/`dpt`；qTP2 的 C2D/E1 表：`round8_2026-12-26/data/dpt_stage5_fits.csv` |
| DPT 弛豫时间与由此得到的 PF、ZT | `transport_dpt_2026-12-25/data/`（6 个体系；E1 以两侧真空能级平均值为参考，计入所有方向的纵波和横波声子） |
| 作图数据 | `../figures/data/<小图名>.csv` |

尚未运行的输入包在 `../inputs/`。
