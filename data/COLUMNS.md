# 各表的列

由 `make_tables.py` 写出。CSV 用英文列名，Excel 用中文表头，一一对应。空白 = 没有算或不适用。

## 01_binding_energies.csv（Excel：01 结合能）

30 种金属的结合能（PBE+D3，单位 eV/金属原子）。结合能 = [E(有金属) − E(无金属) − n·E(块体金属)] / n；负 = 金属留在笼里，正 = 倾向于析出成块体。

| 列 | 中文 | 说明 |
|---|---|---|
| `metal` | 金属 |  |
| `group` | 类别 | alkali 碱金属，alkaline earth 碱土金属，3d、4d 过渡金属 |
| `binding_C60_eV` | 孤立 C60 | 结合能 = [E(有金属) − E(无金属) − n·E(块体金属)] / n；负 = 金属留在笼里，正 = 倾向于析出成块体 |
| `binding_qHP_eV` | qHP | 同上 |
| `binding_qTP2_eV` | qTP2 | 同上 |
| `binding_C60_noD3_eV` | 孤立 C60，去掉 D3 | 每一项都去掉色散能 D3；结构不变 |
| `binding_qHP_noD3_eV` | qHP，去掉 D3 | 同上 |
| `binding_qTP2_noD3_eV` | qTP2，去掉 D3 | 同上 |
| `best_host` | 结合最强的宿主 | 只在已算出的宿主里比较 |
| `stays` | 能否留在笼里 | yes = 算出的结合能里有负值；no = 都为正，没算的 qHP 估计也为正；undecided = 还没有定，要算 qHP（任务 41） |
| `linking_qHP_eV_per_cage` | 成键能变化 qHP (eV/笼) | 金属使笼间成键的能量改变多少 = 网络中的结合能 − 孤立笼中的结合能；负 = 金属让网络更稳 |
| `linking_qTP2_eV_per_cage` | 成键能变化 qTP2 (eV/笼) | 同上 |
| `moment_C60_uB` | 孤立笼磁矩 (μB) | 最低能量态的磁矩 |
| `offset_C60_A` | 偏心 孤立 C60 (Å) | 金属离笼中心的距离 |
| `offset_qHP_A` | 偏心 qHP (Å) | 同上，取晶胞内两个金属的平均 |
| `offset_qTP2_A` | 偏心 qTP2 (Å) | 同上 |
| `cohesive_exp_eV` | 内聚能，实验 (eV) | 出处见 sources/elements_experiment.csv |
| `ionization_cost_eV` | 电离代价，实验 (eV) | 内聚能 + 交出价电子的电离能；只列 s 区金属 |
| `estimate_qHP_low_eV` | qHP 估计值，下限 (eV) | 只给没有算出 qHP 的金属；只用来判断要不要补算，不是结果。方法见 calculations/polymerisation_rigid_band_2026-12-25/ |
| `estimate_qHP_high_eV` | qHP 估计值，上限 (eV) | 同上 |
| `note` | 没有数据的原因 |  |

## 02_structures.csv（Excel：02 结构与能量）

全部算完的结构优化：能量、晶格、金属位置（同一体系试过多种自旋时每种一行）。总能只能与同一套设置的结果相减。算完但没收敛的见 16 计算索引。

| 列 | 中文 | 说明 |
|---|---|---|
| `metal` | 金属 | none = 不填金属 |
| `host` | 宿主 | bulk metal = 块体金属参考，isolated C60 = 孤立笼 |
| `filling_pct` | 填充率 (%) | 填了金属的笼占全部笼的百分比；每个填充率是一个单独的结构，不是掺杂量 |
| `spin_start` | 自旋起点 | 空 = 只算了一种 |
| `moment_uB` | 磁矩 (μB/晶胞) | 空 = 不开自旋 |
| `lowest` | 能量最低 | yes = 01 表用的就是这一行 |
| `above_lowest_eV` | 高出最低态 (eV/晶胞) |  |
| `n_metal` | 金属原子数 | 每个晶胞 |
| `E0_eV` | 总能 E0 (eV/晶胞) | energy(sigma→0)，含 D3 |
| `E_D3_eV` | 其中 D3 (eV) | 色散能 |
| `a_A` | a (Å) |  |
| `b_A` | b (Å) |  |
| `c_A` | c (Å) | 只列块体金属；网络的 c = 25 Å，含真空 |
| `area_per_cage_A2` | 面积/笼 (Å²) |  |
| `metal_offset_A` | 金属偏心 (Å) | 离笼中心的距离，取平均 |
| `shortest_MC_A` | 最短金属–碳 (Å) |  |
| `longest_CC_A` | 最长 C–C (Å) | 1.80 Å 以内算成键 |
| `n_CC_bonds` | C–C 键数 | 孤立笼 90，qHP 188，qTP2 94 |
| `Fmax_eV_A` | 最大受力 (eV/Å) |  |
| `folder` | 计算文件夹 | 结构在其中的 CONTCAR |

