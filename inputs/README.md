# 提交到集群的输入

**算完的结果不在这里：** 每种材料的结果和原始文件夹见 [`../materials/README.md`](../materials/README.md)。POTCAR 不入库。

## 等计算的任务：只用 [`stability_and_L1/`](stability_and_L1/README.md)

还没算完的 26 个结构全在这一个包里，**全部都要算**：先补齐稳定性，再算 L1 电子输运。一个文件夹 = 一个结构 = 一个作业。它**取代下面所有的旧任务包**。

生成压缩包（POTCAR 在集群上由 `1_prepare.sh` 生成）。`--zip` 是完整的包，`--fix` 是只换大晶胞的补丁包，给已经在用 2026-12-27 那个包的文件夹：

```bash
python3 inputs/stability_and_L1/make_inputs.py --zip 输出文件夹 --fix 输出文件夹
```

怎么提交、怎么传回结果，按 [`stability_and_L1/README.md`](stability_and_L1/README.md) 一步步做；提交时不用选任务。每个任务缺什么，见 [`../data/13_pending_tasks.csv`](../data/13_pending_tasks.csv)。

[`later_checks/`](later_checks/README.md) 是以后再算的 5 个检查（06、07、20–22），不在包里，不影响稳定性和 L1 的比较。

**2026-12-29 状态：** 08（Ba@qHP 50% 振动和 DPT）、31（Ba@qTP2 DPT）、39（Y@qHP）、40（Y@qTP2）已算完，结果在 [round10](../calculations/round10_2026-12-29/)；17 没有算完：大晶胞在 2 个节点上会随机算错（[说明](../calculations/round10_2026-12-29/report/task17_random_errors_2026-12-29.md)），12 个大晶胞的输入已换成单节点加重复测试，先打补丁再交；14 个小晶胞照常算。

## 以前的输入，只作记录

| 文件夹 | 内容 | 状态 | 结果在哪一轮 |
|---|---|---|---|
| `full_screen_inputs/` | 28 种金属的块体、孤立笼、qHP、qTP2 优化 | 碱金属、碱土和 3d 已算；4d 的网络没有算（按估计只有 Y、Sc 需要（Y 已算：qHP 留得住、qTP2 留不住；Sc 见任务 41）） | 3a、3b |
| `round3c_4d_isolated_inputs/` | 4d 金属的孤立笼 | 已算 | 4 |
| `transport_stage1_inputs/` | 7 个网络的能带、密网格、振动、HSE06 | 已算 | 4 |
| `transport_stage2_inputs/` | 填一部分笼、HSE06、空网络的应变 | 已算；25%、75% 没有算成，改用新包 | 5 |
| `transport_stage3_inputs/` | HSE06、Ba 填一半的能带、Ca 和 Ba@qHP 的应变 | 已算 | 6 |
| `transport_stage4_inputs/` | 补 Ca 的一个应变点、Ca 填一半的能带 | 已算；Ba 75% 的三个试算没有启动，不再需要 | 7 |
| `electronic_screening_inputs/` | Ca、Sr、Ba@qTP2 的能带、密网格、HSE06；Ba 填一半的两种排列 | 前者已算；后者没有算成，改用 `later_checks/` 的 06、07 | 7 |
| `transport_stage5_inputs/` | Ca、Sr、Ba@qTP2 的振动；Ba 填一半的两种排列 | 振动已算；后者没有算成，改用 `later_checks/` 的 06、07 | 8、9 |
| `transport_stage6_dpt_inputs/` | Ca、Sr@qTP2 和 Ba@qHP 填一半的应变 | 前两个已算；后一个改用新包的 08（接着旧结果算） | 8 |
| `transport_stage7_filling_inputs/` | 填 25%、50%、75% 的结构（09–18） | 改用新包（09 接着旧结果算） | — |
| `transport_stage8_check_inputs/` | Sr@qHP 填一半；Na@qHP 的自旋状态（19–22） | 前者改用新包；后者改用 `later_checks/` | — |
| `task_package/` | 旧任务包的脚本和说明 | 改用新包；`cage_weights.py` 仍可用来分析 PROCAR | — |

单独使用某个文件夹时，先在要提交的目录下生成 POTCAR（`POTCAR_SPEC` 写明用哪些赝势）：

```bash
for d in $(find . -name POTCAR_SPEC -printf '%h\n'); do (cd "$d"; for p in $(cat POTCAR_SPEC); do cat $POTDIR/$p/POTCAR; done > POTCAR); done
```
