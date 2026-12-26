# 图

| 文件夹 | 内容 | 脚本 |
|---|---|---|
| [`paper/`](paper/README.md) | 5 张正文图、8 张 SI 图（`paper/si/`）、TOC 草图、每个小图单独一张（`paper/panels/`）、VESTA 结构文件（`paper/vesta/`）、英文图注 | `make_paper_figures.py`、`make_si_figures.py`、`vesta_structures.py` |
| `report/` | 总报告另加的 3 张图：金属的位置（R1）、态密度（R2）、应变拟合（R3） | `make_report_figures.py` |
| `data/` | 早期小图的数据，其中的结合能和文献热导仍在使用 | `make_figures.py` |
| [`old_style/`](old_style/README.md) | 早期的图，已不再使用 | `make_figures.py` |

- 总报告的 16 张图都来自 `paper/` 和 `report/`，图下写有文件名。
- 每张图都有矢量 PDF 和 600 dpi PNG，宽 7 英寸；画出的全部数字在旁边的 `data/` 里（CSV，可导入 Origin）。
- 现在的图共用一套样式 `paper_style.py`：Ca 橙色、Sr 蓝色、Ba 紫红色、碱金属绿色、空网络灰色；斜线表示还没有算。
- 结构图由 VESTA 画出，双击 `paper/vesta/` 里的 `.vesta` 文件即可旋转、改色。

有新数据后，运行 `bash report/update.sh`，图和报告一起更新。晶格热导算出来以后，加到 `data/kappa_L_300K.csv`，图里的斜线就换成数据。
