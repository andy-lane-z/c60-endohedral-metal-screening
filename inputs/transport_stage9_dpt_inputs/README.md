# 输运第九阶段输入包：补齐 L1 的形变势（2026-12-26 生成，未运行）

L1 = BoltzTraP2 能带 + 形变势给出的弛豫时间。一个文件夹 = 一个任务 = 提交一次作业（2 节点 × 32 核）。

| 任务 | 文件夹 | 结构 | 初始结构 |
|---|---|---|---|
| 23 | `Sr_qHP/` | Sr@qHP，每个笼都填 | 第 4 轮 `transport_stage1/Sr_qHP/1_scf` |
| 24 | `Ca_qHP_50pct/` | Ca@qHP，填 50% | 第 5 轮 `filling_50pct/Ca_qHP_50pct/1_relax` |
| 25–35 | 在集群上生成 | 新算出的部分填充结构 | 任务 09–19 的结果 |

每个任务 5 个应变点：`eps_0`，x、y 方向各 ±1%。每点先 `1_relax`（固定晶胞，只弛豫原子），再 `2_static`。INCAR 与任务 08（Ba@qHP 50%）完全相同，k 网格也相同：弛豫 4×3，静态 8×6。

**为什么 5 个点就够：** 以前每个结构算 9 个点（多 ±0.5%）。把已算完的 6 个结构改用 5 个点，每个结构最好的通道不变，300 K 时它的功率因子变化不超过 6%。Ba@qHP 的空穴沿 y 变化较大，那里 9 个点也拟合不好。对比表：[`check_one_percent.csv`](../../calculations/transport_dpt_2026-12-25/data/check_one_percent.csv)。

## 使用

打包和提交见 [`../README.md`](../README.md)，说明书是 [`../task_package/README_dpt.md`](../task_package/README_dpt.md)。重新生成 23、24 的输入：

```bash
python3 inputs/transport_stage9_dpt_inputs/make_stage9.py
```

25–35 由 [`../task_package/make_dpt.py`](../task_package/make_dpt.py) 从算完的任务生成：沿用那个任务自己的设置（`ALGO`、`TIME`、网格），静态网格一定包含两个带边的 k 点。HSE06 带隙小于 0.2 eV 的跳过；没有 HSE06 的（25%、75%），PBE 没有带隙的跳过。

**为什么用 PBE 带隙判断 25%、75%：** 已算过的 8 个填 Ca、Sr、Ba 的结构里，PBE（密网格）有带隙的，HSE06 带隙都不小于 0.2 eV；PBE 没有带隙的只有 Ba@qTP2，HSE06 是 0.14 eV。

## 算完之后

```bash
python3 calculations/transport_dpt_2026-12-25/scripts/run_dpt.py --add Sr_qHP=<文件夹> Ca_qHP_50pct=<文件夹>
```