## 03_networks.csv（Excel：03 网络总览）

每个网络结构一行：稳定性、每一步算没算、带隙、功率因子、待算任务。包括两个空网络和金属留得住的全部网络（30 种金属的筛选已经完成：10 种留得住）。功率因子单位 μW cm⁻¹ K⁻²，300 K，厚度 7 Å，各取自己的最佳载流子浓度；最小–最大来自两种 HSE06 修正。DPT 只含声学声子，是上限。

| 列 | 中文 | 说明 |
|---|---|---|
| `network` | 网络 | qHP 或 qTP2 |
| `metal` | 金属 | none = 不填金属 |
| `filling_pct` | 填充率 (%) | 填了金属的笼占全部笼的百分比；每个填充率是一个单独的结构，不是掺杂量 |
| `electrons_per_cage` | 电子/笼 | 金属给出的电子，按所有笼平均；碱金属每个原子算 1 个，Ca、Sr、Ba 算 2 个，Sc、Y 算 3 个 |
| `stays` | 能否留在笼里 | 这个网络自己的结合能是否为负；空 = 还没有算；undecided = 未定 |
| `status` | 状态 | complete = 稳定性和 L1 输运需要的步骤都算完；partly calculated = 算了一部分 |
| `step_relaxation` | 弛豫 | done = 已算，原始文件夹见 ../materials/README.md；task N = 等任务 N（13 表） |
| `step_vibrations` | 金属振动 | 同上 |
| `step_bands` | 能带（密网格） | 同上 |
| `step_HSE06` | HSE06 带隙 | 同上；not needed: no gap = 没有带隙，不用算；from neighbouring fillings = 晶胞有 241–243 个原子，算不动 HSE06，用相邻填充率的修正值 |
| `step_strain` | 形变势 | 同上 |
| `pending_tasks` | 待算任务编号 | 见 13 表 |
| `a_A` | a (Å) |  |
| `b_A` | b (Å) |  |
| `area_per_cage_A2` | 面积/笼 (Å²) |  |
| `binding_eV` | 结合能 (eV/金属) | 有静态 SCF 的用静态能量，与 01 表相差不超过 0.03 eV；其余同 01 表 |
| `mixing_meV_per_cage` | 混合能 (meV/笼) | 相对于“一部分全填 + 一部分不填”；正 = 倾向于分开 |
| `gap_PBE_eV` | PBE 带隙 (eV) | 密网格；负 = 能带交叠 |
| `gap_HSE06_eV` | HSE06 带隙 (eV) |  |
| `kind` | 类型 | 分界线 0.2 eV |
| `electrons_direction` | 电子方向 |  |
| `PF_electrons_10fs_min` | 电子 PF，10 fs，最小 |  |
| `PF_electrons_10fs_max` | 电子 PF，10 fs，最大 |  |
| `PF_electrons_DPT_min` | 电子 PF，DPT，最小 |  |
| `PF_electrons_DPT_max` | 电子 PF，DPT，最大 |  |
| `holes_direction` | 空穴方向 |  |
| `PF_holes_10fs_min` | 空穴 PF，10 fs，最小 |  |
| `PF_holes_10fs_max` | 空穴 PF，10 fs，最大 |  |
| `PF_holes_DPT_min` | 空穴 PF，DPT，最小 |  |
| `PF_holes_DPT_max` | 空穴 PF，DPT，最大 |  |
| `lowest_metal_mode_THz` | 金属最低振动 (THz) |  |

