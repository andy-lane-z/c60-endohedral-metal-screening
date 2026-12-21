# Round 6 results, 2026-12-21: filling stage 3 verification

**HSE06 gaps of pure qHP and of the 50% Ca/Ba structures, the Ba 50% band path, full-fill Ca/Ba ADP strains, and the 25%/75% rerun records**

Version 1.0 — 21 December 2026

Related material: the filling-series report in
../round5_2026-12-18/report/filling_series_2026-12-18.md; the transport stage-2 report in
../round5_2026-12-18/report/transport_stage2_2026-12-18.md; the 50% PBE results in
../round5_2026-12-18/report/.

---

## 0. Summary

The 2026-12-21 delivery is a reviewed, trimmed package (849 MB extracted; source archive
filling_stage3_results_20261221_131410.tar.gz) covering the filling series and the new
transport stage-3 calculations. It contains 74 run directories: 47 with a normal end and
the EDIFF marker, 20 with a converged ionic relaxation, and 0 electronic-convergence
warnings. The new valid results are:

1. **HSE06 gaps:** pure qHP **1.467512 eV** (direct at Gamma); Ca 50% **0.509567 eV**
   (indirect; VBM at (0, 1/3, 0), CBM at Gamma); Ba 50% **0.378063 eV** (indirect; VBM at
   (1/4, 0, 0), CBM at Gamma). All three runs converged in the CGA loop (18/22/20 cycles),
   reached EDIFF, ended with "General timing", and have 0 SCF warnings.
2. **Ba 50% band path (Gamma-X-U-Y-Gamma, 160 k-points): PBE gap 0.095516 eV**
   (VBM at X, CBM at Y; direct 0.125648 eV). This agrees with the 16x9x1 dense value
   0.095601 eV to 0.000085 eV. The old bands_50pct Ba/Ca jobs were OOM-killed; the Ba retry
   (bands_retry_mem180G) succeeded, the Ca path is still missing.
3. **The gap keeps closing with filling.** PBE: 0% 0.898 -> 50% Ca 0.195 / Ba 0.096 ->
   100% Ca 0.040 / Ba 0.001 eV. HSE06: 0% 1.468 -> 50% Ca 0.510 / Ba 0.378 -> 100% Ca 0.327
   / Ba 0.203 eV (Sr 100% 0.247 eV). The 50% HSE gaps are clearly larger than the PBE dense
   values, but the two use different k-meshes (4x3x1 vs 16x9x1), so the difference is not a
   pure functional shift.
4. **Full-fill Ca/Ba ADP strain runs:** 18/18 relaxations completed, 17/18 static runs
   completed; the Ca y+1.0% static run (job 30477680) failed in 4 s with exit 127 and no
   OUTCAR. Verified C2D from the 5-point quadratic fits: **Ba x 192.94 N/m, Ba y 147.88 N/m,
   Ca x 183.30 N/m** (energy R2 = 0.995/0.987/1.000). Ca y cannot be fitted (4/5 points).
   The band-edge linear fits are good for Ca x (R2 = 0.950 hole, 0.993 electron) but poor
   for Ba (x electron 0.454; y hole 0.210; y electron 0.654) and must be checked before
   any mobility or transport claim. No final effective masses, mobilities, relaxation times
   or ZT are computed in this package.
5. **25%/75% rerun:** all four relaxations (Ba25, Ca25, Ba75, Ca75) diverged in the first
   ionic step (energies ~10^9 eV) and were cancelled on 2026-12-19T15:12:33 after 7-9 h.
   Downstream steps were not run. These are records only; they are not evidence of
   structural instability.

The round-5 open items are partly resolved: the qHP-pristine HSE run now succeeded, the
50% Ca/Ba HSE gaps and the Ba 50% band path are available. Still missing: the Ca 50% band
path, the Ca full-fill y+1% static point, and a validated Ba ADP fit.

---

## 1. Package and verification

