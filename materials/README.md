# 每种材料算到哪一步，原始文件在哪

- 表里的数字就是结果，**点数字打开它的原始文件夹**（INCAR、KPOINTS、POSCAR、CONTCAR、OSZICAR、OUTCAR、EIGENVAL）。
- **任务 NN** = 还没有算，点开是输入文件夹。— = 不用算（没有带隙的网络不需要 HSE06 和形变势）。
- 弛豫后的结构统一命名，放在 [`structures/`](structures/)，可用 VESTA 打开。
- 本页由 `make_materials.py` 生成，新结果进仓库后重新运行 `bash report/update.sh`。

## 1 网络结构

要比较的结构共 37 个：**13 个全部算完，8 个算了一部分，16 个还没有算**。结合能为负 = 金属留在笼里。
功率因子单位 μW cm⁻¹ K⁻²，300 K，取最好的载流子和方向，范围来自两种 HSE06 带隙修正；没有带隙的网络按填充后的电子数。各列的完整数值见 [`../data/`](../data/README.md)。

### qHP

| 结构 | 弛豫后的结构 | 结合能 (eV) | 金属最低振动 (cm⁻¹) | PBE 带隙 (eV) | HSE06 带隙 (eV) | 功率因子，10 fs | 功率因子，形变势 | 以后再算 |
|---|---|---|---|---|---|---|---|---|
| **空 qHP** | [结构](structures/empty_qHP.vasp) | 参考 |  | [0.898](../calculations/round4_2026-12-14/calculations/transport_stage1/qHP_pristine/3_dense_dos_boltztrap) | [1.47](../calculations/round6_2026-12-21/calculations/hse_gap/qHP_pristine) | 空穴 y，15 | [空穴 y，2308–2449](../calculations/round5_2026-12-18/calculations/transport_stage2/adp_strain/qHP_pristine) |  |
| **Li@qHP** | [结构](structures/Li_qHP_100pct.vasp) | [-0.02](../calculations/pilot_2026-11-18/calculations/04_qHP_network_Li_inside_cage) | [任务 32](../inputs/stability_and_L1/32_Li_qHP_100pct) | [任务 32](../inputs/stability_and_L1/32_Li_qHP_100pct) | — |  | — |  |
| **Na@qHP** | [结构](structures/Na_qHP_100pct.vasp) | [-0.35](../calculations/round3a_2026-11-23/calculations/Na/2_qHP_Na_inside_cage) | [54](../calculations/round4_2026-12-14/calculations/transport_stage1/Na_qHP/4_metal_hessian) | [金属](../calculations/round4_2026-12-14/calculations/transport_stage1/Na_qHP/3_dense_dos_boltztrap) | — | 0.2 | — | [20](../inputs/later_checks/20_Na_qHP_spin_antiparallel)、[21](../inputs/later_checks/21_Na_qHP_spin_nonmagnetic)、[22](../inputs/later_checks/22_Na_qHP_spin_parallel) |
| **K@qHP** | [结构](structures/K_qHP_100pct.vasp) | [-0.74](../calculations/round3a_2026-11-23/calculations/K/2_qHP_K_inside_cage) | [任务 33](../inputs/stability_and_L1/33_K_qHP_100pct) | [任务 33](../inputs/stability_and_L1/33_K_qHP_100pct) | — |  | — |  |
| **Rb@qHP** | [结构](structures/Rb_qHP_100pct.vasp) | [-0.62](../calculations/round3a_2026-11-23/calculations/Rb/2_qHP_Rb_inside_cage) | [任务 34](../inputs/stability_and_L1/34_Rb_qHP_100pct) | [任务 34](../inputs/stability_and_L1/34_Rb_qHP_100pct) | — |  | — |  |
| **Cs@qHP** | [结构](structures/Cs_qHP_100pct.vasp) | [-0.65](../calculations/round3b_2026-12-04/calculations/Cs/2_qHP_Cs_inside_cage) | [55](../calculations/round4_2026-12-14/calculations/transport_stage1/Cs_qHP/4_metal_hessian) | [金属](../calculations/round4_2026-12-14/calculations/transport_stage1/Cs_qHP/3_dense_dos_boltztrap) | — | 0.0–0.2 | — |  |
| **Ca@qHP 25%** |  | [任务 15](../inputs/stability_and_L1/15_Ca_qHP_25pct) | [任务 15](../inputs/stability_and_L1/15_Ca_qHP_25pct) | [任务 15](../inputs/stability_and_L1/15_Ca_qHP_25pct) | 用邻近值 |  | [任务 15](../inputs/stability_and_L1/15_Ca_qHP_25pct) |  |
| **Ca@qHP 50%** | [结构](structures/Ca_qHP_50pct.vasp) | [-0.94](../calculations/round5_2026-12-18/calculations/filling_50pct/Ca_qHP_50pct/1_relax) | [任务 28](../inputs/stability_and_L1/28_Ca_qHP_50pct) | [0.195](../calculations/round5_2026-12-18/calculations/filling_50pct/Ca_qHP_50pct/3_dense_dos_boltztrap) | [0.51](../calculations/round6_2026-12-21/calculations/hse_gap/Ca_qHP_50pct) | 电子 x，15 | [任务 28](../inputs/stability_and_L1/28_Ca_qHP_50pct) |  |
| **Ca@qHP 75%** |  | [任务 16](../inputs/stability_and_L1/16_Ca_qHP_75pct) | [任务 16](../inputs/stability_and_L1/16_Ca_qHP_75pct) | [任务 16](../inputs/stability_and_L1/16_Ca_qHP_75pct) | 用邻近值 |  | [任务 16](../inputs/stability_and_L1/16_Ca_qHP_75pct) |  |
| **Ca@qHP** | [结构](structures/Ca_qHP_100pct.vasp) | [-0.95](../calculations/round3a_2026-11-23/calculations/Ca/2_qHP_Ca_inside_cage) | [116](../calculations/round4_2026-12-14/calculations/transport_stage1/Ca_qHP/4_metal_hessian) | [0.040](../calculations/round4_2026-12-14/calculations/transport_stage1/Ca_qHP/3_dense_dos_boltztrap) | [0.33](../calculations/round5_2026-12-18/calculations/transport_stage2/hse_gap/Ca_qHP) | 电子 x，13–14 | [电子 x，455–618](../calculations/round6_2026-12-21/calculations/adp_strain/Ca_qHP) |  |
| **Sr@qHP 25%** |  | [任务 23](../inputs/stability_and_L1/23_Sr_qHP_25pct) | [任务 23](../inputs/stability_and_L1/23_Sr_qHP_25pct) | [任务 23](../inputs/stability_and_L1/23_Sr_qHP_25pct) | 用邻近值 |  | [任务 23](../inputs/stability_and_L1/23_Sr_qHP_25pct) |  |
| **Sr@qHP 50%** |  | [任务 19](../inputs/stability_and_L1/19_Sr_qHP_50pct) | [任务 19](../inputs/stability_and_L1/19_Sr_qHP_50pct) | [任务 19](../inputs/stability_and_L1/19_Sr_qHP_50pct) | [任务 19](../inputs/stability_and_L1/19_Sr_qHP_50pct) |  | [任务 19](../inputs/stability_and_L1/19_Sr_qHP_50pct) |  |
| **Sr@qHP 75%** |  | [任务 24](../inputs/stability_and_L1/24_Sr_qHP_75pct) | [任务 24](../inputs/stability_and_L1/24_Sr_qHP_75pct) | [任务 24](../inputs/stability_and_L1/24_Sr_qHP_75pct) | 用邻近值 |  | [任务 24](../inputs/stability_and_L1/24_Sr_qHP_75pct) |  |
| **Sr@qHP** | [结构](structures/Sr_qHP_100pct.vasp) | [-1.23](../calculations/round3a_2026-11-23/calculations/Sr/2_qHP_Sr_inside_cage) | [61](../calculations/round4_2026-12-14/calculations/transport_stage1/Sr_qHP/4_metal_hessian) | [0.002](../calculations/round4_2026-12-14/calculations/transport_stage1/Sr_qHP/3_dense_dos_boltztrap) | [0.25](../calculations/round5_2026-12-18/calculations/transport_stage2/hse_gap/Sr_qHP) | 电子 x，15 | [任务 30](../inputs/stability_and_L1/30_Sr_qHP_100pct) |  |
| **Ba@qHP 25%** |  | [任务 17](../inputs/stability_and_L1/17_Ba_qHP_25pct) | [任务 17](../inputs/stability_and_L1/17_Ba_qHP_25pct) | [任务 17](../inputs/stability_and_L1/17_Ba_qHP_25pct) | 用邻近值 |  | [任务 17](../inputs/stability_and_L1/17_Ba_qHP_25pct) |  |
| **Ba@qHP 50%** | [结构](structures/Ba_qHP_50pct.vasp) | [-1.59](../calculations/round5_2026-12-18/calculations/filling_50pct/Ba_qHP_50pct/1_relax) | [40](../calculations/round10_2026-12-29/calculations/08_Ba_qHP_50pct/4_vibration) | [0.096](../calculations/round5_2026-12-18/calculations/filling_50pct/Ba_qHP_50pct/3_dense_dos_boltztrap) | [0.38](../calculations/round6_2026-12-21/calculations/hse_gap/Ba_qHP_50pct) | 电子 x，14–15 | [电子 x，171–354](../calculations/round10_2026-12-29/calculations/08_Ba_qHP_50pct/6_strain) | [06](../inputs/later_checks/06_Ba_qHP_50pct_zigzag)、[07](../inputs/later_checks/07_Ba_qHP_50pct_double_rows) |
| **Ba@qHP 75%** |  | [任务 18](../inputs/stability_and_L1/18_Ba_qHP_75pct) | [任务 18](../inputs/stability_and_L1/18_Ba_qHP_75pct) | [任务 18](../inputs/stability_and_L1/18_Ba_qHP_75pct) | 用邻近值 |  | [任务 18](../inputs/stability_and_L1/18_Ba_qHP_75pct) |  |
| **Ba@qHP** | [结构](structures/Ba_qHP_100pct.vasp) | [-1.61](../calculations/round3a_2026-11-23/calculations/Ba/2_qHP_Ba_inside_cage) | [41](../calculations/round4_2026-12-14/calculations/transport_stage1/Ba_qHP/4_metal_hessian) | [0.007](../calculations/round4_2026-12-14/calculations/transport_stage1/Ba_qHP/3_dense_dos_boltztrap) | [0.20](../calculations/round5_2026-12-18/calculations/transport_stage2/hse_gap/Ba_qHP) | 电子 x，15–17 | [电子 x，1207–1653](../calculations/round6_2026-12-21/calculations/adp_strain/Ba_qHP) |  |
| **Sc@qHP** | [结构](structures/Sc_qHP_100pct.vasp) | [-0.37](../calculations/round11_2026-12-30/calculations/41_Sc_qHP_100pct/1_relax) | [181](../calculations/round11_2026-12-30/calculations/41_Sc_qHP_100pct/4_vibration) | [金属](../calculations/round11_2026-12-30/calculations/41_Sc_qHP_100pct/3_dense) | — |  | — |  |
| **Y@qHP** | [结构](structures/Y_qHP_100pct.vasp) | [-0.69](../calculations/round10_2026-12-29/calculations/39_Y_qHP_100pct/1_relax) | [119](../calculations/round10_2026-12-29/calculations/39_Y_qHP_100pct/4_vibration) | [金属](../calculations/round10_2026-12-29/calculations/39_Y_qHP_100pct/3_dense) | — |  | — |  |

