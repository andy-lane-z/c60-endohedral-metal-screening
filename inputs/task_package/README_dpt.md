# C60 网络：补齐 L1 电子输运的形变势（任务 23–35）

L1 = BoltzTraP2 能带 + 形变势给出的弛豫时间。**这个包只有新任务，和前两个包（06–18、19–22）没有重复。** 一个文件夹 = 提交一次作业，每个作业 2 节点 × 32 核。

| 任务 | 结构 | 什么时候算 | 预计用时 |
|---|---|---|---|
| `23_DPT_Sr_qHP` | Sr@qHP，每个笼都填 | **现在** | 1–2 天 |
| `24_DPT_Ca50_qHP` | Ca@qHP，填 50% | **现在** | 1–2 天 |
| 25、26、27 | Sr、Ca@qTP2 和 Sr@qHP，填 50% | 09、10、19 算完以后，用脚本生成（第 4 步） | 各 1–2 天 |
| 28–35 | 填 25%、75% 的 8 个结构 | 11–18 算完以后，用脚本生成；没有带隙的自动跳过 | 各约 3–5 天 |

每个结构算 5 个应变点：不加应变，x、y 方向各 ±1%。用 6 个已算完的结构检验过，和以前的 9 个点相比，声学散射强度相差不超过 10%。用时按以前相近计算外推，只供排队参考。

## 怎么算

**1. 上传到集群，解压到前两个包旁边**

```bash
unzip C60_tasks_23-35_DPT.zip && cd C60_tasks_23-35_DPT
```

没有 `unzip` 时用 `python3 -m zipfile -e C60_tasks_23-35_DPT.zip .`

**2. 生成 POTCAR 并检查输入**（换成以前用的同一套 PBE 赝势库）

```bash
POTDIR=/你的路径/potpaw_PBE bash 1_prepare.sh
```

**3. 提交 23 和 24**

```bash
bash 2_submit.sh 23 24
```

**4. 09、10、19 算完以后，生成 25–27**（路径换成那两个包的位置；算完一个就可以先生成一个）

```bash
python3 make_dpt.py ../C60_next_tasks_2026-12-26/09_fill_Sr_qTP2_50pct ../C60_next_tasks_2026-12-26/10_fill_Ca_qTP2_50pct ../C60_tasks_19-22_Sr50_Na_spin/19_fill_Sr_qHP_50pct
```

脚本读出带隙：HSE06 带隙小于 0.2 eV 的不生成，其余生成新的任务文件夹。然后重复第 2 步，再提交，例如：

```bash
bash 2_submit.sh 25
```

11–18 算完以后同样处理。集群上没有 `python3` 时，把结果传回来，由我生成。

**5. 随时查看进度**

```bash
bash 3_check.sh
```

**6. 打包结果**（算完几个先传几个；文件在 `results/`，不含 POTCAR）

```bash
bash 4_collect.sh
```

## 出问题时

| 现象 | 处理 |
|---|---|
| 作业超时或中断 | 再提交一次同一个任务；完成的步骤会跳过 |
| `.out` 里写 `electronic steps diverge` 或 `stop, send the results` | 停下，不要反复提交，打包发回来 |
| `vasp.log` 里有 `llc_id >= 0` | 节点的 MPI 故障。把 `.out` 里的节点名加到 `run.slurm` 的 `--exclude` 后重新提交 |
| 内存不足（OOM） | 把 `run.slurm` 的 `--mem` 调大，或节点数加倍 |

ENCUT、k 网格、`IVDW`、EDIFF、SIGMA、`LDIPOL`、`IDIPOL` 不要改，否则不能与旧数据比较。`KPAR`、`NCORE`、分区和 VASP 路径可以改。
