# 报告

| 报告 | PDF | HTML | 内容 |
|---|---|---|---|
| **总报告** | [`project_report.pdf`](project_report.pdf) | [`project_report.html`](project_report.html) | 全部计算的结论和把握、图、表、引用时的注意事项、还缺什么 |
| 论文主线报告 | [`paper_report.pdf`](paper_report.pdf) | [`paper_report.html`](paper_report.html) | *J. Phys. Chem. Lett.* 版的主线、题目、摘要、每张图的说明、投稿规范。文章暂停，留作以后用 |

- GitHub 网页上可以直接看 PDF。HTML 要先下载，再用浏览器打开。两者内容相同。
- 报告里的数字由脚本从 [`../data/`](../data/README.md) 的总表读取，图来自 [`../figures/`](../figures/README.md)。报告文件不要手改。
- 每一轮计算自己的报告在 `../calculations/<轮次>/report/`，写于当时，有些结论后来已更正；以总报告为准。

## 更新

新的计算放进 `../calculations/` 并做完后处理（功率因子、形变势等，见 [`../calculations/README.md`](../calculations/README.md)）以后，运行一条命令，重新生成索引、数据总表、材料总览（`../materials/`）、图、两份报告和 PDF：

```bash
bash report/update.sh
```

需要 Python 3（numpy、scipy、matplotlib、Pillow、openpyxl）和 Chrome 或 Chromium。文字里的结论不会自动改，要在 `make_report.py`、`make_paper_report.py` 里改；`page.py` 是两份报告共用的排版。