### qTP2

| 结构 | 弛豫后的结构 | 结合能 (eV) | 金属最低振动 (cm⁻¹) | PBE 带隙 (eV) | HSE06 带隙 (eV) | 功率因子，10 fs | 功率因子，形变势 | 以后再算 |
|---|---|---|---|---|---|---|---|---|
| **空 qTP2** | [结构](structures/empty_qTP2.vasp) | 参考 |  | [0.964](../calculations/round4_2026-12-14/calculations/transport_stage1/qTP2_pristine/3_dense_dos_boltztrap) | [1.52](../calculations/round4_2026-12-14/calculations/transport_stage1/qTP2_pristine/5_hse_gap_optional) | 电子 y 或 空穴 x，21–28 | [电子 y 或 x，326–446](../calculations/round5_2026-12-18/calculations/transport_stage2/adp_strain/qTP2_pristine) |  |
| **Na@qTP2** | [结构](structures/Na_qTP2_100pct.vasp) | [-0.14](../calculations/round3a_2026-11-23/calculations/Na/2_qTP2_Na_inside_cage) | [46](../calculations/round11_2026-12-30/calculations/35_Na_qTP2_100pct/4_vibration) | [金属](../calculations/round11_2026-12-30/calculations/35_Na_qTP2_100pct/3_dense) | — |  | — |  |
| **K@qTP2** | [结构](structures/K_qTP2_100pct.vasp) | [-0.58](../calculations/round3a_2026-11-23/calculations/K/2_qTP2_K_inside_cage) | [任务 36](../inputs/stability_and_L1/36_K_qTP2_100pct) | [任务 36](../inputs/stability_and_L1/36_K_qTP2_100pct) | — |  | — |  |
| **Rb@qTP2** | [结构](structures/Rb_qTP2_100pct.vasp) | [-0.47](../calculations/round3a_2026-11-23/calculations/Rb/2_qTP2_Rb_inside_cage) | [任务 37](../inputs/stability_and_L1/37_Rb_qTP2_100pct) | [任务 37](../inputs/stability_and_L1/37_Rb_qTP2_100pct) | — |  | — |  |
| **Cs@qTP2** | [结构](structures/Cs_qTP2_100pct.vasp) | [-0.51](../calculations/round3a_2026-11-23/calculations/Cs/2_qTP2_Cs_inside_cage) | [任务 38](../inputs/stability_and_L1/38_Cs_qTP2_100pct) | [任务 38](../inputs/stability_and_L1/38_Cs_qTP2_100pct) | — |  | — |  |
| **Ca@qTP2 25%** |  | [任务 13](../inputs/stability_and_L1/13_Ca_qTP2_25pct) | [任务 13](../inputs/stability_and_L1/13_Ca_qTP2_25pct) | [任务 13](../inputs/stability_and_L1/13_Ca_qTP2_25pct) | 用邻近值 |  | [任务 13](../inputs/stability_and_L1/13_Ca_qTP2_25pct) |  |
| **Ca@qTP2 50%** |  | [任务 10](../inputs/stability_and_L1/10_Ca_qTP2_50pct) | [任务 10](../inputs/stability_and_L1/10_Ca_qTP2_50pct) | [任务 10](../inputs/stability_and_L1/10_Ca_qTP2_50pct) | [任务 10](../inputs/stability_and_L1/10_Ca_qTP2_50pct) |  | [任务 10](../inputs/stability_and_L1/10_Ca_qTP2_50pct) |  |
| **Ca@qTP2 75%** |  | [任务 14](../inputs/stability_and_L1/14_Ca_qTP2_75pct) | [任务 14](../inputs/stability_and_L1/14_Ca_qTP2_75pct) | [任务 14](../inputs/stability_and_L1/14_Ca_qTP2_75pct) | 用邻近值 |  | [任务 14](../inputs/stability_and_L1/14_Ca_qTP2_75pct) |  |
| **Ca@qTP2** | [结构](structures/Ca_qTP2_100pct.vasp) | [-0.17](../calculations/round3a_2026-11-23/calculations/Ca/2_qTP2_Ca_inside_cage) | [107](../calculations/round8_2026-12-26/calculations/hessian/Ca_qTP2/vasp) | [0.114](../calculations/round7_2026-12-25/calculations/electronic/A_qTP2_Ca_full_filling/3_dense_dos_boltztrap) | [0.46](../calculations/round7_2026-12-25/calculations/electronic/A_qTP2_Ca_full_filling/4_hse_gap) | 空穴 y，23–25 | [空穴 y，459–514](../calculations/round8_2026-12-26/calculations/dpt/Ca_qTP2) |  |
| **Sr@qTP2 25%** |  | [任务 11](../inputs/stability_and_L1/11_Sr_qTP2_25pct) | [任务 11](../inputs/stability_and_L1/11_Sr_qTP2_25pct) | [任务 11](../inputs/stability_and_L1/11_Sr_qTP2_25pct) | 用邻近值 |  | [任务 11](../inputs/stability_and_L1/11_Sr_qTP2_25pct) |  |
| **Sr@qTP2 50%** |  | [任务 09](../inputs/stability_and_L1/09_Sr_qTP2_50pct) | [任务 09](../inputs/stability_and_L1/09_Sr_qTP2_50pct) | [任务 09](../inputs/stability_and_L1/09_Sr_qTP2_50pct) | [任务 09](../inputs/stability_and_L1/09_Sr_qTP2_50pct) |  | [任务 09](../inputs/stability_and_L1/09_Sr_qTP2_50pct) |  |
| **Sr@qTP2 75%** |  | [任务 12](../inputs/stability_and_L1/12_Sr_qTP2_75pct) | [任务 12](../inputs/stability_and_L1/12_Sr_qTP2_75pct) | [任务 12](../inputs/stability_and_L1/12_Sr_qTP2_75pct) | 用邻近值 |  | [任务 12](../inputs/stability_and_L1/12_Sr_qTP2_75pct) |  |
| **Sr@qTP2** | [结构](structures/Sr_qTP2_100pct.vasp) | [-0.51](../calculations/round3a_2026-11-23/calculations/Sr/2_qTP2_Sr_inside_cage) | [45](../calculations/round8_2026-12-26/calculations/hessian/Sr_qTP2/vasp) | [0.009](../calculations/round7_2026-12-25/calculations/electronic/A_qTP2_Sr_full_filling/3_dense_dos_boltztrap) | [0.34](../calculations/round7_2026-12-25/calculations/electronic/A_qTP2_Sr_full_filling/4_hse_gap) | 空穴 y，25–27 | [空穴 y，368–491](../calculations/round8_2026-12-26/calculations/dpt/Sr_qTP2) |  |
| **Ba@qTP2 25%** |  | [任务 25](../inputs/stability_and_L1/25_Ba_qTP2_25pct) | [任务 25](../inputs/stability_and_L1/25_Ba_qTP2_25pct) | [任务 25](../inputs/stability_and_L1/25_Ba_qTP2_25pct) | 用邻近值 |  | [任务 25](../inputs/stability_and_L1/25_Ba_qTP2_25pct) |  |
| **Ba@qTP2 50%** |  | [任务 26](../inputs/stability_and_L1/26_Ba_qTP2_50pct) | [任务 26](../inputs/stability_and_L1/26_Ba_qTP2_50pct) | [任务 26](../inputs/stability_and_L1/26_Ba_qTP2_50pct) | [任务 26](../inputs/stability_and_L1/26_Ba_qTP2_50pct) |  | [任务 26](../inputs/stability_and_L1/26_Ba_qTP2_50pct) |  |
| **Ba@qTP2 75%** |  | [任务 27](../inputs/stability_and_L1/27_Ba_qTP2_75pct) | [任务 27](../inputs/stability_and_L1/27_Ba_qTP2_75pct) | [任务 27](../inputs/stability_and_L1/27_Ba_qTP2_75pct) | 用邻近值 |  | [任务 27](../inputs/stability_and_L1/27_Ba_qTP2_75pct) |  |
| **Ba@qTP2** | [结构](structures/Ba_qTP2_100pct.vasp) | [-0.99](../calculations/round3a_2026-11-23/calculations/Ba/2_qTP2_Ba_inside_cage) | [28](../calculations/round8_2026-12-26/calculations/hessian/Ba_qTP2/vasp) | [-0.115](../calculations/round7_2026-12-25/calculations/electronic/A_qTP2_Ba_full_filling/3_dense_dos_boltztrap) | [0.14](../calculations/round7_2026-12-25/calculations/electronic/A_qTP2_Ba_full_filling/4_hse_gap) | 空穴 y，24–30 | [空穴 y，633–1303](../calculations/round10_2026-12-29/calculations/31_Ba_qTP2_100pct/6_strain) |  |