## 04_band_gaps.csv（Excel：04 带隙）

PBE 和 HSE06 带隙。PBE 带隙与 k 点有关，三列分别标明；负 = 能带交叠。讨论用 HSE06。

| 列 | 中文 | 说明 |
|---|---|---|
| `network` | 网络 | qHP 或 qTP2 |
| `metal` | 金属 | none = 不填金属 |
| `filling_pct` | 填充率 (%) | 填了金属的笼占全部笼的百分比；每个填充率是一个单独的结构，不是掺杂量 |
| `electrons_per_cage` | 电子/笼 | 金属给出的电子，按所有笼平均；碱金属每个原子算 1 个，Ca、Sr、Ba 算 2 个，Sc、Y 算 3 个 |
| `gap_HSE06_eV` | HSE06 带隙 (eV) | qHP 4×3×1，qTP2 4×4×1 |
| `direct_gap_HSE06_eV` | HSE06 直接带隙 (eV) |  |
| `gap_HSE06_interpolated_eV` | HSE06，插值到密网格 (eV) | 带边不在 HSE06 的 k 点上时更准 |
| `gap_PBE_dense_eV` | PBE，密网格 (eV) | qHP 16×9×1，qTP2 16×16×1；负值 = 能带重叠；空 = 每个晶胞的电子数是奇数（Na@qTP2），最上面的带只填一半，没有带隙 |
| `gap_PBE_path_eV` | PBE，能带路径 (eV) | Γ–X–U–Y–Γ，160 个点 |
| `gap_PBE_at_HSE_points_eV` | PBE，HSE06 的 k 点 (eV) | 算剪刀值时用 |
| `VBM_at` | 价带顶位置 | HSE06；没有 HSE06 的用 PBE |
| `CBM_at` | 导带底位置 | 同上 |
| `kind` | 类型 | 分界线 0.2 eV |
| `folder_PBE` | PBE 文件夹 |  |
| `folder_HSE06` | HSE06 文件夹 |  |

## 05_Ba50_arrangements.csv（Excel：05 Ba 50% 排列）

Ba@qHP 填一半时三种排列的能量和带隙（初步值）。取自弛豫最后一步，后两种没有完全弛豫到 0.02 eV/Å。正式结果等任务 06、07。

| 列 | 中文 | 说明 |
|---|---|---|
| `network` | 网络 | qHP 或 qTP2 |
| `metal` | 金属 | none = 不填金属 |
| `filling_pct` | 填充率 (%) | 填了金属的笼占全部笼的百分比；每个填充率是一个单独的结构，不是掺杂量 |
| `arrangement` | 排列 | ordered chains 直链，zigzag chains 之字链，double rows 双排 |
| `energy_vs_ordered_meV_per_Ba` | 相对直链的能量 (meV/Ba) | 小于室温 k_BT（26 meV） |
| `gap_PBE_eV` | PBE 带隙 (eV) |  |
| `Fmax_eV_A` | 最大受力 (eV/Å) |  |
| `k_mesh` | k 网格 |  |

## 06_deformation_potentials.csv（Excel：06 形变势）

形变势、弹性模量和有效质量。应变 0、±0.5%、±1.0%；能量零点取片层上下两侧真空能级的平均。计算 τ 用等效 E1。

| 列 | 中文 | 说明 |
|---|---|---|
| `network` | 网络 | qHP 或 qTP2 |
| `metal` | 金属 | none = 不填金属 |
| `filling_pct` | 填充率 (%) | 填了金属的笼占全部笼的百分比；每个填充率是一个单独的结构，不是掺杂量 |
| `carrier` | 载流子 | electrons = 电子（n 型），holes = 空穴（p 型） |
| `direction` | 方向 | x 沿 a，y 沿 b |
| `C2D_N_m` | C2D (N/m) | 二维弹性模量 |
| `E1_eV` | E1，该方向 (eV) | 带边随应变移动的速率 |
| `E1_fit_R2` | E1 拟合 R² |  |
| `E1_effective_eV` | 等效 E1 (eV) | 计入各个方向的纵波和横波声子 |
| `band_edge_at` | 带边位置 | PBE |
| `band_edge_from_vacuum_eV` | 带边能级，相对真空 (eV) | PBE |
| `mass_x` | 有效质量 x (m0) | PBE |
| `mass_y` | 有效质量 y (m0) | PBE |
| `note` | 说明 |  |

