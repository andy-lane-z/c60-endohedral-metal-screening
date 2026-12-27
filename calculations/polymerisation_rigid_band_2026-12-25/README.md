# 金属为什么更偏爱 qHP

没有新的 VASP 计算。把每笼 1 个或 2 个电子填进**不填金属的**网络的空能带（以真空能级为零点），比较 qHP 和 qTP2 的能量差。

    python3 calculations/polymerisation_rigid_band_2026-12-25/scripts/rigid_band.py

| 每笼的电子数 | 空能带预测 qHP − qTP2（eV/笼） | DFT |
|---|---|---|
| 1 | −0.16 | Li −0.28、Na −0.22、K −0.16、Rb −0.15、Cs −0.14 |
| 2 | −0.50 | Ca −0.78、Sr −0.71、Ba −0.61；Be、Mg 不交出电子，约为 0 |
| 3 | −0.92 | 还没有（Sc、Y，任务 39–41） |
| 4 | −1.46 | 还没有 |

- 原因：qHP 有几条又低又窄的空带，qTP2 只有一条较宽的。
- 数据：`data/rigid_band.csv`，与总表 [`../../data/11_empty_network_linking.csv`](../../data/11_empty_network_linking.csv) 相同（列名里的 qTP 指 qTP2）。

## 哪些金属还要补算 qHP（`data/open_networks.csv`）

17 种金属没有 qHP 的结合能。先估计再决定要不要算；**估计值不是结果，只回答“要不要算”。**

| 金属 | 怎么估计 | qHP 估计值 (eV) | 要不要算 |
|---|---|---|---|
| **Y** | 孤立笼的结果，加上 qTP2 的影响（用 Sc 的），再减去 qHP 比 qTP2 多给的能量（上表，乘以 1.0–1.55） | −0.6 到 −0.1 | **要（任务 39）** |
| **Sc** | qTP2 的结果，减去 qHP 多给的能量 | −0.3 到 +0.2 | **要（任务 41）** |
| Ti、Zr | 同 Sc、Y | +0.4 到 +1.3 | 不用 |
| Cd | 孤立笼的结果，加上网络对 d 金属的最大影响（Cr，−0.53） | +0.3 到 +0.8 | 不用 |
| 其余 12 种 | 同 Cd | 都高于 +2.0 | 不用 |

1.0–1.55 的来历：Ca、Sr、Ba 的 DFT 差值是空能带预测的 1.55、1.41、1.21 倍。Y@qTP2（任务 40）没有算过，一起补上，好与 Sc 比较。

- 后来的完整分析见 [`../empty_band_prediction_2026-12-26/`](../empty_band_prediction_2026-12-26/README.md)。
