# Round 7b results, 2026-12-25: electronic screening of Ca/Sr/Ba@qTP2 and the Ba 50% arrangements

> **更正（2026-12-25，见 `docs/PROJECT_HISTORY.md` 第 5 节第 14 条）：** B 组的初步带隙和排列能可以从 1_relax 的 OUTCAR 提取；续算不要再用 `ALGO = All`；T1/T2/T3 的失败原因是 node909 上的 Intel MPI 断言（`llc_id >= 0`），不是 VASP；A 组 PF 已算，见 `calculations/transport_screening_2026-12-25/`。Ba@qTP2 的剪刀值应为 0.225 eV（同一批 k 点）。

**A group: full-filling Ca, Sr and Ba in qTP2 (PBE, bands, dense DOS, HSE06); B group: two alternative Ba 50% arrangements in qHP (incomplete, EDWAV)**

Version 1.0 — 25 December 2026

Related material: the transport stage-4 report from the same delivery in
[transport_stage4_2026-12-25.md](transport_stage4_2026-12-25.md); the round-6 report in
../round6_2026-12-21/report/filling_stage3_2026-12-21.md; the qHP HSE gaps in
../round5_2026-12-18/report/transport_stage2_2026-12-18.md.

---

## 0. Summary

The electronic-screening batch contains five folders and 18 VASP calculations:

- **A group** (12 runs, all valid): full-filling Ca@qTP2, Sr@qTP2 and Ba@qTP2 (60 C + 1 M,
  structures from the round-3a relaxed qTP2 CONTCARs), each with 1_scf, 2_bands
  (Gamma-X-U-Y-Gamma), 3_dense_dos_boltztrap (16x16x1, vasprun.xml kept) and 4_hse_gap
  (4x4x1 HSE06+D3).
- **B group** (6 runs, none complete): Ba 50% in qHP in two alternative arrangements,
  2x1 zigzag chains and 1x2 double rows (242 atoms each), with 1_relax, 2_scf, 3_dense_dos.

**Key results:**

1. **A group: all 12 runs ended normally with EDIFF reached and 0 warnings.** The PBE dense
   gaps are Ca 0.1143 eV, Sr 0.0088 eV and Ba **-0.1154 eV** (band overlap: Ba@qTP2 is
   metallic at PBE). The HSE06 gaps open to **Ca 0.4619 eV, Sr 0.3380 eV, Ba 0.1406 eV**
   (direct 0.5852 / 0.4571 / 0.2479 eV). All three HSE gaps are indirect, VBM at
   Y=(0, 0.5, 0) and CBM at U=(0.5, 0.5, 0).
2. **Screening against the 0.2 eV HSE criterion:** Ca (0.462) and Sr (0.338) pass;
   **Ba (0.141) does not**. The HSE gaps of qTP2 are larger than qHP for Ca (0.462 vs 0.327)
   and Sr (0.338 vs 0.247), but smaller for Ba (0.141 vs 0.203). The BoltzTraP2 power-factor
   step has not been run yet, so the second half of the screening (PF vs pristine qTP2) is
   still open.
3. **B group: both relaxations stopped with EDWAV** ("the gradient is not orthogonal",
   internal error in rot.F:805) in the late relaxation:
   - zigzag (2x1): 24 ionic steps completed, Fmax = 0.025249 eV/A, E0 = -2152.29936786 eV;
   - double rows (1x2): 32 ionic steps completed, Fmax = 0.031028 eV/A,
     E0 = -2152.28617981 eV.
   Neither reached the 0.02 eV/A criterion nor a normal end. 2_scf and 3_dense_dos were not run.
   Therefore there is no gap, no relative energy and no ordering conclusion for the two
   arrangements.
4. **The intended relative energy cannot be computed yet.** It would be
   E(2_scf, supercell) - 2 x (-1076.13743338 eV), but 2_scf is missing for both. The 1_relax
   energies are not a substitute: they are not converged and use different k-meshes
   (2x3x1 vs 4x2x1).
