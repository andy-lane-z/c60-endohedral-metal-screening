# Round 7 results, 2026-12-25: transport stage 4 and electronic screening

> **更正（2026-12-25，见 `docs/PROJECT_HISTORY.md` 第 5 节第 14 条）：** B 组的初步带隙和排列能可以从 1_relax 的 OUTCAR 提取；续算不要再用 `ALGO = All`；T1/T2/T3 的失败原因是 node909 上的 Intel MPI 断言（`llc_id >= 0`），不是 VASP；A 组 PF 已算，见 `calculations/transport_screening_2026-12-25/`。Ba@qTP2 的剪刀值应为 0.225 eV（同一批 k 点）。

This folder contains the reviewed package C60_review_20261225_141854_001762 (47 MB zip,
660 MB extracted): two batches of calculations.

1. **Transport stage 4** (5 VASP jobs): the Ca full-fill qHP y+1.0% ADP static point, the
   Ca 50% band path, and three single-point SCF diagnostics of Ba 75%. Report:
   **report/transport_stage4_2026-12-25.md**.
2. **Electronic screening** (18 VASP jobs): A group = full-filling Ca/Sr/Ba@qTP2 (PBE,
   bands, dense DOS, HSE06); B group = two alternative Ba 50% arrangements in qHP (2x1
   zigzag, 1x2 double rows). Report: **report/electronic_screening_2026-12-25.md**.

## Key results

- **Ca y+1.0% static succeeded** (job 30526395): normal end, EDIFF, 0 warnings,
  E0 = -1078.61399496 eV, gap 0.067322 eV. The 18-point full-fill Ca/Ba ADP strain set is
  now complete.
- **Ca 50% band path succeeded** (job 30526396): Gamma-X-U-Y-Gamma, 160 k, PBE gap
  **0.195009 eV** (direct 0.201269), VBM at k = 0.2949, CBM at Y. This agrees with dense
  0.195170 eV and static 0.195524 eV to 0.16 meV. Both 50% qHP paths (Ca, Ba) are now
  available.
- **ADP updated** with the delivered updated script and the core reference, 5 points per
  direction:
  - Ca x: C2D 183.30 N/m; E1(e) -0.599 (R2 0.999), E1(h) -0.630 eV (R2 0.964);
    mu(300 K) e 2.05e4, h 1.80e3 cm2/Vs.
  - Ca y: C2D 148.20 N/m; E1(e) **+1.543** (R2 0.998), E1(h) **-0.636** eV (R2 0.937);
    mu(300 K) e 3.05e3, h 9.00e3 cm2/Vs. (Historical 4-point: +1.574 / -0.746.)
  - Ba x: C2D 192.94 N/m; E1(e) -0.463 (R2 0.974), E1(h) -0.267 eV (R2 0.932).
  - Ba y: C2D 147.88 N/m; E1(e) -0.402 (R2 0.773), E1(h) -0.288 eV (R2 0.405) - **not
    usable**.
  - The core reference is clearly better than the vacuum maximum for Ba x (R2 0.97 vs
    0.45); the vacuum levels differ by 24 meV (Ba) and 84 meV (Ca) and change with strain.
  - E1 is small -> the acoustic-phonon ADP tau/mu are **upper bounds**; quote PF for
    constant tau 1e-15-1e-14 s and use ADP as an upper bound. No BoltzTraP2 + ADP
    combination has been run yet.
- **A group qTP2 (12/12 normal, EDIFF, 0 warnings):** PBE dense gaps Ca 0.1143,
  Sr 0.0088, Ba **-0.1154 eV** (metallic). **HSE06 gaps Ca 0.4619, Sr 0.3380, Ba 0.1406 eV**
  (direct 0.5852/0.4571/0.2479), all indirect (VBM Y=(0,0.5,0), CBM U=(0.5,0.5,0)).
  Scissors 0.348/0.329/0.256 eV. HSE >= 0.2 eV: **Ca and Sr pass, Ba fails**. The PF
  criterion (vs pristine qTP2) is pending. qTP2 HSE gaps are larger than qHP for Ca/Sr and
  smaller for Ba.
