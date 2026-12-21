# Round 5a results, 2026-12-18: partial filling of Ca and Ba in qHP

**25%, 50% and 75% filling: the 50% structures are the first valid partial-filling results; the 25% and 75% runs failed and are retained only as records**

Version 1.0 — 18 December 2026

Related material: the transport stage-2 report from the same delivery in
[transport_stage2_2026-12-18.md](transport_stage2_2026-12-18.md); the transport stage-1 report in
../round4_2026-12-14/report/transport_stage1_2026-12-14.md; the 4d isolated report in
../round4_2026-12-14/report/4d_isolated_2026-12-14.md.

---

## 0. Summary

The 2026-12-18 filling-series package contains 18 calculations: Ca and Ba at 25%, 50% and
75% filling of the qHP network, each with 1_relax, 2_scf and 3_dense_dos_boltztrap. Six runs
are valid: **Ca 50% and Ba 50%, all three steps**. The 25% runs failed at start, the 75% runs
diverged electronically, and the earlier 25% batch in the transport stage-2 archive also
diverged and was cancelled. No invalid run is used as a result.

**Key results:**

1. **The 50% structures are fully relaxed and electronically converged.** Ca 50%: 27 ionic
   steps, Fmax 0.0157 eV/A, in-plane stress -0.05/0.00 kB; Ba 50%: 24 steps, Fmax 0.0167 eV/A,
   stress 0.09/0.03 kB. Both static and dense runs reached EDIFF without SCF at NELM and ended
   normally. The cages are intact (188 C-C bonds, 16 four-coordinated carbons, longest bond
   1.620/1.626 A) and the metal sits in the same local environment as at 100% filling
   (Ca 1.079 A off-centre, M-C 2.428 A; Ba 0.728 A, M-C 2.906 A).
2. **The PBE band-edge energy difference is 0.195170 eV for Ca 50% and 0.095601 eV for Ba 50%.**
   These are exactly the numbers reported by the preliminary recomputation. They are indirect
   differences on the 16x9x1 dense mesh: Ca VBM at (0.3125, 0, 0) and CBM at (0, 0.4444, 0);
   Ba VBM at (0.5, 0, 0) and CBM at (0, 0.4444, 0). The direct differences at the CBM k-point
   are 0.201515 eV (Ca) and 0.125648 eV (Ba).
3. **Two independent k-meshes agree.** The coarser 8x6x1 static mesh (26 irreducible k-points)
   gives 0.1955 eV (Ca) and 0.0955 eV (Ba), within 0.0002 eV of the dense result. The dense DOS
   is zero throughout the gap (maximum DOS 0 between VBM+0.01 and CBM-0.01 eV; integrated DOS
   constant at 490 electrons), so the gap is not a single-point artefact of the dense run.
4. **The gap closes monotonically with filling.** PBE gap: 0% (pristine qHP) 0.898 eV; 50%:
   Ca 0.195 eV, Ba 0.096 eV; 100%: Ca 0.040 eV, Ba 0.001 eV. At HSE06 the 100% gaps open to
   0.203-0.327 eV; HSE for the 50% structures has not been run.
5. **One careful point about the dense run's Fermi level.** The ISMEAR = -5 dense run places
   E_F at the VBM (-1.9366/-1.8059 eV), which produces a large apparent N(E_F) from the
   tetrahedron VBM bin. The physical Fermi level is at the midgap (-1.8455/-1.7632 eV; the
   2_scf values are -1.8423/-1.7621 eV), where the DOS is exactly zero. Transport post-processing
   must use a chemical potential in the gap, not the dense-run E_F.
6. **Failures (records only, not results):** both 25% runs failed at start (exit 127 within
   3-4 s; no OUTCAR; MPI ranks killed, rocm/3.3 module error); Ca 75% diverged electronically
   and was manually cancelled after 8:54; Ba 75% diverged and then stopped with
   EDDDAV/ZHEGV returncode 16 2 16 after 7:05; the old 25% batch (transport stage 2 archive)
   diverged with BRMIX and was cancelled after 11.5 h. None of these is evidence of structural
   instability.

---

## 1. Calculations and status

The filling is defined relative to the full filling (1 metal per cage, 2 metals per 2-cage
primitive qHP cell): 25% = 1 metal per 4 cages (2x1 supercell, 241 atoms), 50% = 1 metal per
2 cages (primitive cell, 121 atoms), 75% = 3 metals per 4 cages (2x1 supercell, 243 atoms).
Starting structures were generated from the relaxed full-filling networks by removing metals
(make_partial_filling.py). All runs use PBE + D3(BJ), ISPIN = 1, the same 25 A vacuum and the
same k-meshes as the rest of the project.