5. **Verification:** the delivered 01_summary.csv has 23 steps (14 pass, 9 review) plus the
   Ca-path SCF row. We recomputed the gap for all 14 rows that have an EIGENVAL and matched
   the delivered values to < 2e-5 eV; all 14 have normal end + EDIFF + 0 warnings. The 9
   review rows (T1/T2/T3, B group) have no OUTCAR and no gap.

---

## 1. A group: full-filling Ca, Sr, Ba in qTP2

Structures: 60 C + 1 M per cell, cell a/b = 9.054/9.075 (Ca), 9.060/9.082 (Sr),
9.066/9.089 A (Ba), c = 25.0 A; 94 C-C bonds, 16 four-coordinated carbons, longest bond
1.602-1.604 A; the metal is inside and at the same position as in round 3a:
Ca 1.227 A off-centre / M-C 2.422 A; Sr 0.970 / 2.644 A; Ba 0.681 / 2.903 A. The runs are
static (the qTP2 structures were relaxed in round 3a), ISPIN = 1, PBE+D3, dipole correction.

| System | PBE 1_scf (eV) | PBE 2_bands (eV) | PBE dense (eV) | HSE gap (eV) | HSE direct (eV) | VBM k | CBM k | HSE E_F (eV) | scissor (eV) | HSE >= 0.2 eV | CGA |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Ca@qTP2 | 0.1142 | 0.1143 | 0.1143 | 0.4619 | 0.5852 | [0.0, 0.5, 0.0] | [0.5, 0.5, 0.0] | -1.6006 | 0.348 | yes | 21 |
| Sr@qTP2 | 0.0088 | 0.0088 | 0.0088 | 0.3380 | 0.4571 | [0.0, 0.5, 0.0] | [0.5, 0.5, 0.0] | -1.5885 | 0.329 | yes | 21 |
| Ba@qTP2 | -0.1154 | -0.1221 | -0.1154 | 0.1406 | 0.2479 | [0.0, 0.5, 0.0] | [0.5, 0.5, 0.0] | -1.5946 | 0.256 | **no** | 19 |

*Table 1. A group: PBE gaps from 1_scf (8x8x1, 34 k), 2_bands (Gamma-X-U-Y-Gamma, 160 k) and
3_dense (16x16x1, 130 k), HSE06 gap and direct gap (4x4x1, 10 k, 160 bands), HSE E_F, the
scissor (HSE-PBE dense), the 0.2 eV screening flag and the number of CGA iterations. All runs
normal end + EDIFF + 0 warnings.*

![Figure 1](../figures/fig1_qTP2_gaps.png)

*Figure 1. Left: PBE (dense) and HSE06 gaps of full-filling Ca/Sr/Ba@qTP2, with the 0.2 eV
screening line. Right: HSE06 gaps of the full-filling M@qHP and M@qTP2 systems.*

### 1.1 PBE bands and dense DOS

- **Ca@qTP2:** gap 0.1143 eV (indirect Y -> U; direct 0.2136 eV), E_F -1.7001 (1_scf),
  -1.7509 (dense); VBM at Y=(0, 0.5, 0), CBM at U=(0.5, 0.5, 0). Narrow-gap semiconductor.
- **Sr@qTP2:** gap 0.0088 eV (indirect Y -> U; direct 0.1044 eV). Nearly zero-gap.
- **Ba@qTP2:** gap **-0.1154 eV** (indirect; direct 0.0361 in 1_scf, 0.0051 in 2_bands,
  0.0290 in dense); VBM at Y, CBM at about (0.5, 0.375, 0) in the dense mesh and
  (0.5, 0.3974, 0) on the path. Ba@qTP2 is **metallic at PBE**, with a small direct
  separation (0.005-0.036 eV) along the path and a band overlap across Y.

### 1.2 HSE06 gaps

- **Ca@qTP2: 0.461939 eV** (direct 0.585215 eV), VBM Y, CBM U, E_F -1.6006 eV, E0
  -619.7563 eV, CGA 21 cycles.
