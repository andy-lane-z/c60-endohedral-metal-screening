# 输运第二阶段：BoltzTraP2 + ADP（形变势）计算

**方法：** BoltzTraP2 在常数弛豫时间近似下给出 S、σ/τ、PF/τ；ADP（二维声学形变势理论，Takagi / Bardeen–Shockley 公式）
给出迁移率 μ 和弛豫时间 τ；两者合并，得到绝对的 σ、功率因子和电子热导。掺杂体系采用刚性带近似：用对应纯网络的 τ。

POTCAR 不在包内：每个文件夹的 `POTCAR_SPEC` 列出所需数据集，用以前的一行命令生成。所有计算都是 PBE+D3、`ISPIN = 1`，与前几轮一致。

---

## 总览：要提交的 VASP 计算（共 58 个）

| 文件夹 | 个数 | 提交顺序 |
|---|---|---|
| `hse_gap/` | 4 | 立即提交，互相独立 |
| `adp_strain/` | 18 个 `1_relax` + 18 个 `2_static` | 先提交全部 `1_relax`；每个 `1_relax` 完成后再提交同一应变下的 `2_static` |
| `partial_filling_25pct/`、`_50pct/`、`_75pct/` | 18（每个 6 个） | 每个体系依次 `1_relax` → `2_scf` → `3_dense_dos_boltztrap` |

`boltztrap2/` 和 `bader/` 只是脚本，处理已有输出，不需要提交 VASP 计算。

---

## A. `hse_gap/` —— HSE06 带隙（4 个，最重要）

| 子文件夹 | 结构 | 目的 |
|---|---|---|
| `qHP_pristine` | 纯 qHP（第一阶段已弛豫结构） | 重跑：上次缺 D3-HSE 参数而报错，已补上 |
| `Ca_qHP`、`Sr_qHP`、`Ba_qHP` | 碱土填充 qHP（已弛豫） | 判断是窄隙半导体还是半金属；PBE 下隙只有 0–0.04 eV |

- **设置：** `LHFCALC`、`HFSCREEN = 0.2`、`AEXX = 0.25`、`VDW_A1/A2/S8 = 0.383/5.685/2.310`，k 网格 4×3×1，单点计算。
- **提交：** 各自 `sbatch run.slurm`。
- **输出与检查：** 从 OUTCAR 或 EIGENVAL 取所有 k 点上"最高占据态"与"最低空态"之差，就是带隙；确认 SCF 已收敛。
- **结果的用途：** Ca/Sr/Ba@qHP 若有明显带隙（例如 > 0.15 eV），就是热电候选；若仍接近 0，则是半金属，双极效应会压低 Seebeck 系数。

## B. `adp_strain/` —— 形变势与迁移率（36 个）

对**纯 qHP** 和**纯 qTP2**，沿 x（a 轴）和 y（b 轴）分别施加 −1.0%、−0.5%、+0.5%、+1.0% 应变，加上一个不加应变的 `eps_0`，
每个体系 9 个应变点。

| 子文件夹 | 计算什么 | 依赖 | 设置要点 |
|---|---|---|---|
| `<体系>/<应变>/1_relax` | 晶胞固定在应变后的形状，只弛豫原子 | 无 | `ISIF = 2`，`EDIFFG = -0.01`，k 4×3×1（qHP）/ 4×4×1（qTP2） |
| `<体系>/<应变>/2_static` | 静态计算，输出带边（EIGENVAL）、总能（OUTCAR）和静电势（LOCPOT） | 同一应变的 `1_relax`（run.slurm 会自动复制 CONTCAR） | `LVHAR = .TRUE.`，k 8×6×1 / 8×8×1 |

应变文件夹命名：`x_m1.0pct` 表示沿 x 压缩 1%，`y_p0.5pct` 表示沿 y 拉伸 0.5%，`eps_0` 为不加应变。

**算完后分析（在集群上运行）：**

    python3 adp_analysis.py adp_strain/qHP_pristine  /path/to/transport_stage1/qHP_pristine/3_dense_dos_boltztrap
    python3 adp_analysis.py adp_strain/qTP2_pristine /path/to/transport_stage1/qTP2_pristine/3_dense_dos_boltztrap

- 第二个参数用的是第一阶段**密网格**计算（`3_dense_dos_boltztrap`）的 EIGENVAL 和 POSCAR，用来求有效质量。
- 输出 `adp_<体系>.json`，以及电子和空穴在 x、y 两个方向的 C2D、E1、m*、迁移率 μ 和 τ（300–700 K）。

**需要检查：**
- C2D 应为正值（C60 网络约几十到一百多 N/m）；能量–应变的二次拟合应当平滑。
- E1 来自"带边减真空能级"对应变的线性拟合，真空能级从 LOCPOT 的平面平均中取。
- 有效质量由密网格上的有限差分得到，系统偏差为几个百分比（在已知答案的模型上测试过）。如有更准确的能带拟合值，
  可用 `--masses ME_X ME_Y MH_X MH_Y` 覆盖。
- 若 C60 的导带或价带有简并或交叉，有限差分会取错能带，此时应查看能带图并手动给出有效质量。