| Filling | Cell | k relax / scf / dense | Ca | Ba |
|---|---|---|---|---|
| 25% | 2x1, 241 atoms | 2x3x1 / 4x6x1 / 8x9x1 | FAILED at start | FAILED at start |
| 50% | primitive, 121 atoms | 4x3x1 / 8x6x1 / 16x9x1 | COMPLETED | COMPLETED |
| 75% | 2x1, 243 atoms | 2x3x1 / 4x6x1 / 8x9x1 | CANCELLED (diverged) | FAILED (diverged) |

| System | status | PBE gap (eV) | direct (eV) | VBM (eV) | CBM (eV) | midgap (eV) | nk | relax steps | Fmax (eV/A) | cell a/b (A) | metal disp (A) | M-C min (A) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Ca_qHP_50pct | valid | 0.1952 | 0.2015 | -1.9431 | -1.7479 | -1.8455 | 73 | 27 | 0.0157 | 9.157/15.899 | 1.079 | 2.428 |
| Ba_qHP_50pct | valid | 0.0956 | 0.1256 | -1.8110 | -1.7154 | -1.7632 | 73 | 24 | 0.0167 | 9.159/15.921 | 0.728 | 2.906 |
| Ca_qHP_100pct | valid (round 4) | 0.0396 | 0.0396 | -1.7477 | -1.7081 | -1.7279 | 160 | n/a | n/a | n/a/n/a | n/a | n/a |
| Ba_qHP_100pct | valid (round 4) | 0.0009 | 0.0009 | -1.6193 | -1.6183 | -1.6188 | 160 | n/a | n/a | n/a/n/a | n/a | n/a |
| qHP_pristine_0pct | valid (round 4) | 0.8980 | 0.8981 | -2.5656 | -1.6676 | -2.1166 | 160 | n/a | n/a | n/a/n/a | n/a | n/a |

*Table 1. Valid filling-series results. The 100% and 0% rows are taken from round 4
(transport stage 1) for comparison.*

| System | stage | status | evidence |
|---|---|---|---|
| qHP_pristine_HSE | hse_gap | FAILED (exit 7) | mpirun bus error after DAV step 4; OUTCAR truncated at 57 KB; module rocm/3.3 warning in err |
| Ca_qHP_25pct | 1_relax | FAILED at start (exit 127, 3-4 s) | no OUTCAR/CONTCAR; MPI ranks killed (SIGTERM/SIGKILL), rc 139; Ca err: rocm/3.3 module missing |
| Ba_qHP_25pct | 1_relax | FAILED at start (exit 127, 3-4 s) | no OUTCAR/CONTCAR; MPI ranks killed (SIGTERM/SIGKILL), rc 139; Ca err: rocm/3.3 module missing |
| Ca_qHP_75pct | 1_relax | CANCELLED by user after divergence | electronic divergence (BRMIX very serious problems, energies ~1e9 eV); manually cancelled after 8:54 |
| Ba_qHP_75pct | 1_relax | FAILED (exit 1) after divergence | electronic divergence then EDDDAV/ZHEGV returncode 16 2 16; VASP refused to continue |
| Ba_qHP_25pct_old | 1_relax | CANCELLED by user after divergence (11.5 h) | BRMIX very serious problems, energies ~1e9 eV, charge density oscillating 615-685 |
| Ca_qHP_25pct_old | 1_relax | CANCELLED by user after divergence (11.5 h) | BRMIX very serious problems, energies ~1e9 eV, charge density oscillating 615-685 |

*Table 2. Failure records retained for the filling series and the old 25% batch. The logs are
in calculations/filling_failures/ and calculations/transport_stage2/old_25pct/.*

---

## 2. Verification of the 50% results

### 2.1 Geometry

Both 50% cells relax to a = 9.157 A (Ca) / 9.159 A (Ba), b = 15.899 / 15.921 A, c = 25.000 A
(compared with 9.176/15.962 A at 100% Ca and 9.179/15.984 A at 100% Ba). Removing one of the
two metals contracts the 2D cell by about 0.2-0.4 percent. The carbon framework keeps 188 C-C
bonds and 16 four-coordinated carbons; the longest bond is 1.620 A (Ca) / 1.626 A (Ba); the
metal remains inside its cage.

