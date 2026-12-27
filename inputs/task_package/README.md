# C60 内嵌金属网络：待算任务包（2026-12-25）

> **已被 [`../stability_and_L1/`](../stability_and_L1/README.md) 取代，只作记录。** 不要再用这里的脚本打包提交。

共 8 个任务，**一个文件夹 = 一个任务 = 提交一次作业**。任务之间互不依赖，可以同时提交，也可以分批。
VASP 6.4.3，每个作业 2 节点 × 32 核，已排除有 MPI 故障的 node909。

## 任务一览

| 文件夹 | 算什么 | 作业内的步骤 | 预计用时 | 用来回答 |
|---|---|---|---|---|
| `01_DPT_Sr_qTP2` | Sr@qTP2 的形变势 | 9 个应变点，每点 弛豫 → 静态 | 7–9 h | 弛豫时间 τ；**最优先** |
| `02_DPT_Ca_qTP2` | Ca@qTP2 的形变势 | 同上 | 7–9 h | 同上；**最优先** |
| `03_hessian_Sr_qTP2` | Sr 在笼内的振动 | 有限位移，只动金属 | < 1 h | Sr 位置是否稳定，振动多软 |
| `04_hessian_Ca_qTP2` | Ca 在笼内的振动 | 同上 | < 1 h | 同上；与 03 一起决定先算谁的晶格热导 |
| `05_hessian_Ba_qTP2` | Ba 在笼内的振动 | 同上 | < 1 h | 对照 |
| `06_SCF_DOS_Ba50_zigzag` | Ba@qHP 50%，之字链排列 | 自洽 → 态密度 | 0.5–1 天 | 换排列后带隙是否保留；排列能差 |
| `07_SCF_DOS_Ba50_double_rows` | Ba@qHP 50%，双排排列 | 同上 | 0.5–1 天 | 同上 |
| `08_DPT_Ba50_qHP` | Ba@qHP 50% 的形变势 | 9 个应变点，每点 弛豫 → 静态 | 约 2 天 | 备选体系的 τ；可以最后算 |

用时按以前相近计算外推，只供排队参考。时间紧就先交 01–05。

## 怎么算

**1. 上传并解压**

```bash
unzip C60_tasks_2026-12-25.zip && cd C60_tasks_2026-12-25
```

没有 `unzip` 时用 `python3 -m zipfile -e C60_tasks_2026-12-25.zip .`

**2. 生成 POTCAR 并检查输入**（赝势有版权，压缩包里没有；把路径换成你的 PBE 赝势库，里面应有 `C/`、`Ca_sv/`、`Sr_sv/`、`Ba_sv/`）

```bash
POTDIR=/你的路径/potpaw_PBE bash 1_prepare.sh
```

每个任务都显示"可以提交"再继续。请用以前算这个课题的同一套赝势库，否则能量和带边不能与旧数据比较。

**3. 提交**

```bash
bash 2_submit.sh 01 02 03 04 05
```

```bash
bash 2_submit.sh 06 07 08
```

全部一起交用 `bash 2_submit.sh all`。已在队列中或已算完的任务不会重复提交。

**4. 查看进度**

```bash
bash 3_check.sh
```

**5. 打包结果**

```bash
bash 4_collect.sh
```

得到 `results/<任务名>.tar.gz`，上传到 GitHub 仓库或直接发给我。包里不含 POTCAR。可以先传算完的任务，不用等全部。

如果账号、分区或 VASP 路径变了，改每个 `run.slurm` 里的 `#SBATCH -p` 和 `VASP=` 两行。

## 怎样算完成

`3_check.sh` 显示"完成"即可，它检查的是：

- 弛豫：OUTCAR 有 `reached required accuracy`；
- 静态、自洽、态密度：OUTCAR 有 `aborting loop because EDIFF is reached`；
- 振动：给出 3 个金属频率。出现虚频（`f/i=`）是有意义的结果，表示金属会偏离该位置，不要重算，直接发给我；
- 每一步的 OUTCAR 都以 `General timing` 结尾（正常退出）。

## 出问题时

| 现象 | 处理 |
|---|---|
| DPT 任务超时或中断 | 再运行一次 `2_submit.sh`，已完成的步骤会跳过，弛豫从最后的结构继续 |
| 某个应变点"未收敛" | 再提交一次；第二次仍不行就停下，把结果打包发给我 |
| `06`、`07` 的 `1_scf` 发散 | 停掉，把 `transport_stage5_inputs/` 对应文件夹的 `run_retry_1b.slurm` 放进任务文件夹提交，它只跑 `1b_scf_algo_all` → `2_dos`；重投 `run.slurm` 会先再发散一次 |
| `vasp.log` 里有 `llc_id >= 0` | 节点的 MPI 故障，不是输入问题。看 `.out` 里的节点名，加到 `run.slurm` 的 `--exclude` 后重新提交 |
| 内存不足（OOM） | 把 `run.slurm` 的 `--mem` 调大，或节点数加倍 |

## 请不要改的设置

- **ENCUT、k 网格、`IVDW = 12`、EDIFF、SIGMA**：与以前所有计算相同，改了就不能相减比较。
- **`LDIPOL`、`IDIPOL = 3`**：片层上下两侧的真空能级要靠它输出，形变势以两侧平均值为能量零点。
- **弛豫的 `ISIF = 2`**：应变后的晶胞必须固定，只动原子。
- 改 `KPAR`、`NCORE` 不影响结果，可以按机器调整。

## 应变点的命名（01、02、08）

`eps_0` 是未应变；`x_p1.0pct` 是沿 x 拉伸 1.0%，`y_m0.5pct` 是沿 y 压缩 0.5%。每点先在 `1_relax` 固定晶胞弛豫，
脚本再把 `CONTCAR` 复制成 `2_static/POSCAR`（文件夹里现有的只是占位的初始结构）。

算完后：总能对应变的二次拟合给出弹性常数 C₂D，带边对应变的斜率给出形变势 E₁，由此得到弛豫时间 τ 和功率因子。这一步由我来做。
