# Round 7a results, 2026-12-25: transport stage 4

> **更正（2026-12-25，见 `docs/PROJECT_HISTORY.md` 第 5 节第 14 条）：** B 组的初步带隙和排列能可以从 1_relax 的 OUTCAR 提取；续算不要再用 `ALGO = All`；T1/T2/T3 的失败原因是 node909 上的 Intel MPI 断言（`llc_id >= 0`），不是 VASP；A 组 PF 已算，见 `calculations/transport_screening_2026-12-25/`。Ba@qTP2 的剪刀值应为 0.225 eV（同一批 k 点）。

**Ca y+1% ADP static point, Ca 50% band path, updated ADP analysis with the core reference, and the three SCF diagnostics of Ba 75%**

Version 1.0 — 25 December 2026

Related material: the electronic-screening report from the same delivery in
[electronic_screening_2026-12-25.md](electronic_screening_2026-12-25.md); the round-6 report in
../round6_2026-12-21/report/filling_stage3_2026-12-21.md; the round-5 reports in
../round5_2026-12-18/report/.

---

## 0. Summary

Stage 4 contains five VASP calculations: the missing Ca full-fill qHP y+1.0% static point,
the Ca 50% band path (SCF + bands in one job), and three single-point SCF diagnostics of
Ba 75% (T1 ALGO=All, T2 no dipole, T3 SIGMA=0.10). The two missing-data jobs succeeded; the
three diagnostics failed at launch and gave no result.

**Key results:**

1. **Ca y+1.0% static succeeded** (job 30526395): normal end, EDIFF reached, 0 warnings,
   E0 = -1078.61399496 eV, sampled band-edge difference 0.067322 eV. The earlier 4 s
   exit-127 failure is resolved and the 17/18 ADP static set is now complete.
2. **Ca 50% band path succeeded** (job 30526396): Gamma-X-U-Y-Gamma, 160 k-points, PBE gap
   **0.195009 eV** (direct 0.201269), VBM at k=(0.2949, 0, 0), CBM at Y=(0, 0.5, 0),
   E_F -1.8421 eV. This agrees with the 16x9x1 dense value 0.195170 eV and the 8x6x1 static
   value 0.195524 eV to 0.16 meV. Both 50% qHP band paths (Ca and Ba) are now available.
3. **ADP, recomputed with the delivered updated script and the core reference:** with the new
   point, Ca y has 5 points: C2D = 148.20 N/m (R2 1.000), E1(e) = +1.543 eV (R2 0.998),
   E1(h) = -0.636 eV (R2 0.937). The historical 4-point Ca y values were E1(e) = +1.574
   (R2 0.997) and E1(h) = -0.746 (R2 0.948); the +1% point moves E1(h) by +0.11 eV and
   leaves C2D unchanged. Ca x (183.30 N/m, E1(e) -0.599, E1(h) -0.630 eV) and Ba x/y
   (192.94 / 147.88 N/m) are unchanged. **Ba y remains unusable**: E1(e) R2 0.773,
   E1(h) R2 0.405.
4. **The core reference matters, especially for Ba.** With the vacuum maximum, Ba x gives
   E1(e) = -0.05 eV (R2 0.454) instead of -0.46 eV (R2 0.974) with the core reference. The
   sheet has an out-of-plane dipole (the two vacuum levels differ by 24 meV in Ba and 84 meV
   in Ca, and the difference changes with strain); the core reference is the recommended one
   and is used in the table.
5. **The SCF diagnostics T1/T2/T3 failed at launch** (mpirun exit 255, MPI ranks killed by
   SIGKILL on node909, no OUTCAR). They say nothing about whether density mixing, the dipole
   correction or the smearing is the cause of the 25%/75% divergence. The retry results are
   not in the package and still need to be checked.
