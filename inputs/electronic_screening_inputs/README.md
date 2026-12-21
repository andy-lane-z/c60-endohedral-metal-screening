# 电子筛选输入包（第 1 步：先筛电子性能，再决定给谁算 κL）

**要算的就是下面 5 个文件夹，共 15 个 VASP 计算。** 每个文件夹提交一次 `run.slurm`（1 节点 64 核），脚本会按顺序跑完里面的 3 个子步骤。这一轮只用 PBE 带隙筛选，不算 HSE。

| 文件夹 | 体系 | 子步骤（自动顺序执行） | 回答什么问题 |
|---|---|---|---|
| `A_qTP2_Ca_full_filling` | Ca@qTP2，满填，61 原子 | `1_scf` → `2_bands` → `3_dense_dos_boltztrap` | 含金属的 qTP 是否有带隙（能带是否重叠）、功率因子能否超过无金属 qTP |
| `A_qTP2_Sr_full_filling` | Sr@qTP2，满填 | 同上 | 同上 |
| `A_qTP2_Ba_full_filling` | Ba@qTP2，满填 | 同上 | 同上 |
| `B_Ba_qHP_50pct_2x1_zigzag_chains` | Ba@qHP 50 %，2×1 超胞（240 C + 2 Ba） | `1_relax` → `2_scf` → `3_dos` | 金属换一种排列后带隙还在不在；排列能差 |
| `B_Ba_qHP_50pct_1x2_double_rows` | Ba@qHP 50 %，1×2 超胞（240 C + 2 Ba） | 同上 | 同上（金属聚集的极端情况） |

建议先交 A 组（小体系，快），B 组可以同时交；B 组如果 `1_relax` 电子步发散，等第四阶段 `3_scf_tests_Ba_qHP_75pct` 的诊断结果，把有效的设置（T1/T2/T3）改进 B 组 INCAR 后重交。

## 提交前

1. 在每个文件夹顶层生成 POTCAR（`POTCAR_SPEC` 在顶层，脚本会自动拷进各子目录）：

       for d in A_* B_*; do (cd $d; for p in $(cat POTCAR_SPEC); do cat $POTDIR/$p/POTCAR; done > POTCAR); done

2. 进入文件夹 `sbatch run.slurm`。

## A 组：Ca/Sr/Ba@qTP2 满填

- 结构：round3a 已收敛的 `2_qTP2_{M}_inside_cage/CONTCAR`（94 条 C–C 键，金属在笼内，0 μB）。
- 设置与 `transport_stage1_inputs/qTP2_pristine` 完全一致（PBE+D3，偶极修正，ISPIN=1）：
  - `1_scf`：8×8×1，写 CHGCAR、AECCAR（Bader）；
  - `2_bands`：G–X–U–Y–G，每段 40 点；
  - `3_dense_dos_boltztrap`：16×16×1，ISMEAR=−5，NBANDS=208，`vasprun.xml` 直接给 BoltzTraP2；
- 跑完自动删拷贝的 CHGCAR。
- HSE 只给通过筛选的体系算：`python3 inputs/electronic_screening_inputs/make_screening.py --hse` 会在 A 组加回 `4_hse_gap`（HSE06+D3，4×4×1，从 PBE WAVECAR 起跑）。

## B 组：Ba 50 % 的金属排列

qHP 的笼是中心矩形格子，每个笼 6 个近邻。50 % 填充在 2×1 / 1×2 超胞内只有三种不同排列；碳骨架有 x、y 镜面（核对到 0.008 Å），其它排列都与这三种等价：

| 排列 | 每个满笼的满近邻数 | 计算 |
|---|---|---|
| 有序（满笼沿 a 成直链） | 2/6 | **已有**：round5 原胞 `filling_50pct/Ba_qHP_50pct` |
| 之字链（沿 b） | 2/6 | `B_..._2x1_zigzag_chains` |
| 双排（沿 a，金属聚集） | 4/6 | `B_..._1x2_double_rows` |

- 起始结构：round3a Ba@qHP 满填 CONTCAR 扩胞后删 2 个 Ba；376 条 C–C 键，Ba 偏离笼心 0.73 Å，与满填一致。
- `1_relax`：ISIF=3 只弛豫 a、b（c=25 Å），**ALGO=All**（2×1 的 75 % 超胞用密度混合发散过）；如果没收敛，脚本会停下并提示用 CONTCAR 续算。
- `2_scf`：k 网格与 round5 原胞 8×6×1 **严格等价**（2×1 用 4×6×1，1×2 用 8×3×1），SIGMA 同为 0.02，所以排列能差直接算：

      ΔE = E(超胞 2_scf) − 2 × E(round5 Ba_qHP_50pct/2_scf)

- `3_dos`：ISMEAR=−5，NBANDS=672，读带隙和 E_F 附近 DOS。

## 跑完怎么判断（筛选标准）

1. **A 组（PBE 判据）**：E_F 落在带隙内、价带和导带不重叠（PBE 隙 > 0，哪怕只有几 meV）→ 记为半导体；BoltzTraP2 功率因子（τ = 1e-14 s，同一刚性能带设置）≥ 无金属 qTP → 进入 κL 候选，候选再补 HSE。
   PBE 会系统低估带隙：qHP 系列 HSE 比 PBE 大 0.20–0.57 eV，大小顺序不变（Ba/Sr 满填 PBE 只有 0.001 eV，HSE 0.20/0.25 eV）。所以 PBE 隙≈0 但带不重叠的体系不能直接判为金属。
2. **B 组**：两种排列都保留带隙（PBE 下与有序的 0.096 eV 同量级、不关闭）→ 50 % 有序模型的输运结论可用；ΔE 给出金属倾向于均匀还是聚集。若带隙关闭，n 型 54 % 填充的结论要降级。
3. 结果整理进 `calculations/` 新一轮目录后，我再统一跑 BoltzTraP2 + ADP 并挑选做 κL 的体系。

重新生成这个包：`python3 inputs/electronic_screening_inputs/make_screening.py`（在仓库根目录运行）。