The metal displacement and M-C distance are essentially identical to the full-filling values
(Ca 1.079 A / 2.428 A at 50% versus 1.076 A / 2.427 A at 100%; Ba 0.728 A / 2.906 A versus
0.727 A / 2.906 A). Removing the second metal therefore changes the cell and the band filling
but not the local metal-cage geometry.

### 2.2 Band-edge energy difference and DOS

![Figure 1](../figures/fig1_gap_vs_filling.png)

*Figure 1. PBE band-edge energy difference of Ca and Ba in qHP versus filling. Filled symbols:
this work (50%) and round 4 (0%, 100%). Open diamonds: HSE06 at 100%. The 25% and 75% runs
failed and have no point.*

| Quantity | Ca 50% | Ba 50% |
|---|---|---|
| 2_scf gap, 8x6x1, 26 k (eV) | 0.1955 | 0.0955 |
| 3_dense gap, 16x9x1, 73 k (eV) | **0.195170** | **0.095601** |
| direct at CBM k (eV) | 0.201515 | 0.125648 |
| VBM k (fractional) | (0.3125, 0, 0) | (0.5, 0, 0) |
| CBM k (fractional) | (0, 0.4444, 0) | (0, 0.4444, 0) |
| midgap (eV) | -1.8455 | -1.7632 |
| 2_scf E_F (eV) | -1.8423 | -1.7621 |
| dense-run E_F (eV) | -1.9366 | -1.8059 |
| DOS in gap (VBM+0.01 to CBM-0.01) | 0 | 0 |
| dense-run N(E_F) (state/eV/cell) | 0 at midgap | 0 at midgap |

The two band-edge values reproduce the preliminary numbers to six decimals (0.195170 and
0.095601 eV). The 8x6x1 and 16x9x1 meshes are commensurate and the agreement between them shows
that the sampling is stable; the DOS is zero across the gap interior and the integrated DOS is
constant at 490 electrons. The gap is indirect in both systems: the VBM and CBM are at
different k-points, and the direct difference at the CBM is larger (0.202/0.126 eV).

**Fermi-level caveat.** The 3_dense run uses ISMEAR = -5 (tetrahedron). For an insulator VASP
places the dense-run E_F at the VBM (here -1.9366 eV for Ca and -1.8059 eV for Ba). The
tetrahedron DOS has a single saturated bin at the VBM (149.7 states/eV at -1.940 eV for Ca),
and interpolating at that E_F gives N(E_F) = 110 (Ca) / 50 (Ba), which is an artefact of the
bin, not a metallic state. At the midgap the DOS is exactly 0; the 2_scf E_F is close to the
midgap (-1.8423/-1.7621 eV). Any Boltztrap post-processing of the 50% systems should use a
chemical potential in the gap (the 2_scf E_F or the midgap), or scan mu across the gap.

![Figure 2](../figures/fig2_dos_filling.png)

*Figure 2. Dense-k total DOS aligned at the midgap for 0% (pristine, dotted), 50% (full) and
100% (dashed). The gap closes from 0.898 eV at 0% to 0.195/0.096 eV at 50% and to 0.040/0.001 eV
at 100%.*

### 2.3 Comparison with HSE

At 100% filling HSE06 opens the gaps to 0.203 eV (Ba), 0.327 eV (Ca) and 0.247 eV (Sr)
(Table 3 of the transport stage-2 report). The 50% systems have not been run at HSE; the PBE
gaps 0.195/0.096 eV are expected to increase by a similar amount (roughly +0.2 to +0.3 eV).
This should be checked before the 50% systems are classified as narrow-gap semiconductors or
semimetals.

---

## 3. Why the 25% and 75% runs failed

- **25% (new batch, both Ca and Ba):** jobs failed within 3-4 s with exit 127. There is no
  OUTCAR and no CONTCAR. vasp.log shows MPI ranks killed by SIGTERM/SIGKILL (a segfault, rc 139
  after the killed ranks) and the error log contains "Cannot open file
  '/opt/hpc/software/modules/compiler/rocm/3.3'". This is a launch/environment failure, not a
  property of the structure.