Source: filling_stage3_results_20261221_131410.tar.gz (sources: transport_stage3_checked_20261218
and filling_series_submit_20261217). Excluded from the source archive: WAVECAR, CHGCAR, CHG,
AECCAR0/1/2, PROCAR, POTCAR. In the review package the 17 three-dimensional LOCPOT files were
replaced by planar-average CSVs (LOCPOT_planar_average.csv), two over-10-MiB logs were cut to
the first 256 KiB + last 1 MiB (marked in the excerpt), and 53 redundant non-dense vasprun.xml
files were omitted. The two 50% dense vasprun.xml files are kept for BoltzTraP2.

| Check | Result |
|---|---|
| run directories in 运行状态核查.csv | 74 |
| normal end + EDIFF marker | 47 |
| ionic convergence ("reached required accuracy") | 20 |
| electronic-convergence warnings | 0 (55 runs with OUTCAR; 19 have no OUTCAR) |
| HSE runs (qHP, Ca50, Ba50) | 3/3 normal, EDIFF, 0 warnings |
| Ba50 band path retry | normal, EDIFF, 160 k-points |
| full-fill ADP relaxations | 18/18 completed |
| full-fill ADP statics | 17/18 completed (Ca y+1.0% missing) |
| 25%/75% rerun | 4/4 diverged and cancelled |

The delivered recompute script (scripts/复算带隙与应变.py) was re-run independently: the
band edges and the ADP fits below reproduce the delivered 带隙与带边核查.csv and
应变数据与初步拟合.json exactly.

---

## 2. Band gaps: PBE dense, PBE path and HSE06

| System | filling | method | gap (eV) | direct (eV) | VBM (eV) | CBM (eV) | k-points | E_F (eV) | status |
|---|---|---|---|---|---|---|---|---|---|
| qHP_pristine_0pct | 0% | PBE dense | 0.8980 | 0.8981 | -2.5656 | -1.6676 | 160 | -2.4174 | valid |
| Ca_qHP_50pct | 50% | PBE dense | 0.1952 | 0.2015 | -1.9431 | -1.7479 | 73 | -1.8423 | valid |
| Ba_qHP_50pct | 50% | PBE dense | 0.0956 | 0.1256 | -1.8110 | -1.7154 | 73 | -1.7621 | valid |
| Ca_qHP_100pct | 100% | PBE dense | 0.0396 | 0.0396 | -1.7477 | -1.7081 | 160 | -1.7266 | valid |
| Ba_qHP_100pct | 100% | PBE dense | 0.0009 | 0.0009 | -1.6193 | -1.6183 | 160 | -1.6227 | valid |
| Sr_qHP_100pct | 100% | PBE dense | 0.0010 | n/a | n/a | n/a | n/a | n/a | valid (round 5) |
| qHP_pristine | 0% | HSE06 | 1.4675 | 1.4675 | -2.9512 | -1.4837 | 7 | -2.8065 | valid |
| Ca_qHP_50pct | 50% | HSE06 | 0.5096 | 0.5118 | -2.1171 | -1.6076 | 7 | -1.8674 | valid |
| Ba_qHP_50pct | 50% | HSE06 | 0.3781 | 0.3817 | -1.9575 | -1.5795 | 7 | -1.7692 | valid |
| Ca_qHP_100pct | 100% | HSE06 | 0.3275 | 0.3275 | -1.9124 | -1.5849 | 7 | -1.7619 | valid (round 5) |
| Ba_qHP_100pct | 100% | HSE06 | 0.2026 | 0.2026 | -1.7285 | -1.5259 | 7 | -1.6129 | valid (round 5) |
| Sr_qHP_100pct | 100% | HSE06 | 0.2471 | 0.2471 | -1.8043 | -1.5572 | 7 | -1.6755 | valid (round 5) |
| Ba_qHP_50pct | 50% | PBE path | 0.0955 | 0.1256 | -1.8110 | -1.7154 | 160 | -1.7632 | valid |
| Ca_qHP_50pct | 50% | PBE path | n/a | n/a | n/a | n/a | n/a | n/a | missing (old bands_50pct OOM) |