6. **Mobilities are upper bounds.** The deformation potentials are small (0.3-0.8 eV except
   Ca y electron 1.54 eV), so acoustic-phonon scattering alone gives tau of 1-55 ps and
   mobilities up to 10^4-10^5 cm2/Vs. Real samples will be limited by other scattering
   (polar optical phonons from the ionised metal, low-frequency metal modes, defects). The
   stage-4 plan therefore recommends quoting the power factor for constant tau = 1e-15 to
   1e-14 s and treating the ADP result as an upper bound.

---

## 1. The two missing-data jobs

### 1.1 Ca y+1.0% static

The 1_relax had already been completed in round 6; only the 2_static job had failed in 4 s
with exit 127. Stage 4 submitted the static point directly (the POSCAR is the relaxed
CONTCAR). Result: normal end, EDIFF reached, 0 warnings, 26 irreducible k-points,
E0 = -1078.61399496 eV, E_F = -1.7524 eV, band-edge difference 0.067322 eV (direct 0.067322).
The core potential of this run was extracted from its OUTCAR and the planar average from its
LOCPOT_planar_average.csv; both enter the updated ADP fit.

### 1.2 Ca 50% band path

The old bands_50pct Ca job was OOM-killed in round 6. Stage 4 reran it with the two-node
layout that worked for Ba (160 k-points, 40 per segment, Gamma-X-U-Y-Gamma, NBANDS 336,
KPAR 1, NCORE 8), with the SCF step in the same job.

| System | path | k-points | PBE gap (eV) | direct (eV) | VBM k | CBM k | comparison |
|---|---|---|---|---|---|---|---|
| Ca@qHP 50% | Gamma-X-U-Y-Gamma | 160 | 0.195009 | 0.201269 | [0.2949, 0.0, 0.0] | [0.0, 0.5, 0.0] | dense 0.195170, 2_scf 0.195524 |
| Ba@qHP 50% | Gamma-X-U-Y-Gamma | 160 | 0.095516 | 0.125648 | [0.5, 0.0, 0.0] | [0.0, 0.5, 0.0] | dense 0.095601 |
| Ca@qTP2 | Gamma-X-U-Y-Gamma | 160 | 0.114327 | 0.213567 | [0.0, 0.5, 0.0] | [0.5, 0.5, 0.0] | dense in qTP2_full_filling.csv |
| Sr@qTP2 | Gamma-X-U-Y-Gamma | 160 | 0.008845 | 0.104433 | [0.0, 0.5, 0.0] | [0.5, 0.5, 0.0] | dense in qTP2_full_filling.csv |
| Ba@qTP2 | Gamma-X-U-Y-Gamma | 160 | -0.122093 | 0.005147 | [0.0, 0.5, 0.0] | [0.5, 0.3974, 0.0] | dense in qTP2_full_filling.csv |

*Table 1. 50% paths and qTP2 PBE paths vs the dense results. For Ca 50% the path, the 16x9x1
dense mesh and the 8x6x1 static mesh agree to 0.5 meV; for Ba 50% the path and dense agree
to 0.085 meV.*

![Figure 2](../figures/fig2_ca50_bandpath.png)

*Figure 2. Ca 50% PBE band structure along Gamma-X-U-Y-Gamma. VBM at k = 0.295 on Gamma-X,
CBM at Y, indirect gap 0.1950 eV.*

Ca 50%: VBM at (0.2949, 0, 0), CBM at Y (0, 0.5, 0), gap 0.195009 eV, direct 0.201269 eV,
E_F -1.8421 eV. The VBM is at k = 0.2949, slightly different from the dense-mesh k = 0.3125,
and the CBM is at Y rather than the dense (0, 0.4444, 0); the three k-meshes give the same
gap to 0.5 meV, so the 50% Ca gap is now supported by a path. Ba 50% was already supported
by its path in round 6 (0.095516 eV).

---

## 2. Updated ADP analysis

The stage-4 delivery includes an updated adp_analysis.py. Changes relevant here:
- the band edges are taken by band index (N/2 and N/2+1), not by occupation, because the
  near-zero-gap full-fill systems have fractional occupations;
- the energy reference can be chosen: core (default; mean electrostatic potential at the
  carbon cores), vacmax or vacmean;