- **Sr@qTP2: 0.337985 eV** (direct 0.457090 eV), VBM Y, CBM U, E_F -1.5885 eV, E0
  -620.0111 eV, CGA 21 cycles.
- **Ba@qTP2: 0.140600 eV** (direct 0.247859 eV), VBM Y, CBM U, E_F -1.5946 eV, E0
  -620.8314 eV, CGA 19 cycles.

All three HSE runs converged (EDIFF 1e-6, normal end, 0 warnings); E_F lies in the gap.
Compared with qHP full filling (round 5, same 4x3x1 mesh): Ca 0.3275 -> 0.4619, Sr 0.2471 ->
0.3380, Ba 0.2026 -> 0.1406 eV. The qTP2 values are larger for Ca/Sr and smaller for Ba; the
two sets use different k-meshes (4x3x1 for qHP, 4x4x1 for qTP2) and different band-edge
characters (qHP 100% direct at Gamma; qTP2 indirect Y -> U), so the comparison is a
checkpoint, not a converged statement.

### 1.3 Screening status

The screening criterion in the electronic README is: HSE gap >= 0.2 eV **and** the BoltzTraP2
power factor (HSE scissors, tau = 1e-14 s, same rigid-band setting) >= pristine qTP2.
- Gap criterion: **Ca and Sr pass; Ba fails** (0.141 < 0.2 eV). Ca/Sr go to the PF step;
  Ba@qTP2 should be treated as a near-zero-gap system for thermoelectric purposes.
- PF criterion: **not yet evaluated**; no BoltzTraP2 output is in this package. The three
  dense vasprun.xml files (181 MB each) are retained for that step, and the scissors are
  0.348 (Ca), 0.329 (Sr), 0.256 (Ba) eV.

---

## 2. B group: Ba 50% alternative arrangements

The two arrangements are the remaining distinct ways to place two Ba in the 2x1 / 1x2
supercells of the 50% qHP cell (the ordered straight-chain arrangement is the round-5
primitive cell). Both use 240 C + 2 Ba (242 atoms), 376 C-C bonds (2 x 188), longest bond
1.623 A, and the same local Ba environment as the full filling (Ba off-centre 0.73 A).

| System | job | ionic steps | Fmax (eV/A) | E0 (eV) | normal end | EDWAV | 2_scf | 3_dense_dos | n_CC | Ba-Ba (A) |
|---|---|---|---|---|---|---|---|---|---|---|
| zigzag (2x1) | 30545604 | 24 | 0.025249 | -2152.29937 | False | True | False | False | 376 | 8.840 |
| double (1x2) | 30545603 | 32 | 0.031028 | -2152.28618 | False | True | False | False | 376 | 8.846 |

*Table 2. B group: both relaxations ended with EDWAV; no 2_scf/3_dense_dos was run, so no gap and
no relative energy are available.*

![Figure 4](../figures/fig4_B_group_fmax.png)

*Figure 4. Fmax history of the two B-group relaxations (log scale). The convergence threshold
is 0.02 eV/A; both runs stopped with EDWAV before reaching it.*

### 2.1 What happened

- **zigzag (2x1):** 24 ionic steps completed; the 25th ionic step aborted with
  "EDWAV: internal error, the gradient is not orthogonal (rot.F:805)"; Fmax 0.025249 eV/A,
  E0 -2152.29936786 eV. The Fmax had decreased from 3.13 eV/A at step 2 to 0.0252 eV/A.
- **double rows (1x2):** 32 ionic steps completed; the 33rd aborted with the same EDWAV
  error; Fmax 0.031028 eV/A, E0 -2152.28617981 eV. The Fmax path had a spike around step 27
  (~0.3 eV/A) and then decreased to 0.031 eV/A.
- Neither run reached "reached required accuracy", and the run scripts therefore stopped
  before 2_scf/3_dense_dos (they check the convergence marker). The delivered EIGENVAL of 1_relax
  is truncated/empty.