*Table 1. Gap comparison. PBE dense values are from round 5 (16x9x1, 73 k-points for the
50% cells; 160 k-points for the 0%/100% cells); the Ba 50% path is Gamma-X-U-Y-Gamma with
160 k-points; HSE06 values are 4x3x1 with 7 irreducible k-points. "direct" is the minimum
direct separation at the same k-point.*

| System | HSE gap (eV) | direct (eV) | VBM (eV) | CBM (eV) | VBM k | CBM k | E_F (eV) | E0 (eV) | k-points | CGA | normal | SCF marker | warnings |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| qHP_pristine | 1.467512 | 1.467512 | -2.9512 | -1.4837 | [0.0, 0.0, 0.0] | [0.0, 0.0, 0.0] | -2.8065 | -1233.6178 | 7 | 18 | True | True | 0 |
| Ca_qHP_50pct | 0.509567 | 0.511849 | -2.1171 | -1.6076 | [0.0, 0.3333, 0.0] | [0.0, 0.0, 0.0] | -1.8674 | -1236.8703 | 7 | 22 | True | True | 0 |
| Ba_qHP_50pct | 0.378063 | 0.381656 | -1.9575 | -1.5795 | [0.25, -0.0, 0.0] | [0.0, 0.0, 0.0] | -1.7692 | -1237.7682 | 7 | 20 | True | True | 0 |

*Table 2. HSE06 runs of this round. E0 is the final energy(sigma->0) (HSE+D3); CGA is the
number of self-consistent CGA iterations.*

![Figure 1](../figures/fig1_gap_vs_filling_pbe_hse.png)

*Figure 1. Left: PBE band-edge energy difference versus filling (Ba 50% path as an open
circle). Right: HSE06 gaps at 0%, 50% and 100% filling. The 25% and 75% points are missing
because the relaxations diverged.*

### 2.1 HSE06

- **Pure qHP: 1.467512 eV, direct at Gamma** (VBM -2.9512, CBM -1.4837, E_F -2.8065 eV).
  This is the run that failed in round 5 with an mpirun bus error; the INCAR is the same
  (AEXX 0.25, HFSCREEN 0.2, VDW_A1/A2/S8, EDIFF 1E-6) and it now converged.
- **Ca 50%: 0.509567 eV, indirect** (VBM at (0, 1/3, 0), CBM at Gamma, direct 0.511849 eV;
  E_F -1.8674 eV, midgap -1.8624 eV).
- **Ba 50%: 0.378063 eV, indirect** (VBM at (1/4, 0, 0), CBM at Gamma, direct 0.381656 eV;
  E_F -1.7692 eV, midgap -1.7685 eV).

In all three cases E_F lies in the gap (within 0.01 eV of the midgap for the 50% systems,
0.145 eV above the VBM for pure qHP). The 50% HSE gaps are larger than the PBE dense gaps
(0.510 vs 0.195 eV for Ca; 0.378 vs 0.096 eV for Ba), but the HSE k-mesh (4x3x1) is much
coarser than the PBE dense mesh (16x9x1); the numbers cannot be compared as a pure
functional shift. The HSE gaps are also **indirect** (VBM at a non-Gamma k-point), whereas
the 100% HSE gaps were found direct at Gamma on the same 4x3x1 mesh (Ba 0.203, Ca 0.327,
Sr 0.247 eV) - a denser HSE mesh may move the band edges.

### 2.2 Ba 50% band path

![Figure 3](../figures/fig3_bandpath_Ba50.png)

*Figure 3. Ba 50% PBE band structure along Gamma-X-U-Y-Gamma (160 k-points, bands near the
gap, E - E_F). VBM at X, CBM at Y, gap 0.0955 eV.*