- 25%、75% 的晶胞有 241–243 个原子，算不动 HSE06，带隙用相邻填充率的 HSE06 修正。
- “以后再算”的 06、07 是 Ba@qHP 50% 的另外两种排列；20–22 检查 Na@qHP 每个笼固定一个电子时是不是绝缘体。它们不影响稳定性和 L1 的比较，不在现在的任务包里。
- Sc、Y 都已经算完：qHP 中都留得住（Sc −0.38、Y −0.70 eV，金属；Sc 振动 181–398 cm⁻¹，Y 119–274 cm⁻¹），qTP2 中都留不住（Sc +1.14、Y +0.82 eV）。30 种金属：10 种留得住、20 种留不住。
- Li@qTP2（+0.26 eV）、Sc@qTP2（+1.14 eV）和 Y@qTP2（+0.82 eV）的结合能为正，金属留不住，所以不列。
- 整个网络的声子（笼也动）还没有算过，选出结构后与晶格热导一起算。
- **Ba@qHP 50% 和 Ba@qTP2 的形变势只作参考：** Ba@qHP 50% 的两个带边都有很平的方向（Takagi 公式失效），电子沿 y 的 E1 只有 0.15 eV，拟合也差（R² 0.69），电子 x 的 171–354 只能当上限；Ba@qTP2 的 PBE 是金属（HSE06 0.14 eV），只有 0、±1% 三个点，空穴 y 的 633–1303 是粗略估计，不参与排名。

