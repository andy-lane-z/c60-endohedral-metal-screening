# 输运第三阶段（共 53 个 VASP 计算 + 已修正的分析脚本）

由 `make_stage3.py` 生成，可复现。所有计算都是 PBE+D3、`ISPIN = 1`，HSE 除外。POTCAR 按各文件夹的 `POTCAR_SPEC` 生成。

## 总览

| 文件夹 | 个数 | 目的 | 提交顺序 |
|---|---|---|---|
| `hse_gap/` | 3 | 纯 qHP 重跑 + Ca、Ba 50% 的 HSE 带隙 | 立即提交，互相独立 |
| `bands_50pct/` | 2 | Ca、Ba 50% 的能带路径（确认间接隙） | 立即提交；一个作业里先做 SCF 再做能带 |
| `partial_filling_rerun/` | 12 | 25%、75% 重跑（Ca、Ba），已加长胞防振荡的混合参数 | 每个体系依次 `1_relax` → `2_scf` → `3_dense_dos_boltztrap` |
| `adp_strain/` | 36 | 热电候选 Ca@qHP、Ba@qHP（满填）的形变势 | 先交全部 `1_relax`，完成后交同一应变的 `2_static` |

**建议：** 先提交 `hse_gap/`、`bands_50pct/`、`adp_strain/*/*/1_relax` 和 `partial_filling_rerun/*/*/1_relax`（共 27 个）。

---

## 1. `hse_gap/`（3 个）

| 子文件夹 | 结构 | 说明 |
|---|---|---|
| `qHP_pristine` | 纯 qHP | 与上一轮完全相同的输入。上次失败是 mpirun 总线错误（节点问题），不是 INCAR 的问题；换节点重投即可 |
| `Ca_qHP_50pct`、`Ba_qHP_50pct` | 第 5 轮弛豫后的 50% 结构（已去掉 CONTCAR 的速度块） | PBE 隙 0.195 / 0.096 eV；HSE 后预计明显增大 |

设置：`LHFCALC`、`HFSCREEN = 0.2`、`AEXX = 0.25`、D3-HSE 参数 `VDW_A1/A2/S8 = 0.383/5.685/2.310`，k 4×3×1，单点计算。
**读结果：** 取所有 k 点上最高占据态与最低空态之差。

## 2. `bands_50pct/`（2 个，一个作业里两步）

`run.slurm` 依次执行：
1. `INCAR.scf` + `KPOINTS.scf`（8×6×1）做静态计算，结果复制到 `scf/`（OUTCAR、OSZICAR、EIGENVAL、vasprun.xml、vasp.log）；
2. `INCAR.band` + `KPOINTS.band`（Γ–X–U–Y–Γ，每段 40 个点）用同一个 CHGCAR 做能带计算。

**读结果：** 能带的 EIGENVAL 在作业目录下。检查间接隙的位置（第 5 轮密网格给出 VBM 在 X 附近、CBM 在 (0, 0.44) 附近），以及带边沿 x、y 的色散。

## 3. `partial_filling_rerun/`（12 个）

结构、k 网格、`run.slurm` 与上一轮相同，只改了 `1_relax` 和 `2_scf` 的 INCAR：

    AMIN = 0.01     ! 2x1 超胞 a = 18.4 A，抑制电荷振荡
    AMIX = 0.1
    BMIX = 1.0
    NELMDL = -12    ! 先做 12 步非自洽迭代，稳定初始波函数

**为什么：** 上一轮 75% 的 SCF 在前 12 步正常收敛（−2128 eV），第 13 步起发散到 10⁹ eV，电子数始终正确（990），结构也没有重叠原子（键数 376 = 2 × 188）。
这是长胞金属体系典型的电荷振荡（charge sloshing），与结构无关；50% 用的是原胞，同样的设置就能收敛。
新 25% 失败是启动环境问题（exit 127、缺 `rocm/3.3` 模块），重新提交即可。

**若仍发散：** 把 `AMIN/AMIX/BMIX` 三行删掉，改为 `ALGO = All` 和 `TIME = 0.2`。
`3_dense_dos_boltztrap` 是非自洽计算（`ICHARG = 11`），没有加这些参数。

## 4. `adp_strain/`（36 个）

**为什么换体系：** HSE 已确认满填的 Ca/Sr/Ba@qHP 是窄隙半导体（0.20–0.33 eV），它们才是热电候选。
它们的载流子来自自己的带边，而不是纯 qHP 的，所以 ADP 必须在这两个体系上算。

| 子文件夹 | 计算什么 | 依赖 | 设置 |
|---|---|---|---|
| `<M>_qHP/<应变>/1_relax` | 固定应变后的晶胞，只弛豫原子 | 无 | `ISIF = 2`，`EDIFFG = -0.01`，k 4×3×1 |
| `<M>_qHP/<应变>/2_static` | 带边、总能、LOCPOT | 同一应变的 `1_relax`（自动复制 CONTCAR） | `LVHAR = .TRUE.`，k 8×6×1 |

应变：x、y 各 −1.0%、−0.5%、+0.5%、+1.0%，加一个 `eps_0`。

**分析（在集群上）：**

    python3 adp_strain/adp_analysis.py adp_strain/Ba_qHP /path/to/transport_stage1/Ba_qHP/3_dense_dos_boltztrap
    python3 adp_strain/combine_btp2_adp.py btp2_Ba_qHP.csv adp_Ba_qHP.json

## 5. 脚本（已修正，替换上一轮的版本）

| 脚本 | 修正内容 |
|---|---|
| `adp_strain/adp_analysis.py` | 密网格 EIGENVAL 按时间反演约化（`ISYM = 0` 也会约化）：现在把 k 和 −k 映射到同一点。只用时间反演，不假设镜面对称（结构是 P1）。有效质量大于 20 m_e 时给出"准一维平带，二维 ADP 不适用"的警告 |
| `boltztrap2/run_btp2.py` | 新增 `mu_minus_midgap_eV` 一列（`ISMEAR = -5` 时 E_F 落在价带顶，不能直接当参考）；汇总只在 \|n\| ≤ 10¹⁴ cm⁻² 内找最优（`--nmax` 可调），避免挑到深掺杂区 |
| `adp_strain/combine_btp2_adp.py` | 默认输出名不再可能覆盖输入；汇总用带隙中点为参考 |

三个脚本都在已知答案的模型上重新测试过；有效质量在真实的 qHP、qTP2 密网格上与 `adp_analysis_tr.py` 的结果一致。

**注意：** 载流子浓度一列（`n2D_cm2`）由电子数直接算出，与化学势参考点无关，比较不同体系时用它最可靠。