The path (40 points per segment, Gamma-X-U-Y-Gamma) gives VBM at X (0.5, 0, 0) and CBM at
Y (0, 0.5, 0), gap 0.095516 eV, direct 0.125648 eV, E_F -1.7632 eV. The 16x9x1 dense mesh
gave 0.095601 eV with CBM at (0, 0.4444, 0) and VBM at X; the two agree to 0.085 meV. The
dense CBM at ky = 0.4444 is close to, but not exactly at, Y (ky = 0.5); Y should not be
taken as a converged global CBM without a denser path.

The **Ca 50% path is still missing**: both old bands_50pct jobs (30463573 Ba, 30463575 Ca)
were OOM-killed (4 and 5 oom_kill events); the Ba retry succeeded with the 180 GB
memory setting, while a Ca retry has not been run.

### 2.3 Gap trend vs filling

| filling | PBE dense (Ca / Ba) | PBE path (Ca / Ba) | HSE06 (Ca / Ba) |
|---|---|---|---|
| 0% (qHP) | 0.898 | - | 1.468 |
| 50% | 0.195 / 0.096 | missing / 0.0955 | 0.510 / 0.378 |
| 100% | 0.040 / 0.001 | - | 0.327 / 0.203 (Sr 0.247) |

Both PBE and HSE gaps decrease monotonically with filling. At HSE06 the 100% systems are
narrow-gap semiconductors (0.20-0.33 eV); the 50% systems are wider (0.38-0.51 eV) and pure
qHP is 1.47 eV. The 25% and 75% points remain unknown because of the divergence.

---

## 3. ADP strain runs of the full-fill Ca/Ba networks

The 18 relaxations and 17 static calculations are for the 100% filled Ca@qHP and Ba@qHP
cells (not the pristine networks of round 5). The static runs give total energy, band edges
and the planar-averaged potential along c; the vacuum reference is the maximum of the
planar average. The 17 points and the fits are in data/adp_points_stage3.csv and
data/adp_fits_stage3.csv.

| System | axis | C2D (N/m) | energy R2 | hole E1 (eV) | hole R2 | electron E1 (eV) | electron R2 | points | status |
|---|---|---|---|---|---|---|---|---|---|
| Ba_qHP | x | 192.94 | 0.9948 | 0.144 | 0.884 | -0.052 | 0.454 | 5 | preliminary; mass/applicability not evaluated |
| Ba_qHP | y | 147.88 | 0.9874 | -0.178 | 0.210 | -0.292 | 0.654 | 5 | preliminary; mass/applicability not evaluated |
| Ca_qHP | x | 183.30 | 1.0000 | -0.509 | 0.950 | -0.478 | 0.993 | 5 | preliminary; mass/applicability not evaluated |
| Ca_qHP | y | n/a | n/a | n/a | n/a | n/a | n/a | 4 | INCOMPLETE: 4/5 static points; no final fit |

*Table 3. C2D and deformation potentials from the 17 static points, recomputed from the
delivered 应变数据与初步拟合.json (matches the delivered fits exactly). R2 is the fit
quality; the Ba band-edge fits are poor.*

![Figure 2](../figures/fig2_adp_strain_fits.png)

*Figure 2. Top: total energy versus strain (quadratic fit, C2D and energy R2). Bottom: band
edges relative to vacuum (linear fit, E1 and R2). The Ca y column has only 4 of 5 points
(the +1% static is missing); the Ba band-edge R2 values are low.*

**C2D (energy curvature, reliable):** Ba x 192.94 N/m, Ba y 147.88 N/m, Ca x 183.30 N/m;
the energy R2 values are 0.995, 0.987 and 1.000. Ca y is not fitted (4/5 points: y_m1.0,
y_m0.5, eps_0, y_p0.5). The values are consistent with the round-5 pristine qHP
188.8/150.9 N/m.

**Deformation potentials (band-edge slopes, mixed quality):**
- Ca x: E1(h) = -0.509 eV (R2 0.950), E1(e) = -0.478 eV (R2 0.993) - usable.
- Ba x: E1(h) = +0.144 eV (R2 0.884), E1(e) = -0.052 eV (R2 0.454) - electron fit poor.
- Ba y: E1(h) = -0.178 eV (R2 0.210), E1(e) = -0.292 eV (R2 0.654) - hole fit very poor.
- Ca y: not fitted.