- R2 is reported for every fit, and warnings are emitted when R2 < 0.9, |E1| is small or a
  strain point is missing;
- it reads OUTCAR/EIGENVAL/planar-average files directly, including .gz.

We rebuilt the merged strain tree (the 17 round-6 static points plus the new Ca y+1.0% point)
and ran the delivered script with --ref core for Ca and Ba. The results reproduce the
delivered historical files for Ca x and Ba x/y exactly.

| System | axis | pts | C2D (N/m) | C2D R2 | E1(e) (eV) | R2(e) | E1(h) (eV) | R2(h) | mu_e(300 K) (cm2/Vs) | mu_h(300 K) (cm2/Vs) | tau_h(300 K) (ps) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Ca_qHP | x | 5 | 183.30 | 1.0000 | -0.599 | 0.999 | -0.630 | 0.964 | 2.05e+04 | 1.80e+03 | 3.78e+00 |
| Ca_qHP | y | 5 | 148.20 | 1.0000 | 1.543 | 0.998 | -0.636 | 0.937 | 3.05e+03 | 9.00e+03 | 3.01e+00 |
| Ba_qHP | x | 5 | 192.94 | 0.9948 | -0.463 | 0.974 | -0.267 | 0.932 | 1.15e+04 | 1.49e+05 | 5.50e+01 |
| Ba_qHP | y | 5 | 147.88 | 0.9874 | -0.402 | 0.773 | -0.288 | 0.405 | 1.34e+04 | 1.17e+05 | 3.62e+01 |

*Table 2. Full-fill Ca/Ba ADP with the core reference, 5 strain points per direction. The
effective masses come from the stage-1 dense EIGENVAL (Ca/Ba qHP, 16x9x1). mu and tau are
the acoustic-phonon ADP values (upper bounds, see text).*

![Figure 3](../figures/fig3_ADP_stage4.png)

*Figure 3. Left: C2D from the 5-point quadratic fits. Right: E1(e) and E1(h) with the fit R2;
Ba y (R2 0.77 electron, 0.40 hole) is not usable.*

**Ca y update.**

| version | pts | C2D (N/m) | C2D R2 | E1(e) (eV) | R2(e) | E1(h) (eV) | R2(h) |
|---|---|---|---|---|---|---|---|
| historical (4-pt) | 4 | 148.23 | 1.0000 | 1.574 | 0.997 | -0.746 | 0.948 |
| updated (5-pt) | 5 | 148.20 | 1.0000 | 1.543 | 0.998 | -0.636 | 0.937 |

*Table 3. Historical 4-point versus updated 5-point Ca y fit (core reference).*

The new +1% point is consistent with the curvature (C2D 148.20 N/m, R2 1.000) and improves
the electron fit (R2 0.997 -> 0.998); it moves the hole deformation potential from -0.746 to
-0.636 eV (R2 0.948 -> 0.937). Mobilities at 300 K: electron 3.05e3 cm2/Vs (tau 1.09 ps),
hole 9.00e3 cm2/Vs (tau 3.01 ps).

**Ca x** (5 points): C2D 183.30 N/m, E1(e) -0.599 eV (R2 0.999), E1(h) -0.630 eV (R2 0.964);
mu(300 K) electron 2.05e4 cm2/Vs, hole 1.80e3 cm2/Vs.

**Ba** (5 points): C2D 192.94 N/m (x) and 147.88 N/m (y). E1(e) -0.463 (x, R2 0.974) and
-0.402 (y, R2 0.773); E1(h) -0.267 (x, R2 0.932) and -0.288 (y, R2 0.405). Ba y is not
usable; for Ba x the fits are acceptable but |E1| is small (0.27-0.46 eV), so tau (8.8-55 ps)
and mu (1.2e4-1.5e5 cm2/Vs) are upper bounds only.

**Reference dependence (core vs vacmax, historical 4-point files).**

