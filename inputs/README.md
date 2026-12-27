# 提交到集群的输入

**算完的结果不在这里，在 [`../calculations/`](../calculations/README.md)。** POTCAR 不入库。

## 等计算的任务

共 17 个任务，分在两个压缩包里，没有重复，可以同时算。一个文件夹 = 一个任务 = 提交一次作业。

| 包 | 任务 | 说明 |
|---|---|---|
| `C60_next_tasks_2026-12-26` | 06–18：Ba@qHP 填一半的两种排列和应变；Ca、Ba@qHP 和 Ca、Sr@qTP2 的 25%、50%、75% | [`task_package/README_next.md`](task_package/README_next.md) |
| `C60_tasks_19-22_Sr50_Na_spin` | 19–22：Sr@qHP 填一半；Na@qHP 的三种自旋状态 | [`task_package/README_check.md`](task_package/README_check.md) |

生成压缩包：

```bash
python3 inputs/task_package/make_package.py 输出文件夹 C60_next_tasks_2026-12-26
```

```bash
python3 inputs/task_package/make_package.py 输出文件夹 C60_tasks_19-22_Sr50_Na_spin
```

包里有准备 POTCAR（`1_prepare.sh`）、提交（`2_submit.sh`）、看进度（`3_check.sh`）和打包结果（`4_collect.sh`）的脚本，按说明一步步做即可。

- **2026-12-27 状态：** 09 松弛+SCF 完成、密网格在算；08 14/18；06、07、17 在 ALGO=All 随机初值下 DAV 5 后 EDWAV（见 calculations/round9_2026-12-27/report/failure_06_07_17_2026-12-27.md）。
- **接下来：** 先交 **10–14**（qTP2；10 最稳）；**15、16、18**（qHP 25/75%）等 17 修好再交；**17、06、07** 按 round9 报告重试（复用 WAVECAR/CHGCAR、TIME=0.1 等）；19–22 随时可交。
- 06、07 上次发散，包里已换成新脚本。不要重投集群上旧文件夹里的 run.slurm。
- `cage_weights.py`：在集群上把旧的 PROCAR 算成小表，看电子在哪个笼里，不用重算。

每个任务要得到什么，见[总报告](../report/project_report.pdf)第 11 节或 [`../data/13_pending_tasks.csv`](../data/13_pending_tasks.csv)。

## 全部输入包

| 文件夹 | 内容 | 状态 | 结果在哪一轮 |
|---|---|---|---|
| `full_screen_inputs/` | 28 种金属的块体、孤立笼、qHP、qTP2 优化 | 碱金属、碱土和 3d 已算；4d 的网络没有算 | 3a、3b |
| `round3c_4d_isolated_inputs/` | 4d 金属的孤立笼 | 已算 | 4 |
| `transport_stage1_inputs/` | 7 个网络的能带、密网格、振动、HSE06 | 已算 | 4 |
| `transport_stage2_inputs/` | 填一部分笼、HSE06、空网络的应变 | 已算；25%、75% 发散，改用第七阶段的输入 | 5 |
| `transport_stage3_inputs/` | HSE06、Ba 填一半的能带、Ca 和 Ba@qHP 的应变 | 已算 | 6 |
| `transport_stage4_inputs/` | 补 Ca 的一个应变点、Ca 填一半的能带 | 已算；Ba 75% 的三个试算没有启动，不再需要 | 7 |
| `electronic_screening_inputs/` | Ca、Sr、Ba@qTP2 的能带、密网格、HSE06；Ba 填一半的两种排列 | 前者已算；后者没有完成，改由任务 06、07 算 | 7 |
| `transport_stage5_inputs/` | Ca、Sr、Ba@qTP2 的振动；Ba 填一半的两种排列 | 振动已算；**排列 06、07 因 EDWAV 暂停（见 round9 报告）** | 8 |
| `transport_stage6_dpt_inputs/` | Ca、Sr@qTP2 和 Ba@qHP 填一半的应变 | 前两个已算；**后一个 08 在算（14/18）** | 8 |
| `transport_stage7_filling_inputs/` | 填 25%、50%、75% 的结构 | **09 已开始；10–14 可先交；15/16/18 等 17 修好** | — |
| `transport_stage8_check_inputs/` | Sr@qHP 填一半；Na@qHP 的自旋状态 | **等计算（19–22）** | — |
| `task_package/` | 把等计算的任务打成压缩包的脚本和说明 | — | — |

单独使用某个文件夹时，先在要提交的目录下生成 POTCAR（`POTCAR_SPEC` 写明用哪些赝势）：

```bash
for d in $(find . -name POTCAR_SPEC -printf '%h\n'); do (cd "$d"; for p in $(cat POTCAR_SPEC); do cat $POTDIR/$p/POTCAR; done > POTCAR); done
```