## 07_transport.csv（Excel：07 输运）

功率因子和 ZT。BoltzTraP2，厚度 7 Å，浓度不超过 10¹⁴ cm⁻²。κL 是假设值，ZT 只说明需要多低的 κL。DPT 只含声学声子，是上限。

| 列 | 中文 | 说明 |
|---|---|---|
| `network` | 网络 | qHP 或 qTP2 |
| `metal` | 金属 | none = 不填金属 |
| `filling_pct` | 填充率 (%) | 填了金属的笼占全部笼的百分比；每个填充率是一个单独的结构，不是掺杂量 |
| `relaxation_time` | 弛豫时间 | fixed 10 fs = 统一假设 10⁻¹⁴ s；DPT = 由形变势算出 |
| `hse_correction` | HSE06 修正 | rigid shift 整体平移，k-dependent 随 k 变化 |
| `T_K` | 温度 (K) |  |
| `carrier` | 载流子 | electrons = 电子（n 型），holes = 空穴（p 型） |
| `direction` | 方向 | x 沿 a，y 沿 b |
| `PF_uW_cmK2` | 功率因子 (μW cm⁻¹ K⁻²) | 最佳浓度处 |
| `S_uV_K` | Seebeck (μV/K) | 功率因子最大处 |
| `density_cm2` | 载流子浓度 (cm⁻²) | 功率因子最大处 |
| `tau_fs` | 平均弛豫时间 (fs) | 功率因子最大处 |
| `kappa_e_W_mK` | 电子热导 (W/mK) | 功率因子最大处 |
| `ZT_at_kappaL_1` | ZT，κL = 1 | 假设的晶格热导，W/mK；取 ZT 最大的浓度 |
| `ZT_at_kappaL_3` | ZT，κL = 3 | 假设的晶格热导，W/mK；取 ZT 最大的浓度 |
| `ZT_at_kappaL_5` | ZT，κL = 5 | 假设的晶格热导，W/mK；取 ZT 最大的浓度 |
| `ZT_at_kappaL_10` | ZT，κL = 10 | 假设的晶格热导，W/mK；取 ZT 最大的浓度 |
| `ZT_at_kappaL_30` | ZT，κL = 30 | 假设的晶格热导，W/mK；取 ZT 最大的浓度 |
| `ZT_at_kappaL_100` | ZT，κL = 100 | 假设的晶格热导，W/mK；取 ZT 最大的浓度 |

## 08_lattice_heat_conduction.csv（Excel：08 晶格热导文献值）

不填金属的 qHP 的晶格热导（文献，300 K）。两篇计算相差约 20–40 倍，还没有定论；填金属后的值没有算过。

| 列 | 中文 | 说明 |
|---|---|---|
| `system` | 体系 |  |
| `direction` | 方向 | x 沿 a，y 沿 b |
| `kappa_W_mK` | κL (W/mK) |  |
| `error_W_mK` | 误差 |  |
| `thickness_A` | 厚度 (Å) | 换算体热导用的厚度 |
| `kind` | 来源类型 |  |
| `method` | 方法 |  |
| `reference` | 文献 |  |
| `doi` | DOI |  |

## 09_metal_vibrations.csv（Excel：09 金属振动）

金属原子的振动频率。只让金属原子动（有限差分）；笼本身的振动没有算。

