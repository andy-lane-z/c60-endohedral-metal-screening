# C60 网络：任务 19–22（Sr@qHP 50%，Na@qHP 自旋）

> **已被 [`../stability_and_L1/`](../stability_and_L1/README.md) 取代，只作记录。** 下面的提交说明已过时。

**这个包只有任务 19–22，和上一个包（06–18）没有重复**，可以同时算。**一个文件夹 = 提交一次作业**，每个作业 2 节点 × 32 核。

| 文件夹 | 算什么 | 预计用时 |
|---|---|---|
| `19_fill_Sr_qHP_50pct` | **计算 1**：Sr@qHP 填 50%。弛豫 → SCF → 能带 → 密网格 → HSE06 带隙 | 2–2.5 天 |
| `20_spin_Na_qHP_antiparallel` | **计算 2**：Na@qHP，两个笼自旋相反。PBE，再 HSE06 | 1–2 天 |
| `21_spin_Na_qHP_nonmagnetic` | 计算 2 的参考：没有磁矩的状态，HSE06 | 约 1 天 |
| `22_spin_Na_qHP_parallel` | 计算 2 的对照：两个笼自旋相同，HSE06 | 1–1.5 天 |

用时按以前相近计算外推，只供排队参考。

**计算 1 回答：** Sr 填 50% 有没有带隙。*J. Phys. Chem. C* 2026, 130, 7900 说是金属（SIESTA，单 ζ 基组）。这里的填法与他们相同，设置与我们的 Ca、Ba 50% 完全相同。

**计算 2 回答：** Na@qHP 是不是 Mott 型绝缘体。它每个笼得到一个电子，PBE 给出金属；要看 HSE06 里电子会不会一笼一个地固定下来。

## 怎么算

**1. 上传到集群，解压**

```bash
unzip C60_tasks_19-22_Sr50_Na_spin.zip && cd C60_tasks_19-22_Sr50_Na_spin
```

没有 `unzip` 时用 `python3 -m zipfile -e C60_tasks_19-22_Sr50_Na_spin.zip .`

**2. 生成 POTCAR 并检查输入**（换成以前用的同一套 PBE 赝势库）

```bash
POTDIR=/你的路径/potpaw_PBE bash 1_prepare.sh
```

4 个任务都显示"可以提交"再继续。

**3. 提交**

```bash
bash 2_submit.sh all
```

排队名额不够就先交 19 和 20：`bash 2_submit.sh 19 20`，以后再交 `21 22`。

**4. 随时查看进度和结果**

```bash
bash 3_check.sh
```

每个算完的步骤会打印一行：能量、带隙、每个笼的自旋矩。

**5. 打包结果**（算完一个就可以先传一个）

```bash
bash 4_collect.sh
```

把 `results/` 里的文件全部传回来，不含 POTCAR。

**6. 顺手做：旧能带计算的 PROCAR**（不用重算，每个文件夹不到 1 分钟）

PROCAR 每个有几百 MB，不用传。把下面的路径换成集群上的旧文件夹：

```bash
python3 cage_weights.py /旧路径/2_bands_Ca_qHP_50pct /旧路径/bands_50pct/Ba_qHP_50pct /旧路径/Na_qHP/2_bands
```

它在 `results/` 里写出小表 `cage_weights__*.csv`，和第 5 步的文件一起传回来，用来证明电子在哪个笼里。提示"没有处理"的就跳过，不用补算。

## 结果怎么看

**计算 1：** 看 19 的 `5_hse_gap` 一行。有带隙，就说明 Sr 与 Ca、Ba 一样。Ca 是 0.51 eV，Ba 是 0.38 eV。

**计算 2：** 比较 20 的 `3_hse`、21 的 `2_hse`、22 的 `2_hse`。能量是每个晶胞（两个笼）的。

| 看到什么 | 说明什么 |
|---|---|
| 20 的两个笼自旋矩约 +0.5 和 −0.5，有带隙，能量比 21 低 10 meV 以上 | HSE06 里是绝缘体，每个笼固定一个电子 |
| 第一行成立，而且 22 也有带隙 | 带隙不靠自旋相反的排列，属于 Mott 型 |
| 第一行成立，但 22 没有带隙 | 带隙来自自旋排列，不能叫 Mott 型 |
| 20 的自旋矩变成 0，或能量比 21 高 10 meV 以上 | HSE06 里也是金属，论文保持现在的说法 |
| 20 有自旋矩，但能量与 21 相差不到 10 meV | 分不出高低，要加密 k 网格再算 |

- 自旋矩 0.5 就是一个电子：VASP 只统计原子球内的部分。孤立 Na@C60 的总磁矩是 1 μB，表里合计也只有 0.52。
- 不要用 `grep` 出来的能级差当带隙。网格较粗时，金属也会有能级差；`3_check.sh` 已经处理了这一点。

## 出问题时

| 现象 | 处理 |
|---|---|
| 作业超时或中断 | 再提交一次同一个任务；完成的步骤会跳过 |
| `.out` 里写 `submit this task again` | 照做。连续两次都这样，多半是节点故障：看 `.out` 开头的节点名，加到 `run.slurm` 的 `--exclude` 后再提交 |
| `.out` 里写 `second try` | 不用管，脚本自动换了另一种算法 |
| `.out` 里写 `stop, send the results` | 停下，不要反复提交，打包发回来 |
| 内存不足（OOM） | 把 `run.slurm` 的 `--mem` 调大，或节点数加倍，再提交 |

ENCUT、k 网格、`IVDW`、EDIFF、SIGMA、`LDIPOL`、`IDIPOL`、`MAGMOM`、`NBANDS` 不要改，否则结果不能比较。`KPAR`、`NCORE`、分区和 VASP 路径可以改。