## 2 三十种金属的筛选

留得住 10 种，留不住 20 种；**30 种金属全部判定完了**。结合能单位 eV/金属原子，每个笼都填。

| 金属 | 结论 | 孤立 C60 | qHP | qTP2 | 依据 |
|---|---|---|---|---|---|
| Li | **留得住** | [+0.24](../calculations/pilot_2026-11-18/calculations/01_isolated_C60_Li_inside) | [-0.02](../calculations/pilot_2026-11-18/calculations/04_qHP_network_Li_inside_cage) | [+0.26](../calculations/pilot_2026-11-18/calculations/06_qTP2_network_Li_inside_cage) | 算出来的 |
| Na | **留得住** | [-0.09](../calculations/round3a_2026-11-23/calculations/Na/1_isolated_C60_Na_inside) | [-0.35](../calculations/round3a_2026-11-23/calculations/Na/2_qHP_Na_inside_cage) | [-0.13](../calculations/round3a_2026-11-23/calculations/Na/2_qTP2_Na_inside_cage) | 算出来的 |
| K | **留得住** | [-0.57](../calculations/round3a_2026-11-23/calculations/K/1_isolated_C60_K_inside) | [-0.74](../calculations/round3a_2026-11-23/calculations/K/2_qHP_K_inside_cage) | [-0.58](../calculations/round3a_2026-11-23/calculations/K/2_qTP2_K_inside_cage) | 算出来的 |
| Rb | **留得住** | [-0.46](../calculations/round3a_2026-11-23/calculations/Rb/1_isolated_C60_Rb_inside) | [-0.62](../calculations/round3a_2026-11-23/calculations/Rb/2_qHP_Rb_inside_cage) | [-0.47](../calculations/round3a_2026-11-23/calculations/Rb/2_qTP2_Rb_inside_cage) | 算出来的 |
| Cs | **留得住** | [-0.51](../calculations/round3a_2026-11-23/calculations/Cs/1_isolated_C60_Cs_inside) | [-0.65](../calculations/round3b_2026-12-04/calculations/Cs/2_qHP_Cs_inside_cage) | [-0.51](../calculations/round3a_2026-11-23/calculations/Cs/2_qTP2_Cs_inside_cage) | 算出来的 |
| Be | 留不住 | [+3.49](../calculations/round3a_2026-11-23/calculations/Be/1_isolated_C60_Be_inside_0unpaired) | [+3.45](../calculations/round3a_2026-11-23/calculations/Be/2_qHP_Be_inside_cage) | [+3.44](../calculations/round3a_2026-11-23/calculations/Be/2_qTP2_Be_inside_cage) | 算出来的 |
| Mg | 留不住 | [+1.51](../calculations/pilot_2026-11-18/calculations/02_isolated_C60_Mg_inside_0unpaired) | [+1.43](../calculations/round2_2026-11-19/calculations/13_qHP_network_Mg_inside_cage_restart_nonmagnetic) | [+1.39](../calculations/pilot_2026-11-18/calculations/07_qTP2_network_Mg_inside_cage) | 算出来的 |
| Ca | **留得住** | [-0.26](../calculations/round3a_2026-11-23/calculations/Ca/1_isolated_C60_Ca_inside_0unpaired) | [-0.95](../calculations/round3a_2026-11-23/calculations/Ca/2_qHP_Ca_inside_cage) | [-0.17](../calculations/round3a_2026-11-23/calculations/Ca/2_qTP2_Ca_inside_cage) | 算出来的 |
| Sr | **留得住** | [-0.60](../calculations/round3a_2026-11-23/calculations/Sr/1_isolated_C60_Sr_inside_2unpaired) | [-1.22](../calculations/round3a_2026-11-23/calculations/Sr/2_qHP_Sr_inside_cage) | [-0.51](../calculations/round3a_2026-11-23/calculations/Sr/2_qTP2_Sr_inside_cage) | 算出来的 |
| Ba | **留得住** | [-1.06](../calculations/round3a_2026-11-23/calculations/Ba/1_isolated_C60_Ba_inside_2unpaired) | [-1.60](../calculations/round3a_2026-11-23/calculations/Ba/2_qHP_Ba_inside_cage) | [-0.99](../calculations/round3a_2026-11-23/calculations/Ba/2_qTP2_Ba_inside_cage) | 算出来的 |
| Sc | **留得住** | [+0.84](../calculations/round3b_2026-12-04/calculations/Sc/1_isolated_C60_Sc_inside_1unpaired) | [-0.38](../calculations/round11_2026-12-30/calculations/41_Sc_qHP_100pct/1_relax) | [+1.14](../calculations/round3b_2026-12-04/calculations/Sc/2_qTP2_Sc_inside_cage) | 算出来的 |
| Ti | 留不住 | [+2.21](../calculations/round3b_2026-12-04/calculations/Ti/1_isolated_C60_Ti_inside_0unpaired) | 2 次没收敛 | [+2.70](../calculations/round3b_2026-12-04/calculations/Ti/2_qTP2_Ti_inside_cage_low_spin) | qHP 估计 +0.4 到 +1.2 eV，为正，不用算 |
| V | 留不住 | [+3.23](../calculations/round3b_2026-12-04/calculations/V/1_isolated_C60_V_inside_1unpaired) | 2 次没收敛 | 2 次没收敛 | qHP 估计 +2.7 到 +3.2 eV，为正，不用算 |
| Cr | 留不住 | [+4.10](../calculations/round3b_2026-12-04/calculations/Cr/1_isolated_C60_Cr_inside_0unpaired) | [+3.57](../calculations/round3b_2026-12-04/calculations/Cr/2_qHP_Cr_inside_cage_high_spin) | [+3.60](../calculations/round3b_2026-12-04/calculations/Cr/2_qTP2_Cr_inside_cage_low_spin) | 算出来的 |
| Mn | 留不住 | [+3.77](../calculations/round3b_2026-12-04/calculations/Mn/1_isolated_C60_Mn_inside_5unpaired) | 2 次没收敛 | 2 次没收敛 | qHP 估计 +3.2 到 +3.8 eV，为正，不用算 |
| Fe | 留不住 | [+4.14](../calculations/round3b_2026-12-04/calculations/Fe/1_isolated_C60_Fe_inside_2unpaired) | 2 次没收敛 | 2 次没收敛 | qHP 估计 +3.6 到 +4.1 eV，为正，不用算 |
| Co | 留不住 | [+4.57](../calculations/round3b_2026-12-04/calculations/Co/1_isolated_C60_Co_inside_3unpaired) | [+4.34](../calculations/round3b_2026-12-04/calculations/Co/2_qHP_Co_inside_cage_low_spin) | [+4.40](../calculations/round3b_2026-12-04/calculations/Co/2_qTP2_Co_inside_cage_high_spin) | 算出来的 |
| Ni | 留不住 | 2 次没收敛 | 2 次没收敛 | [+4.54](../calculations/round3b_2026-12-04/calculations/Ni/2_qTP2_Ni_inside_cage_low_spin) | qHP 估计 +4.0 到 +4.5 eV，为正，不用算 |
| Cu | 留不住 | [+3.39](../calculations/round3b_2026-12-04/calculations/Cu/1_isolated_C60_Cu_inside) | 1 次没收敛 | [+3.31](../calculations/round3b_2026-12-04/calculations/Cu/2_qTP2_Cu_inside_cage) | qHP 估计 +2.9 到 +3.4 eV，为正，不用算 |
| Zn | 留不住 | [+0.92](../calculations/round3b_2026-12-04/calculations/Zn/1_isolated_C60_Zn_inside) | [+0.89](../calculations/round3b_2026-12-04/calculations/Zn/2_qHP_Zn_inside_cage) | [+0.87](../calculations/round3b_2026-12-04/calculations/Zn/2_qTP2_Zn_inside_cage) | 算出来的 |
| Y | **留得住** | [+0.50](../calculations/round4_2026-12-14/calculations/4d_isolated/Y/1_isolated_C60_Y_inside_1unpaired) | [-0.70](../calculations/round10_2026-12-29/calculations/39_Y_qHP_100pct/1_relax) | [+0.82](../calculations/round10_2026-12-29/calculations/40_Y_qTP2_100pct/1_relax) | 算出来的 |
| Zr | 留不住 | [+2.23](../calculations/round4_2026-12-14/calculations/4d_isolated/Zr/1_isolated_C60_Zr_inside_0unpaired) | 没有算 | 没有算 | qHP 估计 +0.5 到 +1.3 eV，为正，不用算 |
| Nb | 留不住 | [+4.34](../calculations/round4_2026-12-14/calculations/4d_isolated/Nb/1_isolated_C60_Nb_inside_1unpaired) | 没有算 | 没有算 | qHP 估计 +3.8 到 +4.3 eV，为正，不用算 |
| Mo | 留不住 | [+5.31](../calculations/round4_2026-12-14/calculations/4d_isolated/Mo/1_isolated_C60_Mo_inside_0unpaired) | 没有算 | 没有算 | qHP 估计 +4.8 到 +5.3 eV，为正，不用算 |
| Tc | 留不住 | [+6.02](../calculations/round4_2026-12-14/calculations/4d_isolated/Tc/1_isolated_C60_Tc_inside_1unpaired) | 没有算 | 没有算 | qHP 估计 +5.5 到 +6.0 eV，为正，不用算 |
| Ru | 留不住 | [+6.26](../calculations/round4_2026-12-14/calculations/4d_isolated/Ru/1_isolated_C60_Ru_inside_2unpaired) | 没有算 | 没有算 | qHP 估计 +5.7 到 +6.3 eV，为正，不用算 |
| Rh | 留不住 | [+5.32](../calculations/round4_2026-12-14/calculations/4d_isolated/Rh/1_isolated_C60_Rh_inside_1unpaired) | 没有算 | 没有算 | qHP 估计 +4.8 到 +5.3 eV，为正，不用算 |
| Pd | 留不住 | [+3.18](../calculations/round4_2026-12-14/calculations/4d_isolated/Pd/1_isolated_C60_Pd_inside_0unpaired) | 没有算 | 没有算 | qHP 估计 +2.6 到 +3.2 eV，为正，不用算 |
| Ag | 留不住 | [+2.56](../calculations/round4_2026-12-14/calculations/4d_isolated/Ag/1_isolated_C60_Ag_inside) | 没有算 | 没有算 | qHP 估计 +2.0 到 +2.6 eV，为正，不用算 |
| Cd | 留不住 | [+0.80](../calculations/round4_2026-12-14/calculations/4d_isolated/Cd/1_isolated_C60_Cd_inside) | 没有算 | 没有算 | qHP 估计 +0.3 到 +0.8 eV，为正，不用算 |