| 列 | 中文 | 说明 |
|---|---|---|
| `network` | 网络 | qHP 或 qTP2 |
| `metal` | 金属 | none = 不填金属 |
| `filling_pct` | 填充率 (%) | 填了金属的笼占全部笼的百分比；每个填充率是一个单独的结构，不是掺杂量 |
| `mode` | 序号 | qHP 填满有 2 个金属、6 个模式；qHP 填一半有 1 个金属、3 个模式；qTP2 有 3 个 |
| `frequency_THz` | 频率 (THz) |  |
| `frequency_cm1` | 频率 (cm⁻¹) |  |
| `out_of_plane_pct` | 垂直片层的成分 (%) | 100 = 完全垂直片层，0 = 完全在面内 |
| `metal_offset_A` | 金属偏心 (Å) |  |
| `folder` | 计算文件夹 |  |

## 10_empty_network_bands.csv（Excel：10 预测 能带）

空网络的能带能否预测填充后的能带。只比较接收电子的那几条能带，平移对齐后比形状。空网络给不出带隙大小。

| 列 | 中文 | 说明 |
|---|---|---|
| `network` | 网络 | qHP 或 qTP2 |
| `metal` | 金属 | none = 不填金属 |
| `filling_pct` | 填充率 (%) | 填了金属的笼占全部笼的百分比；每个填充率是一个单独的结构，不是掺杂量 |
| `electrons_per_cage` | 电子/笼 | 金属给出的电子，按所有笼平均；碱金属每个原子算 1 个，Ca、Sr、Ba 算 2 个，Sc、Y 算 3 个 |
| `width_empty_network_eV` | 带宽，空网络 (eV) | 接收电子的能带 |
| `width_filled_network_eV` | 带宽，填金属 (eV) | 同上 |
| `rms_PBE_meV` | 均方根差 PBE (meV) |  |
| `rms_over_width_pct` | 占带宽 (%) | 相对于空网络的带宽 |
| `rms_HSE06_meV` | 均方根差 HSE06 (meV) |  |
| `gap_from_empty_network_eV` | 空网络给出的带隙 (eV) | PBE，路径；负 = 能带交叠 |
| `gap_PBE_eV` | 实际 PBE 带隙 (eV) | 路径 |
| `site_energy_D_eV` | 位点能差 D (eV) | 两位点模型的唯一拟合参数，只用于填一半 |
| `gap_two_site_model_eV` | 两位点模型带隙 (eV) |  |

## 11_empty_network_linking.csv（Excel：11 预测 成键能）

空网络的能带能否预测金属偏爱哪种网络。把价电子填进空网络的空带，比较 qHP 与 qTP2 的能量差；负 = 偏爱 qHP。

| 列 | 中文 | 说明 |
|---|---|---|
| `metal` | 金属 |  |
| `valence_electrons` | 价电子数 |  |
| `linking_qHP_eV_per_cage` | 成键能变化 qHP (eV/笼) | 同 01 表 |
| `linking_qTP2_eV_per_cage` | 成键能变化 qTP2 (eV/笼) | 同 01 表 |
| `DFT_qHP_minus_qTP2_eV` | DFT：qHP − qTP2 (eV/笼) |  |
| `empty_bands_qHP_minus_qTP2_eV` | 空带预测：qHP − qTP2 (eV/笼) | 同价电子数的金属预测值相同 |
| `gives_its_electrons` | 是否交出电子 | Be、Mg 不交出，预测对它们不适用 |

## 12_empty_network_couplings.csv（Excel：12 预测 形变势）

空网络的能带能否预测填充后的等效 E1。预测值取自空网络中接收电子后成为带边的能带；最后两列是误用空网络原来的带边。

| 列 | 中文 | 说明 |
|---|---|---|
| `network` | 网络 | qHP 或 qTP2 |
| `metal` | 金属 | none = 不填金属 |
| `filling_pct` | 填充率 (%) | 填了金属的笼占全部笼的百分比；每个填充率是一个单独的结构，不是掺杂量 |
| `carrier` | 载流子 | electrons = 电子（n 型），holes = 空穴（p 型） |
| `direction` | 方向 | x 沿 a，y 沿 b |
| `E1_calculated_eV` | 实际 (eV) | 填充后的网络自己算出的等效 E1；有效质量取法不同，与 06 表最多差 0.01 eV |
| `E1_expected_eV` | 预测 (eV) |  |
| `error_eV` | 误差 (eV) |  |
| `E1_own_edges_of_empty_network_eV` | 空网络原来的带边 (eV) |  |
| `error_if_own_edges_eV` | 用它的误差 (eV) |  |

