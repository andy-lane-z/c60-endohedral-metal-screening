# 不同填充率的对照表

每个网络结构一行（网络、金属、填了几成笼）：结合能、晶格、带隙、功率因子。没有新的 VASP 计算；还没有算的行写 `inputs ready`。

    python3 calculations/filling_series_2026-12-25/scripts/collect.py

- 填充率是结构变量，不是掺杂量。每个结构各取自己的最佳载流子浓度。
- 功率因子的范围来自两种 HSE06 修正；`_DPT` 列用形变势理论的弛豫时间，其余列固定为 10 fs。
- 论文图 3、图 S5 的数据来自 `data/filling_series.csv`。只查数字时，看总表 [`../../data/03_networks.csv`](../../data/03_networks.csv)，内容更全。