- **B group Ba 50% arrangements:** both stopped with **EDWAV** ("the gradient is not
  orthogonal") in the late relaxation:
  - zigzag (2x1): 24 ionic steps, Fmax 0.025249 eV/A, E0 -2152.29936786 eV;
  - double rows (1x2): 32 ionic steps, Fmax 0.031028 eV/A, E0 -2152.28617981 eV.
  No normal end, no 2_scf/3_dense_dos -> no gap and no relative energy. The intended
  Delta E = E(2_scf) - 2 x (-1076.13743338 eV) is missing; the 1_relax energies are not a
  valid ordering energy (unconverged, different k-meshes). 376 C-C bonds, Ba-Ba 8.84 A.
- **T1/T2/T3 SCF diagnostics failed at launch** (mpirun exit 255, MPI ranks SIGKILL on
  node909, no OUTCAR): no conclusion about the 25%/75% divergence; retry results pending.

## Open items

- BoltzTraP2 + scissors for Ca/Sr/Ba@qTP2 and qHP; PF screening of the A group.
- Restart B group from the last CONTCARs (smaller POTIM / ALGO=All; or 2_scf at the last
  geometry) to get the gap and ordering energy; EDWAV is an electronic/algorithmic error,
  not structural instability.
- T1/T2/T3 retry results; if none works, drop 25%/75% and use rigid-band 50%/100%.
- HSE k-mesh convergence (4x4x1 for qTP2, 4x3x1 for qHP).
- Ba ADP y fit remains poor; E1 small -> ADP as upper bound only.

## Contents

    report/transport_stage4_2026-12-25.md   stage-4 report
    report/electronic_screening_2026-12-25.md  A/B group report
    data/qTP2_full_filling.csv / .md         A group gaps, scissors, screening
    data/path_gaps.csv / .md                 Ca50/Ba50 and qTP2 paths
    data/adp_stage4_core.csv / .md           updated 5-point ADP (core reference)
    data/adp_Ca_qHP.json, adp_Ba_qHP.json / .log  recomputed ADP JSON and logs
    data/adp_ca_y_update.csv / .md           4-point vs 5-point Ca y
    data/adp_core_vs_vacmax.csv / .md        reference comparison (historical)
    data/verification.csv / .md              all 24 delivered summary rows re-checked
    data/b_group.csv / .md, b_group_fmax.csv B group results and Fmax history
    data/stage4_jobs.csv                     stage-4 job ids
    data/failure_records_stage4.json / .md   T1/T2/T3 and B group records
    data/ca_y_p1_static.json, band_path_Ca50.csv
    figures/fig1_qTP2_gaps.png
    figures/fig2_ca50_bandpath.png
    figures/fig3_ADP_stage4.png
    figures/fig4_B_group_fmax.png
    calculations/stage4/Ca_qHP_adp_strain_y_p1.0pct_static/
    calculations/stage4/Ca_qHP_50pct_bands/
    calculations/stage4/Ca_qHP_50pct_scf_aux/  (auxiliary SCF of the Ca50 path job)
    calculations/stage4/Ba_qHP_75pct_scf_tests/{T1_algo_all,T2_no_dipole,T3_sigma_0.10}/
    calculations/stage4/adp_results_history/ (historical 4-point core/vacmax files)
    calculations/stage4/scripts/ (updated adp_analysis.py, run_btp2.py, combine_btp2_adp.py,
                                  run_transport_all.sh)
    calculations/electronic/A_qTP2_{Ca,Sr,Ba}_full_filling/{1_scf,2_bands,
        3_dense_dos_boltztrap,4_hse_gap}/
    calculations/electronic/B_Ba_qHP_50pct_{2x1_zigzag_chains,1x2_double_rows}/{1_relax,2_scf,3_dense_dos}/
    audit/                                   00_README, 01_summary, prepared/submitted JSONs
    scripts/run_adp_stage4.py                rebuilds the merged strain tree and runs ADP
    scripts/analyze_round7.py                verifies and writes the data tables
    scripts/make_round7_tables.py            re-renders tables
    scripts/make_round7_figures.py           re-draws figures
    docs/README_delivery.md                  provenance and omissions

## Reproduce

    cd calculations/round7_2026-12-25
    python scripts/run_adp_stage4.py
    python scripts/analyze_round7.py
    python scripts/make_round7_tables.py
    python scripts/make_round7_figures.py

## Data policy

- Included: inputs, OUTCAR.gz/EIGENVAL.gz for the 5 stage-4 jobs and the 18 electronic
  runs, the planar-average CSV of the new Ca y static point, logs, the historical ADP
  results and delivered scripts, and the verification tables (about 7 MB).
- Not included: POTCAR (absent from the source zip), the 3 qTP2 dense vasprun.xml
  (181 MB each; 544 MB) and the DOSCAR files. The original review zip
  (C60_review_20261225_141854_001762.zip, 47 MB) is provided as a GitHub Release asset
  (round7-2026-12-25) and
  contains them; the three qTP2 dense vasprun.xml are needed for BoltzTraP2.
- The full extracted review package (660 MB) remains in the workspace as
  C60_review_20261225/.
