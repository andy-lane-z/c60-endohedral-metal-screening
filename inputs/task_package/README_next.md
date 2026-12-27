# C60 网络：剩下要算的 13 个任务（2026-12-26）

> **已被 [`../stability_and_L1/`](../stability_and_L1/README.md) 取代，只作记录。** 下面的提交说明已过时。

01–05 已经算完。这个包取代以前两个压缩包里还没算的部分，编号不变。**一个文件夹 = 一个任务 = 提交一次作业**，互不依赖，每个作业 2 节点 × 32 核。

| 文件夹 | 算什么 | 预计用时 | 什么时候交 |
|---|---|---|---|
| `17_fill_Ba_qHP_25pct` | Ba@qHP 填 25% | 1–2 天 | **第一批**（试跑） |
| `09_fill_Sr_qTP2_50pct` | Sr@qTP2 填 50%，含 HSE 带隙 | 约 3 天 | **第一批**（试跑） |
| `06_SCF_DOS_Ba50_zigzag` | Ba@qHP 50%，之字链排列 | 0.5–1 天 | **第一批**（重算） |
| `07_SCF_DOS_Ba50_double_rows` | Ba@qHP 50%，双排排列 | 0.5–1 天 | **第一批**（重算） |
| `08_DPT_Ba50_qHP` | Ba@qHP 50% 的形变势，9 个应变点 | 约 2 天 | **第一批** |
| `10`–`16`、`18` | Ca、Sr@qTP2 和 Ca、Ba@qHP 的其余 25%、50%、75% | 各 1–3 天 | 第二批：17 和 09 试跑正常以后 |

用时按以前相近计算外推，只供排队参考。

## 怎么算

**1. 上传到集群，放进一个新文件夹并解压**（不要覆盖以前的任务文件夹，06、07 的旧输出要保留）

```bash
unzip C60_next_tasks_2026-12-26.zip && cd C60_next_tasks_2026-12-26
```

没有 `unzip` 时用 `python3 -m zipfile -e C60_next_tasks_2026-12-26.zip .`

**2. 生成 POTCAR 并检查输入**（换成算 01–05 时用的同一套 PBE 赝势库）

```bash
POTDIR=/你的路径/potpaw_PBE bash 1_prepare.sh
```

13 个任务都显示"可以提交"再继续。

**3. 交第一批**

```bash
bash 2_submit.sh 17 09 06 07 08
```

**4. 作业开始运行 1–2 小时后检查试跑**

```bash
grep -c "F=" 17_*/1_relax/OSZICAR 09_*/1_relax/OSZICAR
```

两行末尾的数字都是 1 或更大，就交第二批：

```bash
bash 2_submit.sh 10 11 12 13 14 15 16 18
```

如果有一个是 0，或提示文件不存在，先等；作业已经停了还是这样，就不要交第二批，把结果发回来。

**5. 随时查看进度**

```bash
bash 3_check.sh
```

**6. 打包结果**（算完几个先传几个，不用等全部）

```bash
bash 4_collect.sh
```

把 `results/` 里的文件全部传回来，不含 POTCAR。

## 出问题时

| 现象 | 处理 |
|---|---|
| 作业超时或中断 | 再提交一次同一个任务；完成的步骤会跳过 |
| `.out` 里写 `electronic steps diverge` 或 `stop, send the results` | 停下，不要反复提交，打包发回来 |
| 弛豫中途报 `EDWAV`（09–18） | 不用管，脚本会自动重启，最多 4 次 |
| `vasp.log` 里有 `llc_id >= 0` | 节点的 MPI 故障。看 `.out` 里的节点名，加到 `run.slurm` 的 `--exclude` 后重新提交 |
| 内存不足（OOM） | 把 `run.slurm` 的 `--mem` 调大，或节点数加倍 |

ENCUT、k 网格、`IVDW`、EDIFF、SIGMA、`LDIPOL`、`IDIPOL` 不要改，否则不能与旧数据比较。`KPAR`、`NCORE`、分区和 VASP 路径可以改。
