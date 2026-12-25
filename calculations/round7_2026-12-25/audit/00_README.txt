Stage4 + electronic screening | 20261225_141854_001762
主要步骤初检通过 14/23；另列 Ca 路径配套 SCF（可能复用）。
需复核项（包括附属记录）
transport_stage4_checked_20261221/transport_stage4_inputs/3_scf_tests_Ba_qHP_75pct/T1_algo_all  缺OUTCAR
transport_stage4_checked_20261221/transport_stage4_inputs/3_scf_tests_Ba_qHP_75pct/T2_no_dipole  缺OUTCAR
transport_stage4_checked_20261221/transport_stage4_inputs/3_scf_tests_Ba_qHP_75pct/T3_sigma_0.10  缺OUTCAR
electronic_screening_checked_20261222/electronic_screening_inputs/B_Ba_qHP_50pct_2x1_zigzag_chains/1_relax  缺正常结束标记,弛豫需复核
electronic_screening_checked_20261222/electronic_screening_inputs/B_Ba_qHP_50pct_2x1_zigzag_chains/2_scf  缺OUTCAR
electronic_screening_checked_20261222/electronic_screening_inputs/B_Ba_qHP_50pct_2x1_zigzag_chains/3_dos  缺OUTCAR
electronic_screening_checked_20261222/electronic_screening_inputs/B_Ba_qHP_50pct_1x2_double_rows/1_relax  缺正常结束标记,弛豫需复核
electronic_screening_checked_20261222/electronic_screening_inputs/B_Ba_qHP_50pct_1x2_double_rows/2_scf  缺OUTCAR
electronic_screening_checked_20261222/electronic_screening_inputs/B_Ba_qHP_50pct_1x2_double_rows/3_dos  缺OUTCAR
初检只查标记与部分文件，不等同物理验收。复核行勿直接用于结论。T1/T2/T3 仅诊断。配套 SCF 无须重复计数。
采样带边差按非自旋极化偶数电子的 N=NELECT/2 取 min E(N+1)−max E(N)，路径结果仅限路径。检查部分占据、网格和金属性后再解释。
B 组使用 2_scf 的 energy(sigma->0)，减去 2×(-1076.13743338 eV)，参考为 12 月 21 日包 Ba_qHP_50pct/2_scf，按超胞计，每 Ba 除以 2。请核对赝势、展宽和等效网格。
Ca 补点的电势按首个标量网格逐层平均。adp_results 为随输入包附带的历史拟合，须合并补点后更新。未自动运行输运分析。
保留 A 组密网格 XML。日志大于 2 MiB 仅留首尾。省略 POTCAR、重启文件、电荷密度和三维 LOCPOT。原件请留服务器。