The low Ba R2 values mean the band-edge-versus-strain slopes (and hence any Ba deformation
potential or mobility) are not reliable yet. Possible causes (to check): the vacuum
reference, switching of the band-edge branch between k-points/strain, the small energy
differences (the Ba 50% gap is small; for the 100% Ba system the PBE gap is only 0.001 eV,
so the "band edge" is ambiguous), and the +/-1% strain range. No effective masses,
mobilities, relaxation times or ZT were computed in this package.

**Missing point:** Ca_qHP/y_p1.0pct/2_static (job 30477680) failed in 4 s with exit 127 and
no OUTCAR; the reason is not in the package (empty err/out). The 18 relaxations are all
present and completed.

---

## 4. 25%/75% rerun and failure records

| System | job | status | evidence |
|---|---|---|---|
| Ba_qHP_25pct (s3 rerun) | 30463582 | CANCELLED by user after divergence (9:13) | SCF energies ~1e9 eV; canceled 2026-12-19T15:12:33 |
| Ca_qHP_25pct (s3 rerun) | 30463583 | CANCELLED by user after divergence (8:01) | SCF energies ~1e9 eV; canceled 2026-12-19T15:12:33 |
| Ba_qHP_75pct (s3 rerun) | 30463585 | CANCELLED by user after divergence (7:47) | SCF energies ~1e9 eV; canceled 2026-12-19T15:12:33 |
| Ca_qHP_75pct (s3 rerun) | 30463586 | CANCELLED by user after divergence (7:18) | SCF energies ~1e9 eV; canceled 2026-12-19T15:12:33 |
| Ba_qHP_50pct bands (old) | 30463573 | OUT_OF_MEMORY | 4 oom_kill events; EIGENVAL/OUTCAR truncated; superseded by bands_retry_mem180G |
| Ca_qHP_50pct bands (old) | 30463575 | OUT_OF_MEMORY | 5 oom_kill events; no usable band structure; retry still missing |
| Ca_qHP y_p1.0pct 2_static | 30477680 | FAILED (exit 127, 4 s) | no OUTCAR; empty err; only INCAR/KPOINTS present; root cause still unknown |

*Table 4. Failure records of this delivery.*

The four 25%/75% relaxations (Ba25, Ca25, Ba75, Ca75) were restarted in stage 3 and all
four diverged in the first ionic step: the SCF energies oscillate up to ~10^9 eV, and the
runs were cancelled by the user at 2026-12-19T15:12:33 after 7-9 h. No ionic step
converged, no 2_scf or dense step was run, and no valid energy, DOS or transport result
exists for 25% or 75%. The old 25% and 75% failures from round 5 are also retained. The
divergence is a property of the SCF/starting setup for these fillings (as in the previous
round), not evidence that the structures are unstable; a diagnosis (starting structure,
smearing/occupations, mixing, possibly a different filling arrangement) should come before
any retry.

---

## 5. What this establishes, and what it does not

**Establishes:**

1. HSE06 gaps of 1.4675 eV (pure qHP), 0.5096 eV (Ca 50%) and 0.3781 eV (Ba 50%), all with
   converged SCF and normal ends; E_F in the gap.
2. The Ba 50% PBE band path (0.0955 eV, VBM at X, CBM at Y), consistent with the dense
   value to 0.085 meV.
3. The gap closes monotonically with filling in both PBE and HSE06.
4. Full-fill Ca/Ba ADP energies are complete (18 relax, 17 static) and give C2D of
   192.94/147.88 N/m (Ba x/y) and 183.30 N/m (Ca x); the Ca x band-edge fits are good, the
   Ba fits are poor.
5. The 25%/75% rerun diverged at the first ionic step; this is a record, not a physical
   result.

