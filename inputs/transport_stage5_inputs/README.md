# 输运第五阶段输入包（2026-12-25 生成，未运行）

> **1_Ba50 的两种排列已改用 [`../stability_and_L1/`](../stability_and_L1/README.md) 的 06、07；** 三个振动已算完（第 8 轮）。

5 个文件夹，每个提交一次 `run.slurm`（2 节点 × 32 核，已排除 node909）。生成脚本：`make_stage5.py`。

| 文件夹 | 内容 | 预计耗时 | 回答什么 |
|---|---|---|---|
| `1_Ba50_zigzag_2x1`、`1_Ba50_double_rows_1x2` | Ba@qHP 50% 两种排列，在第 7 轮最后算完的几何上做 `1_scf` → `2_dos`，**不再弛豫** | 各约半天到一天 | 带隙是否保留；排列能差 |
| `2_hessian_Ca_qTP2`、`_Sr_`、`_Ba_` | 只移动金属的有限位移（与第一阶段 qHP 相同的做法） | 各 < 1 h | qTP2 里金属振动有多软，决定 κ_L 先算哪种金属 |

耗时按仓库里相近计算的 OUTCAR 用时外推，仅供排队参考。

## 为什么 B 组不续算弛豫

- 两个结构离收敛只差一点（Fmax 0.025 / 0.031 eV/Å，最后一步能量只变 0.4 / 0.8 meV），再弛豫不会改变带隙结论。
- EDWAV 出在 `ALGO = All` 的直接最小化里，续算仍用 `ALGO = All` 可能再次中断。`1_scf` 改用 `ALGO = Normal`（与第 5 轮有序参考相同）；
  若不收敛，脚本自动改跑 `1b_scf_algo_all`（从随机波函数开始，第 7 轮第 1 个离子步就是这样收敛的）。

排列能差（每个超胞，再除以 2 得每个 Ba；k 网格与参考严格等价，SIGMA 同为 0.02）：

    ΔE = E0(SCF) − 2 × (−1076.13743338 eV)

由弛豫末步得到的初步值：之字链 −9 meV/Ba，双排约 −3 meV/Ba（网格不等价），三种排列 PBE 隙 0.06–0.10 eV；
见 `calculations/transport_screening_2026-12-25/`。

## 提交

    cd inputs/transport_stage5_inputs
    for d in 1_* 2_*; do (cd $d; for p in $(cat POTCAR_SPEC); do cat $POTDIR/$p/POTCAR; done > POTCAR; sbatch run.slurm); done

上传时请保留：INCAR、KPOINTS、POSCAR、OSZICAR、OUTCAR、EIGENVAL、vasp.log、Slurm 的 .out/.err。

## 重试 Ba 50% 的两种排列（2026-12-26）

第一次运行时 `1_scf`（ALGO = Normal）电子步发散。**不要直接重投 `run.slurm`**：它会先重跑 `1_scf`，再花十几个小时才轮到 `1b_scf_algo_all`。
改用 `run_retry_1b.slurm`，只跑 `1b_scf_algo_all` → `2_dos`；电子步发散时脚本会自动停掉 VASP，再次提交会跳过已完成的步骤。
