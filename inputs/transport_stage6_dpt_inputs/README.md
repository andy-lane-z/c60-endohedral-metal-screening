# 输运第六阶段输入包：形变势（2026-12-25 生成，未运行）

3 个文件夹，每个提交一次 `run.slurm`（2 节点 × 32 核，已排除 node909）。生成脚本：`make_stage6.py`。

| 文件夹 | 优先级 | 预计耗时 |
|---|---|---|
| `Sr_qTP2`、`Ca_qTP2`（满填，61 原子） | **先做** | 各约 7–9 h（无金属 qTP2 每个应变点 0.5–1 h） |
| `Ba_qHP_50pct`（121 原子） | 可以晚一点 | 约 2 天（Ca、Ba@qHP 每个应变点 3–7 h） |

耗时按仓库里相近计算的 OUTCAR 用时外推，仅供排队参考。

每个文件夹有 9 个应变点：`eps_0`，x、y 各 ±0.5%、±1.0%。每点先 `1_relax`（固定晶胞，只弛豫原子），再 `2_static`。
设置与第 5、6 轮的应变系列相同，只有并行参数不同；`2_static` 的初始结构由脚本从 `1_relax/CONTCAR` 复制。
作业中断后直接再次提交，已完成的步骤会跳过；弛豫未收敛的点不做静态，作业以非零状态退出。

`LDIPOL`/`IDIPOL = 3` 不能去掉：OUTCAR 里片层上下两侧的真空能级是 E1 的能量零点（取平均值）。

## 提交

    cd inputs/transport_stage6_dpt_inputs
    for d in Sr_qTP2 Ca_qTP2 Ba_qHP_50pct; do (cd $d; for p in $(cat POTCAR_SPEC); do cat $POTDIR/$p/POTCAR; done > POTCAR; sbatch run.slurm); done

上传时请保留每一步的 INCAR、KPOINTS、POSCAR、CONTCAR、OSZICAR、OUTCAR、EIGENVAL、vasp.log，以及 Slurm 的 .out/.err（不要上传 POTCAR）。

## 算完之后

    python3 calculations/transport_dpt_2026-12-25/scripts/run_dpt.py --add Sr_qTP2=<文件夹> Ca_qTP2=<文件夹> Ba_qHP_50pct=<文件夹>