### 2.2 Why the intended comparison is missing

The planned relative energy is

    Delta E = E(2_scf, supercell) - 2 x (-1076.13743338 eV)

per supercell (then divided by 2 per Ba), using the round-5 Ba_qHP_50pct 2_scf reference
(-1076.13743338 eV) and k-meshes chosen to be equivalent (2x1: 4x6x1; 1x2: 8x3x1). Since
2_scf was not run, Delta E is not available. The 1_relax total energies differ by 0.0132 eV
per supercell (zigzag lower), but they are **not** a valid ordering energy: the relaxations
are not converged, and the 1_relax k-meshes are 2x3x1 (zigzag) and 4x2x1 (double), i.e. not
the same density. Do not quote an ordering energy from them.

### 2.3 What the EDWAV error means

EDWAV ("the gradient is not orthogonal") is a VASP internal error in the orthonormalisation
of the wavefunctions (rot.F:805) during a late ionic step; VASP aborts. It is an electronic
/algorithmic problem, not evidence that the structure is unstable. Both runs are at
0.025-0.031 eV/A, close to the 0.02 eV/A threshold, and both have 376 intact C-C bonds and
the expected metal environment. Possible causes and checks: near-degenerate states at E_F
(both arrangements are likely metallic at PBE: the ordered 50% qHP cell is a 0.096 eV
semiconductor, but the alternative arrangements can close the gap), charge sloshing in the
long 2x1/1x2 cells, or a step where the conjugate-gradient direction becomes ill-conditioned.
Suggested restart strategy (after checking the failing ionic step in OUTCAR/vasp.log):
1. restart from the last CONTCAR with a smaller POTIM (0.1-0.2), IBRION = 2 or 1, and
   ALGO = All (or Normal with AMIX/BMIX damping), keeping the same k-mesh as the 2_scf step;
2. if EDWAV persists, freeze the geometry at the last step and run 2_scf to see whether the
   electronic structure itself is fine (if the SCF converges at the last geometry, the
   problem is the ionic update, not the structure);
3. only then decide whether the two arrangements are worth completing; the ordered 50%
   0.096 eV gap is already known from round 6.

---

## 3. Verification of the delivered summary

The delivered 01_summary.csv has 24 rows: 23 "main steps" plus the Ca-path SCF row
(2_bands_Ca_qHP_50pct/scf). 14 rows passed the initial check and 9 were flagged for review
(T1/T2/T3 and the two B groups). Our independent re-check:

- 14 rows have an EIGENVAL and a summary gap: **all 14 match** the delivered gap to
  < 2e-5 eV (the 12 A-group rows, the Ca y+1% static and the Ca50 bands);
- all 14 have normal end + EDIFF + 0 warnings; the A-group HSE runs have CGA 19-21 cycles;
- the 9 review rows have no OUTCAR and no EIGENVAL (T1/T2/T3 and B groups), so no gap;
- the Ca-path SCF row passed, but it is an auxiliary SCF (it duplicates the 50% Ca SCF).

