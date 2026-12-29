# 数据总表

全部结果汇总在这里。先打开 **[`C60_data.xlsx`](C60_data.xlsx)**（16 个工作表，中文表头带单位）。每个 CSV 与同号的工作表内容相同，可直接导入 Origin。

| 表 | 内容 |
|---|---|
| [`01_binding_energies.csv`](01_binding_energies.csv) | 30 种金属的结合能：孤立 C60、qHP、qTP2，含去掉色散（D3）的结果 |
| [`02_structures.csv`](02_structures.csv) | 125 个结构优化：能量、晶格、金属位置、最短键长、磁矩 |
| [`03_networks.csv`](03_networks.csv) | **每个网络结构一行，共 37 个**：稳定性、每一步算没算、带隙、功率因子、振动、待算任务 |
| [`04_band_gaps.csv`](04_band_gaps.csv) | PBE 和 HSE06 带隙，带边位置 |
| [`05_Ba50_arrangements.csv`](05_Ba50_arrangements.csv) | Ba@qHP 填一半时三种排列的能量和带隙（初步值） |
| [`06_deformation_potentials.csv`](06_deformation_potentials.csv) | 形变势、弹性模量、有效质量 |
| [`07_transport.csv`](07_transport.csv) | 功率因子和 ZT：两种弛豫时间，300、500、700 K |
| [`08_lattice_heat_conduction.csv`](08_lattice_heat_conduction.csv) | 空 qHP 的晶格热导，文献值 |
| [`09_metal_vibrations.csv`](09_metal_vibrations.csv) | 金属原子的振动频率 |
| [`10_empty_network_bands.csv`](10_empty_network_bands.csv) | 空网络的能带能否预测填充后的能带 |
| [`11_empty_network_linking.csv`](11_empty_network_linking.csv) | 空网络的能带能否预测金属偏爱哪种网络 |
| [`12_empty_network_couplings.csv`](12_empty_network_couplings.csv) | 空网络的能带能否预测形变势 |
| [`13_pending_tasks.csv`](13_pending_tasks.csv) | 还没有结果的 36 个任务 |
| [`14_cage_weights.csv`](14_cage_weights.csv) | 带边态在哪个笼上：Ca、Ba@qHP 50% 和 Na@qHP 100% 的 PROCAR 权重（含金属笼、空笼、金属原子） |
| [`15_metallic_networks.csv`](15_metallic_networks.csv) | 没有带隙的网络（Na、Cs@qHP）按自己的电子数的功率因子 |

- 每一列的含义：[`COLUMNS.md`](COLUMNS.md)。
- 每个结构、每一步的原始文件夹：[`../materials/README.md`](../materials/README.md)。
- 每个 VASP 计算一行的索引：[`../calculations/CALCULATION_INDEX.csv`](../calculations/CALCULATION_INDEX.csv)（Excel 的第 16 个工作表）。
- 元素的实验值（内聚能、电离能）和出处：[`sources/elements_experiment.csv`](sources/elements_experiment.csv)。

## 用之前先看

- **填充率是结构变量**：几个笼里填了金属。它不是掺杂量；载流子浓度是另一个变量，每个结构各取自己的最佳值。
- **带隙用 HSE06。** PBE 带隙很小，且随 k 点变化（Ba@qHP：0.001–0.030 eV），只用于输运的插值。
- **功率因子有两套弛豫时间，排名不同。** 固定 10 fs 只反映能带；形变势理论（DPT）只含声学声子，是上限。引用时必须写明是哪一套。
- **ZT 是假设值。** 晶格热导没有算过，表里只说明 κL 等于 1–100 W m⁻¹ K⁻¹ 时 ZT 是多少。
- **带边权重（14 表）是所分类原子的投影份额**：把每个带在笼 1、笼 2/空笼、金属原子上的投影相加后归一化（每带投影和约 0.51–0.54），不是占总波函数，也不是 Bader 电荷。Ca、Ba 填一半时带边 87–94% 在含金属的笼上，空笼 6–11%，金属原子 0–3%；Na 填满时两笼 47/53、54/46，金属 0%。
- **qHP 估计值（01 表最后几列）不是结果，** 只用来判断哪种金属要补算 qHP。
- 空白 = 没有算或不适用；算没算看 03 表的“步骤”几列。

## 曲线和原始数据在哪

| 数据 | 位置 |
|---|---|
| 图上的曲线（能带、功率因子随浓度的变化等） | `../figures/paper/data/`、`../figures/paper/si/data/`、`../figures/report/data/` |
| 每个计算的输入和输出 | `../calculations/<轮次>/calculations/`，查找方法见 [`../calculations/README.md`](../calculations/README.md) |
| 大文件（OUTCAR、vasprun.xml） | GitHub Releases：`round3b-2026-12-04`、`round5-2026-12-18`、`round7-2026-12-25` |

## 更新

有新结果后运行（约 3 秒，需要 Python、numpy、openpyxl）：

```bash
python3 data/make_tables.py
```

脚本直接读取 VASP 输出，并与各轮已有的汇总表逐项核对（目前 690 项，全部一致）；有出入时会列出来并报错。表格不要手改。`bash report/update.sh` 会依次更新索引、总表、图和报告。