**Does not establish:**

1. **A converged HSE gap.** The 4x3x1 k-mesh (7 k-points) is coarse; the 50% HSE gaps are
   indirect and the 100% HSE gaps were direct on the same mesh. Grid convergence is not
   shown.
2. **The Ca 50% band path.** Missing (old OOM only).
3. **The Ca full-fill y+1% static point** and therefore the Ca y ADP fit.
4. **Reliable Ba deformation potentials / mobilities.** The Ba band-edge R2 values are
   0.21-0.88; no masses, mobility, tau or ZT were computed.
5. **25%/75% results.** No valid relaxation or electronic structure.
6. **Global band edges.** The path and dense meshes sample different k-points; the CBM
   positions differ (Y vs (0, 0.4444, 0)), so neither is a proven global extremum.

---

## 6. Caveats

1. **HSE k-mesh.** 4x3x1, 7 irreducible k-points; indirect/direct character and gap values
   may change on a denser mesh. Do not compare HSE and PBE gaps as a pure functional shift.
2. **Band-edge sampling.** PBE dense (16x9x1) and path (160 points) agree for Ba 50% to
   0.085 meV, but the CBM is at Y in the path and at (0, 0.4444, 0) in the dense mesh;
   a denser path/dense mesh is needed for the true CBM.
3. **ADP.** The 100% Ba@qHP is a zero-gap/small-gap PBE system (gap 0.0009 eV), so the
   "band edge" and its strain slope are ill-defined; the Ba E1 fits are poor. Only
   acoustic-phonon deformation-potential theory is used, with +/-1% strain and a quadratic
   energy fit; no optical phonons, no temperature dependence beyond the formula.
4. **Vacuum reference.** The planar-average maximum is used; the boundary range is
   0.003-0.10 eV. Different vacuum conventions could shift the band-edge slopes.
5. **0 K, non-magnetic (ISPIN = 1), scalar-relativistic.**
6. **Bader/PARCHG** need AECCAR/CHGCAR, which are not in the package (excluded from the
   source archive). The package is a result/analysis archive, not a restart backup.

---

## 7. Next steps

1. **Fill the two gaps first:** rerun Ca_qHP/y_p1.0pct/2_static (diagnose the 4 s exit 127
   first; likely a launch issue) and the Ca 50% band path (the Ba retry needed 180 GB;
   check the Ca memory/time).
2. **Check the Ba ADP fits:** inspect the vacuum reference (planar average), whether the
   band-edge branch switches between strains/k, and the +/-1% fitting range; a denser
   strain grid (e.g., +/-0.25, 0.5, 1.0, 1.5%) or a band-path fit may be needed. Only then
   compute masses, mobilities, tau and ZT.
3. **HSE k-mesh convergence** for pure qHP, Ca 50% and Ba 50% (e.g., 8x6x1 if affordable),
   and check whether the 50% HSE gaps remain indirect.
4. **Diagnose the 25%/75% divergence** before any retry: check the starting structure and
   magnetic/electronic setup, try different smearing/occupations/mixing (ALGO = All,
   AMIX/BMIX), and consider a different filling arrangement; do not simply increase NELM.
5. **Combine the validated ADP tau with BoltzTraP2** (the 50% dense vasprun.xml is in the
   package) once the ADP fits are trustworthy; use a chemical potential in the gap.
6. **Bader** requires a rerun with AECCAR0/2 retained (not in this package).

---