## C. `boltztrap2/` —— BoltzTraP2（只是脚本）

    pip install BoltzTraP2
    cd boltztrap2 && ./run_all.sh /path/to/transport_stage1

- 读取第一阶段每个体系 `3_dense_dos_boltztrap/vasprun.xml`（7 个体系），输出 `results/btp2_<体系>.csv`：
  S、片层 σ/τ、PF/τ、电子热导/τ，随化学势（纯网络 ±1.4 eV，填充体系 ±0.6 eV）和温度（300–700 K）变化。
- 第一阶段密网格计算用的是 `ISYM = 0`；脚本会先去掉对称等价的 k 点（否则拟合失败），并在二维晶胞中自动加大插值倍数。
- 已在已知答案的双能带模型上验证。建议先单独跑一个体系，确认能读取 vasprun.xml，再批量运行。

## D. 合并 BoltzTraP2 与 ADP（只是脚本）

    python3 adp_strain/combine_btp2_adp.py boltztrap2/results/btp2_qHP_pristine.csv adp_qHP_pristine.json
    python3 adp_strain/combine_btp2_adp.py boltztrap2/results/btp2_Ba_qHP.csv      adp_qHP_pristine.json   # 刚性带：用纯 qHP 的 τ

- 输出 `abs_<体系>.csv`：绝对的片层电导（S）、片层功率因子（W K⁻²）、电子热导；以及按有效厚度 7 Å 换算的
  σ（S/m）、PF（μW cm⁻¹ K⁻²）、κ_e（W m⁻¹ K⁻¹）。同时打印每个温度下 n 型、p 型、x、y 方向的最优功率因子。
- n 型的行用电子的 τ，p 型用空穴的 τ。
- **限制：** 对金属性的填充体系（Na、Cs），ADP 和刚性带都只是粗略估计；ADP 只包含声学声子散射，
  实际迁移率会更低，PF 应视为上限。

## E. `bader/` —— 电荷转移（只是脚本）

    cd bader && ./run_bader.sh /path/to/transport_stage1

- 需要 `bader` 和 `chgsum.pl`（VTST 工具），以及每个 `1_scf` 中已有的 AECCAR0、AECCAR2、CHGCAR、POTCAR。
- 输出 `bader_summary.txt`：每个金属原子的电荷（正值表示失去电子），以及碳网络得到的电子总数。

## F. 填充率序列：`partial_filling_25pct/`、`partial_filling_50pct/`、`partial_filling_75pct/`（18 个）

Ca 和 Ba 各算 25%、50%、75% 三个填充率，加上已有的 0%（纯 qHP）和 100%（满填），构成完整的填充率序列。
起始结构都取自已弛豫的满填网络，再去掉部分金属；由 `make_partial_filling.py` 生成，可以复现。

| 填充率 | 晶胞 | 原子数 | 每笼电子（碱土） | 预期 | k 网格（弛豫 / 静态 / 密网格） |
|---|---|---|---|---|---|
| 25% | 2×1 超胞，4 个笼放 1 个 | 241 | 0.5 | 纯网络导带中的电子，n 型 | 2×3×1 / 4×6×1 / 8×9×1 |
| 50% | 原胞，2 个笼放 1 个 | 121 | 1.0 | 电子数与碱金属满填相同，可能是金属 | 4×3×1 / 8×6×1 / 16×9×1 |
| 75% | 2×1 超胞，4 个笼放 3 个 | 243 | 1.5 | 相对满填少 0.5 个电子，p 型（"接近满填"一侧） | 2×3×1 / 4×6×1 / 8×9×1 |

50% 用原胞，因为"每个原胞放 1 个金属"本身就是 50%，比 2×1 超胞便宜一半。另一种排列（2×1 超胞中两个金属在同一列）
是可选的补充，不在本包内。

每个体系的三步：

| 子文件夹 | 计算什么 | 依赖 | 设置 |
|---|---|---|---|
| `1_relax` | 弛豫面内晶胞和原子 | 无 | `ISIF = 3` + `LATTICE_CONSTRAINTS`，c 固定 25 Å |
| `2_scf` | 静态，输出 CHGCAR（以及用于 Bader 的 AECCAR） | `1_relax`（自动复制 CONTCAR） | `LAECHG = .TRUE.` |
| `3_dense_dos_boltztrap` | 密网格，四面体法 DOS，vasprun.xml 用于 BoltzTraP2 | `1_relax` 的 CONTCAR、`2_scf` 的 CHGCAR（自动复制） | `ICHARG = 11` |

**算完后：**

    cd boltztrap2 && ./run_all.sh /path/to/partial_filling_25pct /path/to/partial_filling_50pct /path/to/partial_filling_75pct
    python3 ../adp_strain/combine_btp2_adp.py results/btp2_Ba_qHP_75pct.csv adp_qHP_pristine.json

**要看的：**
- 能带：与满填和纯 qHP 对比，判断刚性带近似是否成立（能带形状不变，只是费米能移动）。
- 费米能位置与载流子浓度，以及 BoltzTraP2 在各自费米能处给出的 Seebeck 系数。
- 75% 的结果检验"接近满填"这一侧。只有当 HSE 确认满填的 Ca/Ba@qHP 有带隙时，这一侧才可能是好的 p 型热电材料。