| System | reference | axis | pts | C2D (N/m) | E1(e) (eV) | R2(e) | E1(h) (eV) | R2(h) |
|---|---|---|---|---|---|---|---|---|
| Ca_qHP | core | x | 5 | 183.30 | -0.60 | 1.00 | -0.63 | 0.96 |
| Ca_qHP | core | y | 4 | 148.23 | 1.57 | 1.00 | -0.75 | 0.95 |
| Ca_qHP | vacmax | x | 5 | 183.30 | -0.48 | 0.99 | -0.51 | 0.95 |
| Ca_qHP | vacmax | y | 4 | 148.23 | 1.80 | 1.00 | -0.52 | 0.73 |
| Ba_qHP | core | x | 5 | 192.94 | -0.46 | 0.97 | -0.27 | 0.93 |
| Ba_qHP | core | y | 5 | 147.88 | -0.40 | 0.77 | -0.29 | 0.40 |
| Ba_qHP | vacmax | x | 5 | 192.94 | -0.05 | 0.45 | 0.14 | 0.88 |
| Ba_qHP | vacmax | y | 5 | 147.88 | -0.29 | 0.65 | -0.18 | 0.21 |

*Table 4. Core versus vacuum-maximum reference. The vacuum level is not well defined on
these polar sheets: the two vacuum levels differ by 24 meV (Ba) and 84 meV (Ca) and their
difference changes with strain. The core reference gives much better Ba x fits (R2 0.97 vs
0.45 for electron) and is used for the final table; the Ca E1 values shift by 0.1-0.24 eV
and the Ba E1 values by up to 0.41 eV between the two references.*

**Caveats.** (i) Only acoustic phonons are included; the ADP mobility is an upper bound and
the plan is to quote the power factor for constant tau 1e-15-1e-14 s. (ii) The full-fill
Ba@qHP PBE gap is only 0.001 eV, so its "band edge" is a near-degenerate pair; the band-index
convention helps but the y fits remain poor and the x |E1| is small. (iii) The effective
masses come from finite differences on a symmetry-reduced dense mesh; the masses are
0.55-1.34 m_e for Ba and 0.59-3.71 m_e for Ca. (iv) +/-1% strain range, 0 K, non-magnetic.

---

## 3. SCF diagnostics T1/T2/T3 (Ba 75%)

The three tests are single points (NSW = 0) on the Ba 75% 2x1 cell, each changing one thing
relative to the stage-3 input:

| Test | change | hypothesis |
|---|---|---|
| T1_algo_all | ALGO = All, no AMIN/AMIX/BMIX/NELMDL | divergence from density mixing |
| T2_no_dipole | LDIPOL = .FALSE. (keeps AMIN/AMIX/BMIX/NELMDL) | divergence from the dipole correction of the off-centre metal |
| T3_sigma_0.10 | SIGMA = 0.10 (keeps AMIN/AMIX/BMIX/NELMDL) | divergence from fractional occupations near E_F |

All three jobs (30526398, 30526399, 30526400) failed before writing an OUTCAR:

    FAILED line=25 command=mpirun -np "$SLURM_NTASKS" ... exit=255
    BAD TERMINATION ... KILLED BY SIGNAL: 9 (Killed) ... node909

There is no OSZICAR and no OUTCAR for any of them; the vasp.log shows only the MPI abort.
This is a launch/node failure (all three on node909, same node as the earlier failed jobs),
not an SCF outcome. **No conclusion can be drawn about the 25%/75% divergence mechanism.**
The retry results are not included in the package; they should be checked (or the three
tests rerun on a different node) before deciding whether to retry 25%/75%. If none of the
three settings converges, the stage-4 plan is to drop the 25%/75% supercells and use the
50% and 100% rigid-band results (the BoltzTraP2 chemical-potential scan covers the same
carrier densities).