- **75% Ca:** the electronic loop diverged (energies around -1e9 eV, "BRMIX: very serious
  problems", charge density oscillating); the run was cancelled by the user after 8:54 h; the
  OUTCAR contains "****" for the free energy at the end.
- **75% Ba:** the same divergence, then VASP stopped with "Error EDDDAV: Call to ZHEGV failed.
  Returncode = 16 2 16" after 7:05 h.
- **Old 25% batch (in the transport stage-2 archive):** Ba25/Ca25 1_relax ran 11.5 h, the
  energies diverged to about -3e9 eV with the same BRMIX messages, and the jobs were cancelled
  by the user; all downstream steps were cancelled.

The 25% and 75% failures are records of electronic/launch problems. They do not show that
these filling fractions are structurally unstable; the 25% and 75% points of the gap-versus-
filling curve are simply missing.

---

## 4. What this establishes, and what it does not

**Establishes:**

1. Ca 50% and Ba 50% are fully relaxed and electronically converged at PBE; the cages are
   intact and the metal site is unchanged from the full filling.
2. The PBE band-edge energy differences of the 50% systems are 0.195170 eV (Ca) and
   0.095601 eV (Ba), confirmed by two k-meshes and by the dense DOS.
3. The PBE gap closes monotonically with filling: 0.898 eV (0%) -> 0.195/0.096 eV (50%) ->
   0.040/0.001 eV (100%).
4. The dense-run E_F of the 50% systems is at the VBM, not in the gap; the gap DOS is zero.
5. The 25% (new and old) and 75% failures are launch/electronic failures, not structural
   results.

**Does not establish:**

1. **A converged band gap of the 50% systems.** The band edges come from two sampled k-meshes,
   not from a band path; an un-sampled k-point could give a smaller indirect gap. A band
   structure along Gamma-X-M-Gamma and a denser mesh are needed.
2. **The 25% and 75% points.** No valid relaxation or electronic structure at those fillings.
3. **HSE gaps of the 50% systems** (not run).
4. **Any transport property of the 50% systems.** No Boltztrap/ADP calculation has been done
   for them yet; only the dense DOS and vasprun.xml are available.
5. **The effect of metal ordering at 50%.** The 50% primitive cell has one metal in one of the
   two cages; the alternative arrangement (2x1 supercell with two metals in the same column) is
   not in this package.
6. **Temperature or anharmonic effects.**

---

## 5. Caveats

1. **PBE sampling.** The band edges are sampled, not a converged band structure. The 16x9x1
   and 8x6x1 results agree, but both meshes are commensurate; an un-sampled k-point could lower
   the indirect gap.
2. **DOS artefact.** The dense-run E_F sits at the VBM and N(E_F) from the tetrahedron bin is
   meaningless; use the midgap or 2_scf E_F for transport.
3. **No HSE at 50%.** The 100% HSE gaps are 0.20-0.33 eV; the 50% PBE gaps are of the same
   order, so HSE is needed to decide whether the 50% systems are semiconductors or semimetals.
4. **0 K, non-magnetic (ISPIN = 1), scalar-relativistic.**
5. **Single metal arrangement** (one metal in one of the two cages).
6. **25% and 75% missing.**

---

## 6. Next steps

1. **Band structure for Ca 50% and Ba 50%** along Gamma-X-M-Gamma (and the M-K direction) to
   confirm the indirect gap and locate the true VBM/CBM; then recompute the gap.
2. **HSE06 for Ca 50% and Ba 50%** (same recipe as the 100% HSE: AEXX 0.25, VDW_A1/A2/S8,
   4x3x1 or denser).
3. **Rerun the 25% and 75% points** with the launch environment fixed and a more robust SCF:
   ALGO = All, AMIX/BMIX adjustments, a smaller SIGMA or fixed occupations, possibly starting
   from the 50% or 100% charge density. The 25% is n-type and the 75% is p-type; together with
   the 50% they complete the filling curve.
4. **Transport for the 50% systems:** use the dense vasprun.xml with Boltztrap2 (the 55 MB
   review package retains it) and a chemical potential in the gap; ADP/mobility requires
   strained runs for the 50% structures, which are not in this delivery.
5. **Check the metal ordering at 50%** (2x1 supercell with two metals in the same column) if
   the ordering energy is of interest.

---

## 7. Data and reproduction

    round5_2026-12-18/
        report/filling_series_2026-12-18.md       this document
        data/filling_series.csv / .json            filling results (5 rows: 50%, 100%, 0%)
        data/filling_series.md                     Table 1, generated
        data/filling_dos_near_ef.csv               dense DOS of Ca50/Ba50 near midgap
        data/failure_records.json / .md            failure records (25%, 75%, old 25%, qHP HSE)
        data/filling_jobs.csv                      job table of the filling archive
        figures/fig1_gap_vs_filling.png
        figures/fig2_dos_filling.png
        calculations/filling_50pct/<M>_qHP_50pct/<step>/   inputs, CONTCAR, OSZICAR,
                                                           OUTCAR.gz, EIGENVAL.gz, logs
        calculations/filling_failures/{25pct_new,75pct}/...  failure records (no valid output)
        scripts/analyze_round5.py                  re-derives the data
        scripts/make_round5_tables.py              re-renders the tables
        scripts/make_round5_figures.py             re-draws the figures

Reproduce with:

    cd round5_2026-12-18
    python scripts/analyze_round5.py
    python scripts/make_round5_tables.py
    python scripts/make_round5_figures.py

The script reads the curated OUTCAR/EIGENVAL files and, for the DOS curve, the raw DOSCAR from
the extracted delivery (pass --raw-f if it is elsewhere). The raw DOSCAR (58 MB each), vasprun.xml
(329 MB each), PROCAR and CHGCAR are not mirrored in the repository; the full 55 MB review
package (which keeps the 50% dense vasprun.xml for BoltzTraP2) is provided as a Release asset:
https://github.com/andy-lane-z/c60-endohedral-metal-screening/releases/tag/round5-2026-12-18

---

## Appendix A - filling table

| System | status | PBE gap (eV) | direct (eV) | VBM (eV) | CBM (eV) | midgap (eV) | nk | relax steps | Fmax (eV/A) | cell a/b (A) | metal disp (A) | M-C min (A) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Ca_qHP_50pct | valid | 0.1952 | 0.2015 | -1.9431 | -1.7479 | -1.8455 | 73 | 27 | 0.0157 | 9.157/15.899 | 1.079 | 2.428 |
| Ba_qHP_50pct | valid | 0.0956 | 0.1256 | -1.8110 | -1.7154 | -1.7632 | 73 | 24 | 0.0167 | 9.159/15.921 | 0.728 | 2.906 |
| Ca_qHP_100pct | valid (round 4) | 0.0396 | 0.0396 | -1.7477 | -1.7081 | -1.7279 | 160 | n/a | n/a | n/a/n/a | n/a | n/a |
| Ba_qHP_100pct | valid (round 4) | 0.0009 | 0.0009 | -1.6193 | -1.6183 | -1.6188 | 160 | n/a | n/a | n/a/n/a | n/a | n/a |
| qHP_pristine_0pct | valid (round 4) | 0.8980 | 0.8981 | -2.5656 | -1.6676 | -2.1166 | 160 | n/a | n/a | n/a/n/a | n/a | n/a |

---

## Appendix B - failure records

| System | stage | status | evidence |
|---|---|---|---|
| qHP_pristine_HSE | hse_gap | FAILED (exit 7) | mpirun bus error after DAV step 4; OUTCAR truncated at 57 KB; module rocm/3.3 warning in err |
| Ca_qHP_25pct | 1_relax | FAILED at start (exit 127, 3-4 s) | no OUTCAR/CONTCAR; MPI ranks killed (SIGTERM/SIGKILL), rc 139; Ca err: rocm/3.3 module missing |
| Ba_qHP_25pct | 1_relax | FAILED at start (exit 127, 3-4 s) | no OUTCAR/CONTCAR; MPI ranks killed (SIGTERM/SIGKILL), rc 139; Ca err: rocm/3.3 module missing |
| Ca_qHP_75pct | 1_relax | CANCELLED by user after divergence | electronic divergence (BRMIX very serious problems, energies ~1e9 eV); manually cancelled after 8:54 |
| Ba_qHP_75pct | 1_relax | FAILED (exit 1) after divergence | electronic divergence then EDDDAV/ZHEGV returncode 16 2 16; VASP refused to continue |
| Ba_qHP_25pct_old | 1_relax | CANCELLED by user after divergence (11.5 h) | BRMIX very serious problems, energies ~1e9 eV, charge density oscillating 615-685 |
| Ca_qHP_25pct_old | 1_relax | CANCELLED by user after divergence (11.5 h) | BRMIX very serious problems, energies ~1e9 eV, charge density oscillating 615-685 |

---

## Appendix C - definitions

- **Filling:** fraction of the metal sites occupied relative to the full filling (1 metal per
  cage); 50% = 1 metal per 2-cage primitive qHP cell.
- **Band-edge energy difference:** CBM_min - VBM_max over the sampled k-points of the dense
  PBE mesh. It is an upper bound to the true indirect gap; the direct difference at the CBM
  k-point is reported separately.
- **Midgap:** (VBM + CBM)/2; used as the physical Fermi level in the gap.