| Delivered directory | summary status | summary gap | our gap | match | normal | EDIFF | ionic | warnings |
|---|---|---|---|---|---|---|---|---|
| 1_Ca_qHP_adp_y_p1.0pct_static | 初检通过 | 0.067322 | 0.067322 | True | True | True | False | 0 |
| 2_bands_Ca_qHP_50pct | 初检通过 | 0.195009 | 0.195009 | True | True | True | False | 0 |
| 3_Ba_qHP_75pct_scf_tests_Ba_qHP_75pct/T1_algo_all | 复核 | n/a | n/a |  |  |  |  |  |
| 3_Ba_qHP_75pct_scf_tests_Ba_qHP_75pct/T2_no_dipole | 复核 | n/a | n/a |  |  |  |  |  |
| 3_Ba_qHP_75pct_scf_tests_Ba_qHP_75pct/T3_sigma_0.10 | 复核 | n/a | n/a |  |  |  |  |  |
| A_qTP2_Ca_full_filling/1_scf | 初检通过 | 0.114231 | 0.114231 | True | True | True | False | 0 |
| A_qTP2_Ca_full_filling/2_bands | 初检通过 | 0.114327 | 0.114327 | True | True | True | False | 0 |
| A_qTP2_Ca_full_filling/3_dense_dos_boltztrap | 初检通过 | 0.114327 | 0.114327 | True | True | True | False | 0 |
| A_qTP2_Ca_full_filling/4_hse_gap | 初检通过 | 0.461939 | 0.461939 | True | True | True | False | 0 |
| A_qTP2_Sr_full_filling/1_scf | 初检通过 | 0.008838 | 0.008838 | True | True | True | False | 0 |
| A_qTP2_Sr_full_filling/2_bands | 初检通过 | 0.008845 | 0.008845 | True | True | True | False | 0 |
| A_qTP2_Sr_full_filling/3_dense_dos_boltztrap | 初检通过 | 0.008845 | 0.008845 | True | True | True | False | 0 |
| A_qTP2_Sr_full_filling/4_hse_gap | 初检通过 | 0.337985 | 0.337985 | True | True | True | False | 0 |
| A_qTP2_Ba_full_filling/1_scf | 初检通过 | -0.115350 | -0.115350 | True | True | True | False | 0 |
| A_qTP2_Ba_full_filling/2_bands | 初检通过 | -0.122093 | -0.122093 | True | True | True | False | 0 |
| A_qTP2_Ba_full_filling/3_dense_dos_boltztrap | 初检通过 | -0.115358 | -0.115358 | True | True | True | False | 0 |
| A_qTP2_Ba_full_filling/4_hse_gap | 初检通过 | 0.140600 | 0.140600 | True | True | True | False | 0 |
| B_Ba_qHP_50pct_2x1_zigzag_chains/1_relax | 复核 | n/a | n/a |  | False | True | False | 0 |
| B_Ba_qHP_50pct_2x1_zigzag_chains/2_scf | 复核 | n/a | n/a |  |  |  |  |  |
| B_Ba_qHP_50pct_2x1_zigzag_chains/3_dense_dos | 复核 | n/a | n/a |  |  |  |  |  |
| B_Ba_qHP_50pct_1x2_double_rows/1_relax | 复核 | n/a | n/a |  | False | True | False | 0 |
| B_Ba_qHP_50pct_1x2_double_rows/2_scf | 复核 | n/a | n/a |  |  |  |  |  |
| B_Ba_qHP_50pct_1x2_double_rows/3_dense_dos | 复核 | n/a | n/a |  |  |  |  |  |
| 2_bands_Ca_qHP_50pct/scf | 初检通过 | n/a | 0.195525 |  | True | True | False | 0 |

*Table 3. The 24 delivered rows and our re-check (gap in eV).*

---

## 4. What this establishes, and what it does not

**Establishes:**

1. Full-filling Ca/Sr/Ba@qTP2: PBE gaps (0.114 / 0.009 / metallic) and HSE06 gaps
   (0.462 / 0.338 / 0.141 eV), all converged and indirect (Y -> U). Ca/Sr pass the 0.2 eV
   HSE gap criterion; Ba does not.
2. The qTP2 HSE gaps of Ca/Sr are larger than the qHP ones, while Ba qTP2 is smaller than
   Ba qHP.
3. The two alternative Ba 50% arrangements did not finish: both stopped with EDWAV at
   0.025/0.031 eV/A after 24/32 ionic steps; 2_scf/3_dense_dos are missing; no gap and no
   ordering energy are available.
4. The delivered summary table is internally consistent with the raw EIGENVAL/OUTCAR files
   for all 14 gap rows.

**Does not establish:**

1. **Transport screening.** The BoltzTraP2 power factors of Ca/Sr/Ba@qTP2 vs pristine qTP2
   have not been computed; the second screening criterion is open. No kappa_L.