| System | job | status | evidence |
|---|---|---|---|
| T1_algo_all (Ba 75% SCF test) | 30526398 | FAILED before SCF (no OUTCAR) | run_checked.slurm reports mpirun exit=255; MPI ranks killed by SIGKILL on node909; no OUTCAR; retry results not in the package |
| T2_no_dipole (Ba 75% SCF test) | 30526399 | FAILED before SCF (no OUTCAR) | same launcher failure; no OUTCAR; retry results not in the package |
| T3_sigma_0.10 (Ba 75% SCF test) | 30526400 | FAILED before SCF (no OUTCAR) | same launcher failure; no OUTCAR; retry results not in the package |
| Ba 50% zigzag (2x1) | 30545604 | EDWAV error at ionic step 25 (last completed 24) | EDWAV internal error: the gradient is not orthogonal (rot.F:805) in vasp.log; Fmax 0.025249 eV/A; E0 -2152.29936786 eV; 2_scf/3_dense_dos not run |
| Ba 50% double rows (1x2) | 30545603 | EDWAV error at ionic step 33 (last completed 32) | EDWAV internal error: the gradient is not orthogonal; Fmax 0.031028 eV/A; E0 -2152.28617981 eV; 2_scf/3_dense_dos not run |

*Table 5. Failure records of this delivery. The two EDWAV failures of the B group are in the
electronic-screening report.*

---

## 4. What this establishes, and what it does not

**Establishes:**

1. The Ca y+1.0% static point is valid (normal end, EDIFF, 0 warnings) and the 18-point
   full-fill Ca/Ba ADP strain set is complete.
2. The Ca 50% PBE band path (0.195009 eV) confirms the dense/static gap.
3. Updated 5-point Ca y ADP parameters: C2D 148.20 N/m, E1(e) +1.543 eV (R2 0.998),
   E1(h) -0.636 eV (R2 0.937).
4. The core reference is preferable to the vacuum maximum for these polar sheets; the
   delivered updated script reproduces the historical fits and incorporates the new point.
5. The three SCF diagnostics produced no usable data (launch failure).

**Does not establish:**

1. **The cause of the 25%/75% divergence.** T1/T2/T3 gave no OUTCAR; retry results pending.
2. **Absolute transport.** No BoltzTraP2 + ADP combination has been run; the ADP mobilities
   are upper bounds; only the 50% dense vasprun.xml and the qTP2 dense vasprun.xml are
   available for BoltzTraP2.
3. **A reliable Ba y deformation potential** (R2 0.40-0.77) or a reliable Ba x |E1| (small;
   near-zero-gap system).
4. **HSE-level deformation potentials.** The ADP strains are PBE only; the near-zero-gap
   problem of full-fill Ba@qHP would be cleaner at HSE, but that is 17-18 HSE statics.
5. **The 25%/75% filling points** (still no valid relaxation).

---

## 5. Next steps

1. **Check the T1/T2/T3 retry results.** If they are valid, use the successful setting on
   the 25%/75% relaxations; if not, rerun the three tests on a different node with one change
   at a time. If all three fail in the same way (or diverge), drop 25%/75% and use the
   rigid-band 50%/100% results.
2. **Run the transport batch** (scripts/run_transport_all.sh): BoltzTraP2 with the scissors in
   the stage-4 README (and the qTP2 full-fill scissors from the electronic report), constant
   tau 1e-15 and 1e-14 s plus the ADP tau (Ca x/y, Ba x only). Report PF with constant tau as
   the reasonable range and the ADP result as an upper bound.
3. **Do not use Ba y**; for Ba x treat the ADP result as an upper bound (|E1| 0.27-0.46 eV).
4. **If a cleaner full-fill Ba deformation potential is needed**, compute the band edges at
   HSE on the strain points (or at least on eps_0 and a few points), or track the band edges
   along a path at fixed k.
5. **Ca/Ba 50% paths are done**; no further path work is needed for the 50% qHP systems.

---