- 没有 qHP 结果的金属，先估计再决定要不要算：方法和数值见 [`../calculations/polymerisation_rigid_band_2026-12-25/`](../calculations/polymerisation_rigid_band_2026-12-25/README.md)。估计值不是结果。
- 每种金属试过的全部自旋态、块体金属和空笼参考，见 [`../data/02_structures.csv`](../data/02_structures.csv)（最后一列是文件夹）。

## 3 文件

| 文件 | 内容 |
|---|---|
| [`sources.csv`](sources.csv) | 每个结构、每一步的原始文件夹和其中的文件，共 93 行，都检查过文件齐全 |
| [`structures/`](structures/) | 21 个弛豫后的网络结构 |
| [`../calculations/CALCULATION_INDEX.csv`](../calculations/CALCULATION_INDEX.csv) | 全部 434 个 VASP 计算，包括失败的 |
| [`../data/C60_data.xlsx`](../data/C60_data.xlsx) | 全部数值结果 |

- 不在仓库里的：POTCAR（版权）、WAVECAR 和 CHGCAR（太大）。第 3b 轮（3d 金属、Cs@qHP）弛豫的 OUTCAR 在 [GitHub Release](https://github.com/andy-lane-z/c60-endohedral-metal-screening/releases/tag/round3b-2026-12-04)。