2. **A converged HSE gap.** 4x4x1 (10 k) is coarse; the gaps are indirect along Y-U and the
   VBM/CBM positions may move on a denser mesh. HSE for qHP vs qTP2 used different meshes.
3. **The B-group ordering energy** or whether the alternative arrangements keep a gap.
4. **Whether the EDWAV failure is specific to these arrangements**; the diagnostic tests
   T1/T2/T3 failed at launch.
5. **Anything about 25%/75% filling** (still no valid relaxation; see stage-4 report).
6. **Bader charges, kappa_L, ZT** (not computed here).

---

## 5. Next steps

1. **Run BoltzTraP2 with the scissors** for Ca/Sr/Ba@qTP2 and compare PF with pristine qTP2
   (the three dense vasprun.xml are in the review zip; the stage-4 transport batch script
   now supports --scissor and constant tau). Then complete the A-group screening: Ca/Sr pass
   the gap criterion; decide on the PF.
2. **Restart the B group from the last CONTCARs** with smaller POTIM and ALGO=All (or 2_scf
   at the last geometry first) to determine whether the 50% ordering is a semiconductor and
   to obtain the ordering energy. Do not quote an ordering energy from the 1_relax energies.
3. **Check the T1/T2/T3 retry results** (not in this package); they are needed before any
   further 25%/75% attempt.
4. **HSE k-mesh check** for the qTP2 gaps (4x4x1 -> e.g. 8x8x1 if affordable) and, if the
   PF step is close, a denser mesh for the likely candidates Ca/Sr@qTP2.
5. **BoltzTraP2 + ADP** for absolute transport: ADP tau for full-fill Ca/Ba qHP is available
   (Ca x/y, Ba x as upper bound; see stage-4 report); for qTP2 metal systems there are no
   ADP strain runs, so only constant-tau PF is available for the A group.
6. **Bader/PARCHG** would require a rerun keeping AECCAR/CHGCAR (not in the package).

---

## 6. Data and reproduction

    round7_2026-12-25/
        report/electronic_screening_2026-12-25.md   this document
        report/transport_stage4_2026-12-25.md       stage-4 report
        data/qTP2_full_filling.csv / .md            A group gaps, scissors, screening
        data/path_gaps.csv / .md                    Ca50/Ba50 and qTP2 PBE paths
        data/b_group.csv / .md, b_group_fmax.csv    B group results and Fmax history
        data/verification.csv / .md                 all 24 summary rows re-checked
        data/stage4_jobs.csv                        job ids
        data/failure_records_stage4.json / .md      T1/T2/T3 and B group records
        data/adp_*.csv / .json / .md                ADP (stage-4 report)
        data/band_path_Ca50.csv                     Ca50 bands
        figures/fig1_qTP2_gaps.png, fig4_B_group_fmax.png
        calculations/electronic/A_qTP2_{Ca,Sr,Ba}_full_filling/{1_scf,2_bands,
                3_dense_dos_boltztrap,4_hse_gap}/  inputs, CONTCAR, OUTCAR.gz, EIGENVAL.gz, logs
        calculations/electronic/B_Ba_qHP_50pct_*/{1_relax,2_scf,3_dense_dos}/  inputs, OUTCAR.gz
        calculations/stage4/                        stage-4 jobs, ADP history and scripts
        audit/                                      00_README, 01_summary, prepared/submitted
        scripts/analyze_round7.py, make_round7_tables.py, make_round7_figures.py,
                run_adp_stage4.py

Reproduce with:

    cd calculations/round7_2026-12-25
    python scripts/analyze_round7.py
    python scripts/make_round7_tables.py
    python scripts/make_round7_figures.py

The three qTP2 dense vasprun.xml (181 MB each; 544 MB total) and the DOSCAR files are not in
the repository; they are in the original review zip (C60_review_20261225_141854_001762.zip),
provided as GitHub Release asset round7-2026-12-25. The repository keeps the inputs, OUTCAR.gz, EIGENVAL.gz,
logs, the verification tables and the scripts (about 7 MB).

---

## Appendix A - A group table

