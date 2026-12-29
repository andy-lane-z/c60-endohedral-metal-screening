# 以后再算的 5 个检查

它们回答别的问题，不影响稳定性和 L1 的比较，所以没有放进[现在的任务包](../stability_and_L1/README.md)。

| 文件夹 | 用来回答什么 |
|---|---|
| `06_Ba_qHP_50pct_zigzag`、`07_Ba_qHP_50pct_double_rows` | Ba@qHP 填一半时，换一种排列，带隙变不变 |
| `20`–`22_Na_qHP_spin_*` | Na@qHP 每个笼固定一个电子时是不是绝缘体（HSE06；两个笼自旋相反、没有磁矩、自旋相同） |

要算的时候，把文件夹复制到 `stability_and_L1/`，用那里的脚本准备和提交，例如 `bash 2_submit.sh 06 07`。06、07 是超过 200 个原子的大晶胞，要等包里的大晶胞证明新做法可行，输入也已换成单节点（[原因](../../calculations/round10_2026-12-29/report/task17_random_errors_2026-12-29.md)）。

由 [`../stability_and_L1/make_inputs.py`](../stability_and_L1/make_inputs.py) 生成，不要手改。