## 6. Data and reproduction

    round7_2026-12-25/
        report/transport_stage4_2026-12-25.md       this document
        report/electronic_screening_2026-12-25.md   A/B group report
        data/qTP2_full_filling.csv / .md             (electronic report)
        data/path_gaps.csv / .md                     Ca50/Ba50 and qTP2 paths
        data/adp_stage4_core.csv / .md               updated 5-point ADP (core reference)
        data/adp_Ca_qHP.json, adp_Ba_qHP.json / .log recomputed ADP JSON
        data/adp_ca_y_update.csv / .md               4-point vs 5-point Ca y
        data/adp_core_vs_vacmax.csv / .md            reference comparison (historical)
        data/verification.csv / .md                  all 24 summary rows re-checked
        data/b_group.csv / .md, b_group_fmax.csv     B group results and Fmax history
        data/stage4_jobs.csv                         job ids
        data/failure_records_stage4.json / .md       T1/T2/T3 and B group records
        data/ca_y_p1_static.json                     Ca y+1% static summary
        data/band_path_Ca50.csv                      Ca50 bands near the gap
        figures/fig1_qTP2_gaps.png, fig2_ca50_bandpath.png,
                fig3_ADP_stage4.png, fig4_B_group_fmax.png
        calculations/stage4/Ca_qHP_adp_strain_y_p1.0pct_static/  Ca y+1% static
        calculations/stage4/Ca_qHP_50pct_bands/ + Ca_qHP_50pct_scf_aux/  Ca50 path
        calculations/stage4/Ba_qHP_75pct_scf_tests/  T1/T2/T3
        calculations/stage4/adp_results_history/, scripts/  historical ADP and scripts
        calculations/electronic/                     A group qTP2 and B group Ba 50%
        audit/                                       00_README, 01_summary, prepared/submitted
        scripts/run_adp_stage4.py                    rebuilds the merged strain tree and runs
                                                     the delivered adp_analysis.py
        scripts/analyze_round7.py                    verifies and writes the data tables
        scripts/make_round7_tables.py, make_round7_figures.py

Reproduce with:

    cd calculations/round7_2026-12-25
    python scripts/run_adp_stage4.py
    python scripts/analyze_round7.py
    python scripts/make_round7_tables.py
    python scripts/make_round7_figures.py

run_adp_stage4.py needs the round-6 static points (../round6_2026-12-21/calculations/adp_strain)
and the stage-1 dense EIGENVAL/POSCAR/KPOINTS of Ca_qHP and Ba_qHP (default path in
C60_1207_results_20261214_135406/transport_stage1_inputs; pass/modify DENSE_ROOT if moved).
The 3 qTP2 dense vasprun.xml files (181 MB each) are in the original review zip
(C60_review_20261225_141854_001762.zip), which is provided as GitHub Release asset
round7-2026-12-25; the
repository keeps the inputs, OUTCAR.gz, EIGENVAL.gz, logs and the verification tables.

---

## Appendix A - path comparison

| System | path | k-points | PBE gap (eV) | direct (eV) | VBM k | CBM k | comparison |
|---|---|---|---|---|---|---|---|
| Ca@qHP 50% | Gamma-X-U-Y-Gamma | 160 | 0.195009 | 0.201269 | [0.2949, 0.0, 0.0] | [0.0, 0.5, 0.0] | dense 0.195170, 2_scf 0.195524 |
| Ba@qHP 50% | Gamma-X-U-Y-Gamma | 160 | 0.095516 | 0.125648 | [0.5, 0.0, 0.0] | [0.0, 0.5, 0.0] | dense 0.095601 |
| Ca@qTP2 | Gamma-X-U-Y-Gamma | 160 | 0.114327 | 0.213567 | [0.0, 0.5, 0.0] | [0.5, 0.5, 0.0] | dense in qTP2_full_filling.csv |
| Sr@qTP2 | Gamma-X-U-Y-Gamma | 160 | 0.008845 | 0.104433 | [0.0, 0.5, 0.0] | [0.5, 0.5, 0.0] | dense in qTP2_full_filling.csv |
| Ba@qTP2 | Gamma-X-U-Y-Gamma | 160 | -0.122093 | 0.005147 | [0.0, 0.5, 0.0] | [0.5, 0.3974, 0.0] | dense in qTP2_full_filling.csv |

---

## Appendix B - ADP (core reference)