| System | PBE 1_scf (eV) | PBE 2_bands (eV) | PBE dense (eV) | HSE gap (eV) | HSE direct (eV) | VBM k | CBM k | HSE E_F (eV) | scissor (eV) | HSE >= 0.2 eV | CGA |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Ca@qTP2 | 0.1142 | 0.1143 | 0.1143 | 0.4619 | 0.5852 | [0.0, 0.5, 0.0] | [0.5, 0.5, 0.0] | -1.6006 | 0.348 | yes | 21 |
| Sr@qTP2 | 0.0088 | 0.0088 | 0.0088 | 0.3380 | 0.4571 | [0.0, 0.5, 0.0] | [0.5, 0.5, 0.0] | -1.5885 | 0.329 | yes | 21 |
| Ba@qTP2 | -0.1154 | -0.1221 | -0.1154 | 0.1406 | 0.2479 | [0.0, 0.5, 0.0] | [0.5, 0.5, 0.0] | -1.5946 | 0.256 | **no** | 19 |

---

## Appendix B - path comparison

| System | path | k-points | PBE gap (eV) | direct (eV) | VBM k | CBM k | comparison |
|---|---|---|---|---|---|---|---|
| Ca@qHP 50% | Gamma-X-U-Y-Gamma | 160 | 0.195009 | 0.201269 | [0.2949, 0.0, 0.0] | [0.0, 0.5, 0.0] | dense 0.195170, 2_scf 0.195524 |
| Ba@qHP 50% | Gamma-X-U-Y-Gamma | 160 | 0.095516 | 0.125648 | [0.5, 0.0, 0.0] | [0.0, 0.5, 0.0] | dense 0.095601 |
| Ca@qTP2 | Gamma-X-U-Y-Gamma | 160 | 0.114327 | 0.213567 | [0.0, 0.5, 0.0] | [0.5, 0.5, 0.0] | dense in qTP2_full_filling.csv |
| Sr@qTP2 | Gamma-X-U-Y-Gamma | 160 | 0.008845 | 0.104433 | [0.0, 0.5, 0.0] | [0.5, 0.5, 0.0] | dense in qTP2_full_filling.csv |
| Ba@qTP2 | Gamma-X-U-Y-Gamma | 160 | -0.122093 | 0.005147 | [0.0, 0.5, 0.0] | [0.5, 0.3974, 0.0] | dense in qTP2_full_filling.csv |

---

## Appendix C - B group

| System | job | ionic steps | Fmax (eV/A) | E0 (eV) | normal end | EDWAV | 2_scf | 3_dense_dos | n_CC | Ba-Ba (A) |
|---|---|---|---|---|---|---|---|---|---|---|
| zigzag (2x1) | 30545604 | 24 | 0.025249 | -2152.29937 | False | True | False | False | 376 | 8.840 |
| double (1x2) | 30545603 | 32 | 0.031028 | -2152.28618 | False | True | False | False | 376 | 8.846 |

---

## Appendix D - verification

