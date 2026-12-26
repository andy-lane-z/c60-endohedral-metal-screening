# 初步输运（2026-12-21，本地计算）

> **已被 [`../transport_screening_2026-12-25/`](../transport_screening_2026-12-25/README.md) 取代**（同一批 k 点上的 HSE06 修正，数值略有不同），形变势见 [`../transport_dpt_2026-12-25/`](../transport_dpt_2026-12-25/README.md)。只有 Na、Cs@qHP 的曲线还在使用。

BoltzTraP2 on the PBE dense-mesh eigenvalues from rounds 4–5 (EIGENVAL converted to GENE format with
`inputs/transport_stage4_inputs/scripts/eigenval_to_gene.py`). Conduction bands are shifted to the HSE06 gap.
Constant τ; sheet quantities use an effective thickness of 7 Å.

    python3 inputs/transport_stage4_inputs/scripts/run_btp2.py gene_<sys> --name <sys> --nelect <N> --scissor <eV> --murange 1.5 --nmu 301 --window 2.0

| 体系 | NELECT | 剪刀 (eV) |
|---|---|---|
| qHP_pristine / qTP2_pristine | 480 / 240 | 0.5695 / 0.559 |
| Ca / Sr / Ba_qHP | 500 | 0.2879 / 0.2461 / 0.2017 |
| Ca / Ba_qHP_50pct（每 2 个笼 1 个金属） | 490 | 0.3144 / 0.2825 |
| Na / Cs_qHP（金属） | 482 / 498 | 0 |

- `btp2/btp2_<sys>.csv`: all T, μ; columns as written by `run_btp2.py`. `conv_*.log` is the interpolation-factor check.
- `adp_<M>_qHP.json`: ADP fits with the C core-potential reference.
- These are preliminary values. Compare them with the cluster `transport_stage4_inputs` runs before using them in the paper.
