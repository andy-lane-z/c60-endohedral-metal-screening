# Round 5 results, 2026-12-18: filling series and transport stage 2

Two related parts of the 2026-12-18 delivery:

1. **Filling series** (filling_series_wechat_20261218): Ca and Ba at 25%, 50% and 75% filling
   of qHP. The 50% systems (Ca and Ba) are valid; the 25% and 75% runs failed and are kept
   only as records. Full report: **report/filling_series_2026-12-18.md**.
2. **Transport stage 2** (C60_archives (1).zip): HSE06 gaps of Ba/Ca/Sr@qHP, 36 ADP strain
   runs, a Boltztrap2 test, the qHP-pristine HSE failure and the old 25% filling failure.
   Full report: **report/transport_stage2_2026-12-18.md**.

## Key results - filling series

- **Ca 50% and Ba 50% are fully relaxed and electronically converged** (27/24 ionic steps,
  Fmax 0.0157/0.0167 eV/A; static and dense runs reached EDIFF, no SCF at NELM; 188 C-C bonds,
  cages intact; metal site unchanged from the 100% filling).
- **PBE band-edge energy difference: Ca 0.195170 eV, Ba 0.095601 eV** - exactly the preliminary
  numbers. Indirect: Ca VBM at (0.3125, 0, 0), CBM at (0, 0.4444, 0); Ba VBM at (0.5, 0, 0),
  CBM at (0, 0.4444, 0); direct at CBM 0.2015/0.1256 eV. The 8x6x1 static mesh gives
  0.1955/0.0955 eV, consistent within 0.0002 eV.
- **DOS is zero across the gap** (VBM+0.01 to CBM-0.01); integrated DOS constant at 490 e.
  The dense run (ISMEAR=-5) puts E_F at the VBM, so its N(E_F) is a tetrahedron-bin artefact;
  use the midgap (-1.8455/-1.7632 eV) or the 2_scf E_F (-1.8423/-1.7621 eV) for transport.
- **Gap closes monotonically with filling:** 0% 0.898 eV -> 50% Ca 0.195 / Ba 0.096 eV -> 100%
  Ca 0.040 / Ba 0.001 eV (PBE). HSE06 at 100%: Ca 0.327, Ba 0.203, Sr 0.247 eV; HSE at 50% is
  not yet run.
- **Failures (records only):** new 25% Ca/Ba failed at start (exit 127 in 3-4 s; no OUTCAR;
  MPI killed; rocm/3.3 module error); 75% Ca diverged (BRMIX, ~1e9 eV) and was cancelled after
  8:54; 75% Ba diverged then stopped with EDDDAV/ZHEGV (16 2 16) after 7:05; the old 25% batch
  diverged and was cancelled after 11.5 h. None is evidence of structural instability.

## Key results - transport stage 2

- **HSE06 gaps:** Ba 0.2026, Ca 0.3275, Sr 0.2471 eV (all direct at Gamma; PBE 0.0009/0.0396/
  0.0010). With HSE06, Ca/Sr/Ba@qHP are narrow-gap semiconductors, not semimetals.
- **qHP-pristine HSE failed** (exit 7, 57:49) with an mpirun bus error at DAV step 4; the
  INCAR now has the correct D3-HSE parameters (VDW_A1/A2/S8, AEXX). Not an input or physics
  failure; resubmit.
- **ADP strain runs:** 36/36 completed. Preliminary: C2D qHP 188.8/150.9 N/m, qTP2 144.8/
  150.3 N/m; E1(e)/E1(h) qHP -2.93/-1.00 (x), -2.99/-1.28 (y) eV; qTP2 -0.38/-3.10 (x),
  +2.72/-2.14 (y) eV. 300 K mobilities: qHP hole ~7-8e3 cm2/Vs (tau 1.8-3.7 ps); qTP2
  electron 1-2e4 (x)/1.1e3 (y), hole 1-1.6e3. **qHP electron values are unreliable**
  (m*_e(y) = 1476 m_e from a flat conduction band along Gamma-Y) - needs a band-path check.
- **Delivered adp_analysis.py fails** on the symmetry-reduced stage-1 dense EIGENVAL
  (73/144 k for qHP, 130/256 for qTP2); scripts/stage2/adp_analysis_tr.py adds the
  symmetry/TR image lookup and reproduces the analysis.
- **Boltztrap2 test** on qHP_pristine works (73 k, 427 star functions, 20 bands); S/sigma/PF
  table for 300-700 K and mu - EF in [-1.4, 1.4] eV; unscaled by tau.
- **Old 25% filling:** Ba/Ca 1_relax diverged after 11.5 h and were cancelled by the user.

## Contents

    report/filling_series_2026-12-18.md      filling series report
    report/transport_stage2_2026-12-18.md    transport stage-2 report
    data/filling_series.csv / .json / .md    filling results and table
    data/filling_dos_near_ef.csv             dense DOS of Ca50/Ba50 near midgap
    data/hse_gaps.csv / .md                  PBE and HSE gaps
    data/adp_summary.csv / .md               ADP parameters and 300 K mobilities
    data/adp_qHP_pristine.json, adp_qTP2_pristine.json   full ADP JSON (300-700 K)
    data/transport_stage2_jobs.csv, filling_jobs.csv, jobs_summary.md
    data/failure_records.json / .md          all failure records
    figures/fig1_gap_vs_filling.png
    figures/fig2_dos_filling.png
    figures/fig3_hse_vs_pbe.png
    figures/fig4_adp.png
    calculations/filling_50pct/<M>_qHP_50pct/<step>/    valid 50% runs
    calculations/filling_failures/{25pct_new,75pct}/... failure records
    calculations/transport_stage2/hse_gap/<system>/    HSE runs
    calculations/transport_stage2/adp_strain/<system>/<strain>/{1_relax,2_static}/  ADP runs
    calculations/transport_stage2/old_25pct/<M>_qHP_25pct/1_relax/  old 25% failure records
    scripts/stage2/                          delivered stage-2 scripts (ADP, Boltztrap2, Bader)
    scripts/stage2/adp_analysis_tr.py        ADP script with symmetry-image lookup
    scripts/analyze_round5.py                re-derives HSE/ADP/job/filling data
    scripts/make_round5_tables.py            re-renders the tables
    scripts/make_round5_figures.py           re-draws the figures
    audit/                                   delivered jobs/files lists, manifests, README notes
    docs/README_delivery.md                  provenance and what was omitted

## Reproduce

    cd round5_2026-12-18
    python scripts/analyze_round5.py
    python scripts/make_round5_tables.py
    python scripts/make_round5_figures.py

The ADP numbers are already in data/; to recompute them run scripts/stage2/adp_analysis_tr.py
on the extracted strain runs (requires the LOCPOT files, which are not mirrored).

## Data policy

- Included: inputs, POSCAR/CONTCAR, OSZICAR, OUTCAR.gz, EIGENVAL.gz, DYNMAT-free text files,
  logs, job tables and scripts (about 14 MB).
- Not included: POTCAR, LOCPOT (3.3 GB), CHGCAR/CHG, WAVECAR, DOSCAR (58 MB each), PROCAR,
  vasprun.xml (329 MB each for the 50% dense runs), PCDAT, backup directories.
- The 55 MB filling review package (with the 50% dense vasprun.xml for BoltzTraP2) is provided
  as a GitHub Release asset; the full transport stage-2 archive (1.04 GB tar.gz, 4.2 GB
  extracted) remains in the workspace.
  Release: https://github.com/andy-lane-z/c60-endohedral-metal-screening/releases/tag/round5-2026-12-18
