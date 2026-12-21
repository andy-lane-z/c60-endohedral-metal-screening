# Round 6 results, 2026-12-21: filling stage 3 verification

This folder contains the reviewed, trimmed package filling_stage3_微信精简与结果核查_20261221
(849 MB extracted; source archive filling_stage3_results_20261221_131410.tar.gz). It covers
the filling series and the new transport stage-3 calculations. Full report:
**report/filling_stage3_2026-12-21.md**.

## Key results

- **HSE06 gaps:** pure qHP **1.467512 eV** (direct at Gamma); Ca 50% **0.509567 eV**
  (indirect; VBM (0, 1/3, 0), CBM Gamma); Ba 50% **0.378063 eV** (indirect; VBM (1/4, 0, 0),
  CBM Gamma). All three runs converged (CGA 18/22/20, EDIFF reached, General timing, 0 SCF
  warnings). The qHP-pristine HSE run that failed in round 5 now succeeded.
- **Ba 50% band path** (Gamma-X-U-Y-Gamma, 160 k): PBE gap **0.095516 eV** (VBM at X, CBM at
  Y; direct 0.125648 eV), agreeing with the 16x9x1 dense value 0.095601 eV to 0.085 meV.
  The old Ba/Ca bands_50pct jobs were OOM-killed; the Ba retry succeeded, the **Ca path is
  still missing**.
- **Gap closes monotonically with filling.** PBE: 0% 0.898 -> 50% Ca 0.195 / Ba 0.096 ->
  100% Ca 0.040 / Ba 0.001 eV. HSE06: 0% 1.468 -> 50% Ca 0.510 / Ba 0.378 -> 100% Ca 0.327
  / Ba 0.203 eV (Sr 0.247). HSE and PBE use different k-meshes; the difference is not a pure
  functional shift.
- **Full-fill Ca/Ba ADP strains:** 18/18 relaxations, 17/18 statics (Ca y+1.0% static, job
  30477680, failed in 4 s with exit 127 and no OUTCAR). Verified C2D: **Ba x 192.94 N/m,
  Ba y 147.88 N/m, Ca x 183.30 N/m** (energy R2 0.995/0.987/1.000); Ca y incomplete (4/5).
  Band-edge fits: Ca x good (R2 0.950/0.993); Ba poor (x e 0.454; y h 0.210; y e 0.654).
  No final masses, mobilities, tau or ZT computed here.
- **25%/75% rerun:** Ba25, Ca25, Ba75, Ca75 all diverged in the first ionic step (~1e9 eV)
  and were cancelled on 2026-12-19T15:12:33 after 7-9 h; downstream steps not run. Records
  only, not structural instability.

## Missing / open items

- Ca 50% band path (old job OOM; no retry yet).
- Ca full-fill qHP y+1.0% 2_static (job 30477680, exit 127).
- Validation of the Ba ADP band-edge fits; then effective masses / mobility / tau / ZT.
- HSE k-mesh convergence (4x3x1 currently); HSE for 100% vs 50% comparison on the same mesh.
- 25%/75% convergence diagnosis; Bader (needs AECCAR rerun).

## Contents

    report/filling_stage3_2026-12-21.md   full report
    data/gap_comparison.csv / .md         PBE dense, PBE path and HSE gaps
    data/hse_stage3.csv / .md             HSE runs and convergence markers
    data/adp_points_stage3.csv / .md      17 strain points
    data/adp_fits_stage3.csv / .md        C2D and E1 fits (recomputed and verified)
    data/stage3_jobs.csv, status_summary.csv
    data/band_path_Ba50.csv               Ba50 bands near the gap
    data/failure_records_stage3.json / .md
    figures/fig1_gap_vs_filling_pbe_hse.png
    figures/fig2_adp_strain_fits.png
    figures/fig3_bandpath_Ba50.png
    calculations/hse_gap/<system>/         HSE inputs, OUTCAR.gz, EIGENVAL.gz, logs
    calculations/bands/Ba_qHP_50pct/       band path inputs, KPOINTS, OUTCAR.gz, EIGENVAL.gz
    calculations/bands_old_OOM/            old OOM records
    calculations/adp_strain/<Ba|Ca>_qHP/<strain>/{1_relax,2_static}/
    calculations/partial_filling_rerun/{25pct,75pct}/...  s3 divergence records
    scripts/analyze_round6.py              re-derives data and verifies the delivered fits
    scripts/make_round6_tables.py          re-renders tables
    scripts/make_round6_figures.py         re-draws figures
    scripts/复算带隙与应变.py                delivered recompute script (unchanged)
    audit/                                 delivered verification tables, manifests, notes
    docs/README_delivery.md                provenance and omissions

## Reproduce

    cd round6_2026-12-21
    python scripts/analyze_round6.py
    python scripts/make_round6_tables.py
    python scripts/make_round6_figures.py

## Data policy

- Included: inputs, OUTCAR.gz/EIGENVAL.gz for the HSE, band-path and ADP runs, the
  planar-average potential CSVs (LOCPOT_planar_average.csv), logs, failure records and the
  delivered verification tables/scripts (about 18 MB).
- Not included: POTCAR (not in the source archive either), the two 50% dense vasprun.xml
  and DOSCAR (already in the round-5 release asset/source), the 3D LOCPOT files (3.3 GB;
  replaced by planar averages in the source package), WAVECAR/CHGCAR/AECCAR/PROCAR.
- The delivered package (849 MB extracted, 68 MB zip) remains in the workspace as
  filling_stage3_20261221/.