## 13_pending_tasks.csv（Excel：13 待算任务）

还没有结果的计算：每个任务一个文件夹，输入都已备好。批次：now = 现在继续的小晶胞；on hold = 17 和 11 个大晶胞（2026-12-30 已停）；later = 以后再算（06、07、20–22）。任务包 24 个，见 inputs/stability_and_L1/README.md。

| 列 | 中文 | 说明 |
|---|---|---|
| `task` | 编号 |  |
| `batch` | 批次 | now = 现在就交；after task 17 = 大晶胞，17 算通后由脚本自动交；later = 以后再算，不在任务包里 |
| `network` | 网络 | qHP 或 qTP2 |
| `metal` | 金属 | none = 不填金属 |
| `filling_pct` | 填充率 (%) | 填了金属的笼占全部笼的百分比；每个填充率是一个单独的结构，不是掺杂量 |
| `calculation` | 算什么 |  |
| `gives` | 用来回答什么 |  |
| `inputs` | 输入文件夹 |  |

## 14_cage_weights.csv（Excel：14 带边在哪个笼）

最高占据带和最低空带在哪个笼上（Ca、Ba@qHP 50% 和 Na@qHP 100%；Y@qHP 100% 是金属，见 round10）。PROCAR（LORBIT=11），160 个 k 点；百分比按所分类原子（笼碳 + 金属）的投影之和归一化，不是占总波函数；空笼与笼 2 按体系而定。

| 列 | 中文 | 说明 |
|---|---|---|
| `network` | 网络 | qHP 或 qTP2 |
| `metal` | 金属 | none = 不填金属 |
| `filling_pct` | 填充率 (%) | 填了金属的笼占全部笼的百分比；每个填充率是一个单独的结构，不是掺杂量 |
| `band_role` | 带 | VBM = 最高占据带；CBM = 最低空带 |
| `band` | 能带序号 |  |
| `energy_min_eV` | 能量最低 (eV) |  |
| `energy_max_eV` | 能量最高 (eV) |  |
| `band_width_meV` | 带宽 (meV) | 沿 Γ–X–U–Y–Γ |
| `metal_cage_pct` | 含金属笼 (%) | Ca/Ba 50%：填金属的笼；Na 100%：两个笼之和 |
| `cage_1_pct` | 笼 1 (%) | Ca/Ba：填金属的笼；Na：第一个笼 |
| `cage_2_pct` | 笼 2 (%) | 只对 Na 100% |
| `empty_cage_pct` | 空笼 (%) | 只对 Ca/Ba 50% |
| `metal_atom_pct` | 金属原子 (%) | 金属原子本身的投影；很低 |

## 15_metallic_networks.csv（Excel：15 无带隙网络的输运）

没有带隙的网络（碱金属）在自己的电子数下的输运。BoltzTraP2，PBE 能带，不开自旋，弛豫时间固定 10 fs，厚度 7 Å。前三个量是按填充后的电子数；“最好”三列是再改变不超过 10¹⁴ cm⁻² 的电子数后最高的功率因子。

| 列 | 中文 | 说明 |
|---|---|---|
| `network` | 网络 | qHP 或 qTP2 |
| `metal` | 金属 | none = 不填金属 |
| `filling_pct` | 填充率 (%) | 填了金属的笼占全部笼的百分比；每个填充率是一个单独的结构，不是掺杂量 |
| `T_K` | 温度 (K) |  |
| `direction` | 方向 | x 沿 a，y 沿 b |
| `density_cm2` | 电子浓度 (cm⁻²) | 每个笼 1 个电子 |
| `S_uV_K` | Seebeck (μV/K) |  |
| `PF_uW_cmK2` | 功率因子 (μW cm⁻¹ K⁻²) |  |
| `kappa_e_W_mK` | 电子热导 (W/mK) |  |
| `best_PF_uW_cmK2` | 最好的功率因子 |  |
| `best_S_uV_K` | 此时的 Seebeck (μV/K) |  |
| `best_change_cm2` | 电子数的改变 (cm⁻²) | 负 = 取走电子 |