| System | axis | pts | C2D (N/m) | C2D R2 | E1(e) (eV) | R2(e) | E1(h) (eV) | R2(h) | mu_e(300 K) (cm2/Vs) | mu_h(300 K) (cm2/Vs) | tau_h(300 K) (ps) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Ca_qHP | x | 5 | 183.30 | 1.0000 | -0.599 | 0.999 | -0.630 | 0.964 | 2.05e+04 | 1.80e+03 | 3.78e+00 |
| Ca_qHP | y | 5 | 148.20 | 1.0000 | 1.543 | 0.998 | -0.636 | 0.937 | 3.05e+03 | 9.00e+03 | 3.01e+00 |
| Ba_qHP | x | 5 | 192.94 | 0.9948 | -0.463 | 0.974 | -0.267 | 0.932 | 1.15e+04 | 1.49e+05 | 5.50e+01 |
| Ba_qHP | y | 5 | 147.88 | 0.9874 | -0.402 | 0.773 | -0.288 | 0.405 | 1.34e+04 | 1.17e+05 | 3.62e+01 |

---

## Appendix C - Ca y update

| version | pts | C2D (N/m) | C2D R2 | E1(e) (eV) | R2(e) | E1(h) (eV) | R2(h) |
|---|---|---|---|---|---|---|---|
| historical (4-pt) | 4 | 148.23 | 1.0000 | 1.574 | 0.997 | -0.746 | 0.948 |
| updated (5-pt) | 5 | 148.20 | 1.0000 | 1.543 | 0.998 | -0.636 | 0.937 |

---

## Appendix D - core vs vacmax

| System | reference | axis | pts | C2D (N/m) | E1(e) (eV) | R2(e) | E1(h) (eV) | R2(h) |
|---|---|---|---|---|---|---|---|---|
| Ca_qHP | core | x | 5 | 183.30 | -0.60 | 1.00 | -0.63 | 0.96 |
| Ca_qHP | core | y | 4 | 148.23 | 1.57 | 1.00 | -0.75 | 0.95 |
| Ca_qHP | vacmax | x | 5 | 183.30 | -0.48 | 0.99 | -0.51 | 0.95 |
| Ca_qHP | vacmax | y | 4 | 148.23 | 1.80 | 1.00 | -0.52 | 0.73 |
| Ba_qHP | core | x | 5 | 192.94 | -0.46 | 0.97 | -0.27 | 0.93 |
| Ba_qHP | core | y | 5 | 147.88 | -0.40 | 0.77 | -0.29 | 0.40 |
| Ba_qHP | vacmax | x | 5 | 192.94 | -0.05 | 0.45 | 0.14 | 0.88 |
| Ba_qHP | vacmax | y | 5 | 147.88 | -0.29 | 0.65 | -0.18 | 0.21 |

---

## Appendix E - failure records

| System | job | status | evidence |
|---|---|---|---|
| T1_algo_all (Ba 75% SCF test) | 30526398 | FAILED before SCF (no OUTCAR) | run_checked.slurm reports mpirun exit=255; MPI ranks killed by SIGKILL on node909; no OUTCAR; retry results not in the package |
| T2_no_dipole (Ba 75% SCF test) | 30526399 | FAILED before SCF (no OUTCAR) | same launcher failure; no OUTCAR; retry results not in the package |
| T3_sigma_0.10 (Ba 75% SCF test) | 30526400 | FAILED before SCF (no OUTCAR) | same launcher failure; no OUTCAR; retry results not in the package |
| Ba 50% zigzag (2x1) | 30545604 | EDWAV error at ionic step 25 (last completed 24) | EDWAV internal error: the gradient is not orthogonal (rot.F:805) in vasp.log; Fmax 0.025249 eV/A; E0 -2152.29936786 eV; 2_scf/3_dense_dos not run |
| Ba 50% double rows (1x2) | 30545603 | EDWAV error at ionic step 33 (last completed 32) | EDWAV internal error: the gradient is not orthogonal; Fmax 0.031028 eV/A; E0 -2152.28617981 eV; 2_scf/3_dense_dos not run |