## 8. Data and reproduction

    round6_2026-12-21/
        report/filling_stage3_2026-12-21.md     this document
        data/gap_comparison.csv / .md            PBE dense, PBE path, HSE gaps
        data/hse_stage3.csv / .md                HSE runs and convergence markers
        data/adp_points_stage3.csv / .md         17 strain points
        data/adp_fits_stage3.csv / .md           C2D and E1 fits (recomputed)
        data/stage3_jobs.csv, status_summary.csv job and status tables
        data/band_path_Ba50.csv                  Ba50 bands near the gap
        data/failure_records_stage3.json / .md   failure records
        figures/fig1_gap_vs_filling_pbe_hse.png
        figures/fig2_adp_strain_fits.png
        figures/fig3_bandpath_Ba50.png
        calculations/hse_gap/<system>/           HSE inputs, OUTCAR.gz, EIGENVAL.gz, logs
        calculations/bands/Ba_qHP_50pct/         band path inputs, OUTCAR.gz, EIGENVAL.gz, KPOINTS
        calculations/bands_old_OOM/              old OOM records
        calculations/adp_strain/<Ba|Ca>_qHP/<strain>/{1_relax,2_static}/  inputs, OUTCAR.gz,
                                                 EIGENVAL.gz, LOCPOT_planar_average.csv, logs
        calculations/partial_filling_rerun/{25pct,75pct}/...  s3 divergence records
        scripts/analyze_round6.py                re-derives the data and verifies the fits
        scripts/make_round6_tables.py            re-renders the tables
        scripts/make_round6_figures.py           re-draws the figures
        scripts/复算带隙与应变.py                  delivered recompute script (unchanged)
        audit/                                   delivered verification tables, manifests, notes

Reproduce with:

    cd round6_2026-12-21
    python scripts/analyze_round6.py
    python scripts/make_round6_tables.py
    python scripts/make_round6_figures.py

The delivered 复算带隙与应变.py can be run on the extracted full package (it rewrites the
audit CSV/JSON); it needs the full 计算数据 tree, which is 849 MB (the two 50% dense
vasprun.xml files are most of it). The repository keeps the inputs, OUTCAR.gz, EIGENVAL.gz,
planar-average CSVs, verification tables and scripts (about 18 MB). Not included: POTCAR
(not in the source archive), the 50% dense vasprun.xml and DOSCAR (available in the round-5
release asset and the source archive), the 3D LOCPOT files, WAVECAR/CHGCAR/AECCAR/PROCAR.

---

## Appendix A - gap comparison

| System | filling | method | gap (eV) | direct (eV) | VBM (eV) | CBM (eV) | k-points | E_F (eV) | status |
|---|---|---|---|---|---|---|---|---|---|
| qHP_pristine_0pct | 0% | PBE dense | 0.8980 | 0.8981 | -2.5656 | -1.6676 | 160 | -2.4174 | valid |
| Ca_qHP_50pct | 50% | PBE dense | 0.1952 | 0.2015 | -1.9431 | -1.7479 | 73 | -1.8423 | valid |
| Ba_qHP_50pct | 50% | PBE dense | 0.0956 | 0.1256 | -1.8110 | -1.7154 | 73 | -1.7621 | valid |
| Ca_qHP_100pct | 100% | PBE dense | 0.0396 | 0.0396 | -1.7477 | -1.7081 | 160 | -1.7266 | valid |
| Ba_qHP_100pct | 100% | PBE dense | 0.0009 | 0.0009 | -1.6193 | -1.6183 | 160 | -1.6227 | valid |
| Sr_qHP_100pct | 100% | PBE dense | 0.0010 | n/a | n/a | n/a | n/a | n/a | valid (round 5) |
| qHP_pristine | 0% | HSE06 | 1.4675 | 1.4675 | -2.9512 | -1.4837 | 7 | -2.8065 | valid |
| Ca_qHP_50pct | 50% | HSE06 | 0.5096 | 0.5118 | -2.1171 | -1.6076 | 7 | -1.8674 | valid |
| Ba_qHP_50pct | 50% | HSE06 | 0.3781 | 0.3817 | -1.9575 | -1.5795 | 7 | -1.7692 | valid |
| Ca_qHP_100pct | 100% | HSE06 | 0.3275 | 0.3275 | -1.9124 | -1.5849 | 7 | -1.7619 | valid (round 5) |
| Ba_qHP_100pct | 100% | HSE06 | 0.2026 | 0.2026 | -1.7285 | -1.5259 | 7 | -1.6129 | valid (round 5) |
| Sr_qHP_100pct | 100% | HSE06 | 0.2471 | 0.2471 | -1.8043 | -1.5572 | 7 | -1.6755 | valid (round 5) |
| Ba_qHP_50pct | 50% | PBE path | 0.0955 | 0.1256 | -1.8110 | -1.7154 | 160 | -1.7632 | valid |
| Ca_qHP_50pct | 50% | PBE path | n/a | n/a | n/a | n/a | n/a | n/a | missing (old bands_50pct OOM) |