| Delivered directory | summary status | summary gap | our gap | match | normal | EDIFF | ionic | warnings |
|---|---|---|---|---|---|---|---|---|
| 1_Ca_qHP_adp_y_p1.0pct_static | 初检通过 | 0.067322 | 0.067322 | True | True | True | False | 0 |
| 2_bands_Ca_qHP_50pct | 初检通过 | 0.195009 | 0.195009 | True | True | True | False | 0 |
| 3_Ba_qHP_75pct_scf_tests_Ba_qHP_75pct/T1_algo_all | 复核 | n/a | n/a |  |  |  |  |  |
| 3_Ba_qHP_75pct_scf_tests_Ba_qHP_75pct/T2_no_dipole | 复核 | n/a | n/a |  |  |  |  |  |
| 3_Ba_qHP_75pct_scf_tests_Ba_qHP_75pct/T3_sigma_0.10 | 复核 | n/a | n/a |  |  |  |  |  |
| A_qTP2_Ca_full_filling/1_scf | 初检通过 | 0.114231 | 0.114231 | True | True | True | False | 0 |
| A_qTP2_Ca_full_filling/2_bands | 初检通过 | 0.114327 | 0.114327 | True | True | True | False | 0 |
| A_qTP2_Ca_full_filling/3_dense_dos_boltztrap | 初检通过 | 0.114327 | 0.114327 | True | True | True | False | 0 |
| A_qTP2_Ca_full_filling/4_hse_gap | 初检通过 | 0.461939 | 0.461939 | True | True | True | False | 0 |
| A_qTP2_Sr_full_filling/1_scf | 初检通过 | 0.008838 | 0.008838 | True | True | True | False | 0 |
| A_qTP2_Sr_full_filling/2_bands | 初检通过 | 0.008845 | 0.008845 | True | True | True | False | 0 |
| A_qTP2_Sr_full_filling/3_dense_dos_boltztrap | 初检通过 | 0.008845 | 0.008845 | True | True | True | False | 0 |
| A_qTP2_Sr_full_filling/4_hse_gap | 初检通过 | 0.337985 | 0.337985 | True | True | True | False | 0 |
| A_qTP2_Ba_full_filling/1_scf | 初检通过 | -0.115350 | -0.115350 | True | True | True | False | 0 |
| A_qTP2_Ba_full_filling/2_bands | 初检通过 | -0.122093 | -0.122093 | True | True | True | False | 0 |
| A_qTP2_Ba_full_filling/3_dense_dos_boltztrap | 初检通过 | -0.115358 | -0.115358 | True | True | True | False | 0 |
| A_qTP2_Ba_full_filling/4_hse_gap | 初检通过 | 0.140600 | 0.140600 | True | True | True | False | 0 |
| B_Ba_qHP_50pct_2x1_zigzag_chains/1_relax | 复核 | n/a | n/a |  | False | True | False | 0 |
| B_Ba_qHP_50pct_2x1_zigzag_chains/2_scf | 复核 | n/a | n/a |  |  |  |  |  |
| B_Ba_qHP_50pct_2x1_zigzag_chains/3_dense_dos | 复核 | n/a | n/a |  |  |  |  |  |
| B_Ba_qHP_50pct_1x2_double_rows/1_relax | 复核 | n/a | n/a |  | False | True | False | 0 |
| B_Ba_qHP_50pct_1x2_double_rows/2_scf | 复核 | n/a | n/a |  |  |  |  |  |
| B_Ba_qHP_50pct_1x2_double_rows/3_dense_dos | 复核 | n/a | n/a |  |  |  |  |  |
| 2_bands_Ca_qHP_50pct/scf | 初检通过 | n/a | 0.195525 |  | True | True | False | 0 |

---

## Appendix E - failure records

| System | job | status | evidence |
|---|---|---|---|
| T1_algo_all (Ba 75% SCF test) | 30526398 | FAILED before SCF (no OUTCAR) | run_checked.slurm reports mpirun exit=255; MPI ranks killed by SIGKILL on node909; no OUTCAR; retry results not in the package |
| T2_no_dipole (Ba 75% SCF test) | 30526399 | FAILED before SCF (no OUTCAR) | same launcher failure; no OUTCAR; retry results not in the package |
| T3_sigma_0.10 (Ba 75% SCF test) | 30526400 | FAILED before SCF (no OUTCAR) | same launcher failure; no OUTCAR; retry results not in the package |
| Ba 50% zigzag (2x1) | 30545604 | EDWAV error at ionic step 25 (last completed 24) | EDWAV internal error: the gradient is not orthogonal (rot.F:805) in vasp.log; Fmax 0.025249 eV/A; E0 -2152.29936786 eV; 2_scf/3_dense_dos not run |
| Ba 50% double rows (1x2) | 30545603 | EDWAV error at ionic step 33 (last completed 32) | EDWAV internal error: the gradient is not orthogonal; Fmax 0.031028 eV/A; E0 -2152.28617981 eV; 2_scf/3_dense_dos not run |
