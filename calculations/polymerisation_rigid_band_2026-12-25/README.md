# 金属为什么更偏爱 qHP

没有新的 VASP 计算。把每笼 1 个或 2 个电子填进**不填金属的**网络的空能带（以真空能级为零点），比较 qHP 和 qTP2 的能量差。

    python3 calculations/polymerisation_rigid_band_2026-12-25/scripts/rigid_band.py

| 每笼的电子数 | 空能带预测 qHP − qTP2（eV/笼） | DFT |
|---|---|---|
| 1 | −0.16 | Li −0.28、Na −0.22、K −0.16、Rb −0.15、Cs −0.14 |
| 2 | −0.50 | Ca −0.78、Sr −0.71、Ba −0.61；Be、Mg 不交出电子，约为 0 |

- 原因：qHP 有几条又低又窄的空带，qTP2 只有一条较宽的。
- 数据：`data/rigid_band.csv`，与总表 [`../../data/11_empty_network_linking.csv`](../../data/11_empty_network_linking.csv) 相同（列名里的 qTP 指 qTP2）。
- 后来的完整分析见 [`../empty_band_prediction_2026-12-26/`](../empty_band_prediction_2026-12-26/README.md)。