---

## Appendix B - HSE runs

| System | HSE gap (eV) | direct (eV) | VBM (eV) | CBM (eV) | VBM k | CBM k | E_F (eV) | E0 (eV) | k-points | CGA | normal | SCF marker | warnings |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| qHP_pristine | 1.467512 | 1.467512 | -2.9512 | -1.4837 | [0.0, 0.0, 0.0] | [0.0, 0.0, 0.0] | -2.8065 | -1233.6178 | 7 | 18 | True | True | 0 |
| Ca_qHP_50pct | 0.509567 | 0.511849 | -2.1171 | -1.6076 | [0.0, 0.3333, 0.0] | [0.0, 0.0, 0.0] | -1.8674 | -1236.8703 | 7 | 22 | True | True | 0 |
| Ba_qHP_50pct | 0.378063 | 0.381656 | -1.9575 | -1.5795 | [0.25, -0.0, 0.0] | [0.0, 0.0, 0.0] | -1.7692 | -1237.7682 | 7 | 20 | True | True | 0 |

---

## Appendix C - ADP fits

| System | axis | C2D (N/m) | energy R2 | hole E1 (eV) | hole R2 | electron E1 (eV) | electron R2 | points | status |
|---|---|---|---|---|---|---|---|---|---|
| Ba_qHP | x | 192.94 | 0.9948 | 0.144 | 0.884 | -0.052 | 0.454 | 5 | preliminary; mass/applicability not evaluated |
| Ba_qHP | y | 147.88 | 0.9874 | -0.178 | 0.210 | -0.292 | 0.654 | 5 | preliminary; mass/applicability not evaluated |
| Ca_qHP | x | 183.30 | 1.0000 | -0.509 | 0.950 | -0.478 | 0.993 | 5 | preliminary; mass/applicability not evaluated |
| Ca_qHP | y | n/a | n/a | n/a | n/a | n/a | n/a | 4 | INCOMPLETE: 4/5 static points; no final fit |

---

## Appendix D - failure records

| System | job | status | evidence |
|---|---|---|---|
| Ba_qHP_25pct (s3 rerun) | 30463582 | CANCELLED by user after divergence (9:13) | SCF energies ~1e9 eV; canceled 2026-12-19T15:12:33 |
| Ca_qHP_25pct (s3 rerun) | 30463583 | CANCELLED by user after divergence (8:01) | SCF energies ~1e9 eV; canceled 2026-12-19T15:12:33 |
| Ba_qHP_75pct (s3 rerun) | 30463585 | CANCELLED by user after divergence (7:47) | SCF energies ~1e9 eV; canceled 2026-12-19T15:12:33 |
| Ca_qHP_75pct (s3 rerun) | 30463586 | CANCELLED by user after divergence (7:18) | SCF energies ~1e9 eV; canceled 2026-12-19T15:12:33 |
| Ba_qHP_50pct bands (old) | 30463573 | OUT_OF_MEMORY | 4 oom_kill events; EIGENVAL/OUTCAR truncated; superseded by bands_retry_mem180G |
| Ca_qHP_50pct bands (old) | 30463575 | OUT_OF_MEMORY | 5 oom_kill events; no usable band structure; retry still missing |
| Ca_qHP y_p1.0pct 2_static | 30477680 | FAILED (exit 127, 4 s) | no OUTCAR; empty err; only INCAR/KPOINTS present; root cause still unknown |
