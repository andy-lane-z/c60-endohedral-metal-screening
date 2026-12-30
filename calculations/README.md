# 全部计算

434 个 VASP 计算的输入和输出，按轮次存放，另有几个只做后处理的文件夹。**按材料找原始文件，看 [`../materials/README.md`](../materials/README.md)；只想要数字，看 [`../data/`](../data/README.md)。**

- 每个计算一个文件夹：INCAR、POSCAR、KPOINTS、OSZICAR、CONTCAR、OUTCAR.gz、vasp.log、Slurm 记录。POTCAR、WAVECAR、CHGCAR 不入库。
- **[`CALCULATION_INDEX.csv`](CALCULATION_INDEX.csv)**：每个计算一行（路径、金属、宿主、任务类型、填充率、自旋、收敛、能量、磁矩、状态），用 Excel 打开后可以按列筛选。新数据放进来以后，运行 `python3 calculations/build_index.py` 重建。
- 状态：`ok` 可用（正常结束，末步电子收敛，弛豫的力不超过 0.02 eV/Å）；`check` 结束了但没有完全收敛；`failed` 没有正常结束；`no_outcar` 没有启动。
- 每一轮的 `report/` 是当时写的，有些结论后来已更正；以[总报告](../report/project_report.pdf)为准。

## 按轮次

| 文件夹 | 内容 | 可用 / 没有结果 |
|---|---|---|
| `round0_centre_start_32metals_2026-10/` | 最早的 32 种金属筛选，起点在笼心，**已作废**；审计见 `report_centre_start_audit.md` | 26 / 6 |
| `pilot_2026-11-18/` | Li、Mg 从偏心位置开始；空笼、空网络、块体参考 | 11 / 1 |
| `round2_2026-11-19/` | Mg@qHP 的自旋态；Li@C₆₀ 离子 | 3 / 0 |
| `round3a_2026-11-23/` | Na、K、Rb、Cs、Be、Ca、Sr、Ba | 35 / 0 |
| `round3b_2026-12-04/` | 3d 金属 Sc–Zn；Cs@qHP | 43 / 25 |
| `round4_2026-12-14/` | 4d 金属 Y–Cd 的孤立笼；7 个网络的能带、密网格、HSE06，qHP 中金属的振动 | 59 / 2 |
| `round5_2026-12-18/` | Ca、Ba@qHP 填一半；Ca、Sr、Ba@qHP 的 HSE06；空网络的应变 | 45 / 7 |
| `round6_2026-12-21/` | HSE06（空 qHP，Ca、Ba 填一半）；Ba 填一半的能带；Ca、Ba@qHP 的应变 | 39 / 7 |
| `round7_2026-12-25/` | Ca、Sr、Ba@qTP2 的能带、密网格、HSE06；Ca 填一半的能带；Ba 填一半的另外两种排列（没有完成） | 15 / 9 |
| `round8_2026-12-26/` | Ca、Sr@qTP2 的应变；Ca、Sr、Ba@qTP2 中金属的振动 | 39 / 0 |
| `round9_2026-12-27/` | 06、07、17 的失败记录和[原因](round9_2026-12-27/report/cause_and_fix_2026-12-27.md)；Ca、Ba@qHP 50% 和 Na@qHP 100% 的 PROCAR 笼权重 | 0 / 7（失败尝试，记录用） |
| `network_reference/` | qHP、qTP2 等网络的参考结构（POSCAR） | — |

## 后处理（没有新的 VASP 计算）

| 文件夹 | 内容 | 对应的总表 |
|---|---|---|
| [`transport_screening_2026-12-25/`](transport_screening_2026-12-25/README.md) | 固定弛豫时间的功率因子，10 个结构；没有带隙的 Na、Cs@qHP；Ba 填一半的三种排列 | 05、07、15 |
| [`transport_dpt_2026-12-25/`](transport_dpt_2026-12-25/README.md) | 形变势、弹性模量，由此得到的弛豫时间、功率因子、ZT，8 个结构（Ba@qTP2 只作估计） | 06、07 |
| [`empty_band_prediction_2026-12-26/`](empty_band_prediction_2026-12-26/README.md) | 空网络的能带能预测填充后的什么 | 10、12 |
| [`polymerisation_rigid_band_2026-12-25/`](polymerisation_rigid_band_2026-12-25/README.md) | 金属为什么更偏爱 qHP；哪些金属还要补算 qHP | 01、11 |
| [`filling_series_2026-12-25/`](filling_series_2026-12-25/README.md) | 不同填充率的对照表 | 03 |
| `transport_prelim_2026-12-21/` | 最早的功率因子，**已被 `transport_screening` 取代**；只有 Na、Cs@qHP 的曲线还在用 | — |

## 按物理量找原始文件

| 需要 | 位置 |
|---|---|
| 弛豫后的结构 | 每个弛豫文件夹的 `CONTCAR` |
| 块体金属参考 | `*/calculations/<金属>/0_REF_<金属>_bulk_metal/`，4d 在 `round4…/calculations/4d_isolated/`，Li、Mg 在 `pilot…/calculations/` |
| PBE 能带（Γ–X–U–Y–Γ） | 空网络和 qHP 填满：`round4…/calculations/transport_stage1/<体系>/2_bands/`；qTP2 填满：`round7…/calculations/electronic/A_qTP2_<金属>_full_filling/2_bands/`；填一半：Ca 在 `round7…/calculations/stage4/Ca_qHP_50pct_bands/`，Ba 在 `round6…/calculations/bands/Ba_qHP_50pct/` |
| 密网格（功率因子和态密度的输入） | 同样的体系文件夹，`3_dense_dos_boltztrap/`；填一半：`round5…/calculations/filling_50pct/`。vasprun.xml 在 Releases |
| HSE06 | 空 qHP 和填一半：`round6…/calculations/hse_gap/`；空 qTP2：`round4…/transport_stage1/qTP2_pristine/5_hse_gap_optional/`；qHP 填满：`round5…/calculations/transport_stage2/hse_gap/`；qTP2 填满：`round7…/electronic/A_qTP2_*/4_hse_gap/` |
| 应变 | 空网络：`round5…/calculations/transport_stage2/adp_strain/`；Ca、Ba@qHP：`round6…/calculations/adp_strain/`（Ca 沿 y 的 +1% 在 `round7…/calculations/stage4/`）；Ca、Sr@qTP2：`round8…/calculations/dpt/` |
| 金属的振动 | qHP：`round4…/transport_stage1/<体系>/4_metal_hessian/`；qTP2：`round8…/calculations/hessian/` |
| 功率因子随浓度的曲线 | `transport_screening…/btp2/`（固定弛豫时间）；`transport_dpt…/data/dpt_*_rigid.csv.gz`（DPT） |
