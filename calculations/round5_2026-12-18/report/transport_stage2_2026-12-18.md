# Round 5b results, 2026-12-18: transport stage 2

**HSE06 gaps of Ba/Ca/Sr@qHP, deformation-potential (ADP) strain runs, a Boltztrap2 test, and the failure records of the qHP-pristine HSE and the old 25% filling batch**

Version 1.0 — 18 December 2026

Related material: the filling-series report from the same delivery in
[filling_series_2026-12-18.md](filling_series_2026-12-18.md); the transport stage-1 report and
the 4d isolated report in ../round4_2026-12-14/report/.

---

## 0. Summary

The transport stage-2 archive (transport_stage2_archive_20261218_135324) contains 46
calculations:

- 4 HSE06 single points: Ba, Ca and Sr in qHP (completed) and pristine qHP (failed);
- 36 ADP strain runs: qHP_pristine and qTP2_pristine, 9 strains each x {1_relax, 2_static}
  (all completed);
- 6 old 25%-filling runs (Ba/Ca 25%: 1_relax cancelled after divergence, 5 downstream
  cancelled).

The Boltztrap2 test on qHP_pristine also ran and produced a Seebeck/conductivity table.

**Key results:**

1. **HSE06 opens the gaps of the alkaline-earth qHP systems.** PBE -> HSE06: Ba 0.0009 ->
   **0.2026 eV**; Ca 0.0396 -> **0.3275 eV**; Sr 0.0010 -> **0.2471 eV**. All three gaps are
   direct at Gamma. With the HSE06 values, Ca/Sr/Ba@qHP are narrow-gap semiconductors rather
   than semimetals.
2. **The qHP-pristine HSE run failed, but not because of the input.** The INCAR now contains
   the D3-HSE parameters (VDW_A1/A2/S8, AEXX); the job stopped after 57:49 with an mpirun bus
   error after DAV step 4 and an OUTCAR truncated at 57 KB. The "rocm/3.3" module error also
   appears in the successful HSE jobs, so it is a warning from the launch environment, not the
   cause of the bus error. The run must be resubmitted.
3. **The ADP strain runs are complete and give preliminary deformation potentials and
   mobilities.** C2D: qHP 188.8 (x) / 150.9 (y) N/m; qTP2 144.8 / 150.3 N/m. E1(e)/E1(h):
   qHP -2.93/-1.00 (x), -2.99/-1.28 (y) eV; qTP2 -0.38/-3.10 (x), +2.72/-2.14 (y) eV.
   At 300 K the hole mobility is about 7-8 x 10^3 cm2/Vs in qHP (tau 1.8-3.7 ps) and
   1-1.6 x 10^3 cm2/Vs in qTP2 (tau 0.3-0.65 ps). The qTP2 electron mobility is about
   1.1 x 10^3 (y) to 2.0 x 10^4 (x) cm2/Vs. **The qHP electron result is not trustworthy:**
   the finite-difference mass along y is 1476 m_e because the conduction band along Gamma-Y
   is flat to 1e-4 eV; this makes both qHP electron mobilities (5 and 0.005 cm2/Vs) unreliable
   until the band is checked along a path.
4. **The delivered adp_analysis.py needs a fix to run on this data.** It assumes the dense
   EIGENVAL is a full k-grid, but the stage-1 dense EIGENVAL is symmetry-reduced (73 of 144
   k-points for qHP, 130 of 256 for qTP2), so its neighbour lookup raises KeyError. We provide
   adp_analysis_tr.py with the symmetry/time-reversal image lookup; the numbers above come
   from it. The delivered script itself is kept unchanged.
5. **The Boltztrap2 test works on qHP_pristine** (73 k-points, 427 star functions, 20 bands,
   area 145.04 A^2, t_eff 7 A) and produces the S, sigma/tau and PF/tau table for
   300-700 K and mu - EF from -1.4 to +1.4 eV. Example at 300 K: n-type S = -209 uV/K with
   PF/tau = 1.25 x 10^11 W K^-2 m^-1 s^-1 at mu - EF = +0.875 eV; p-type S = +160 uV/K with
   PF/tau = 1.95 x 10^11 at -1.388 eV. These are still divided by tau; absolute values need the
   ADP relaxation time.
6. **Old 25% filling (records only):** Ba25/Ca25 1_relax ran 11.5 h, diverged (energies around
   -3 x 10^9 eV, BRMIX "very serious problems", charge density oscillating), and was cancelled
   by the user; all downstream steps were cancelled.

---

## 1. Job inventory

| archive | state | count |
|---|---|---|
| filling_series | CANCELLED | 6 |
| filling_series | CANCELLED by 16991 | 3 |
| filling_series | COMPLETED | 6 |
| filling_series | FAILED | 3 |
| transport_stage2 | CANCELLED | 4 |
| transport_stage2 | CANCELLED by 16991 | 2 |
| transport_stage2 | COMPLETED | 39 |
| transport_stage2 | FAILED | 1 |

*Table 1. Jobs in the two archives (from the delivered jobs.txt files). The Boltztrap2 test
job (30381324) is not in the stage-2 jobs.txt; its output is in boltztrap2/results/.*

The stage-2 archive has 46 rows: 39 COMPLETED (36 ADP + 3 HSE), 1 FAILED (qHP HSE),
2 CANCELLED by the user (old 25% 1_relax) and 4 CANCELLED downstream. The filling archive has
18 rows: 6 COMPLETED (Ca/Ba 50%), 3 FAILED (new 25% x 2, Ba 75%), 3 CANCELLED by the user
(Ca 75% and its downstream), and 6 CANCELLED downstream.

---

## 2. HSE06 gaps

| System | status | PBE gap (eV) | HSE gap (eV) | HSE direct (eV) | HSE VBM (eV) | HSE CBM (eV) | HSE E_F (eV) | nk |
|---|---|---|---|---|---|---|---|---|
| Ba_qHP | valid | 0.0009 | 0.2026 | 0.2026 | -1.7285 | -1.5259 | -1.6129 | 7 |
| Ca_qHP | valid | 0.0396 | 0.3275 | 0.3275 | -1.9124 | -1.5849 | -1.7619 | 7 |
| Sr_qHP | valid | 0.0010 | 0.2471 | 0.2471 | -1.8043 | -1.5572 | -1.6755 | 7 |
| qHP_pristine | failed | 0.8980 | n/a | n/a | n/a | n/a | n/a | n/a |

*Table 2. HSE06 band gaps (4x3x1 k-mesh, 7 irreducible k-points, 312 bands, NELECT 500). PBE
values are from the round-4 dense calculations. The qHP_pristine HSE run failed before
producing eigenvalues.*

![Figure 3](../figures/fig3_hse_vs_pbe.png)

*Figure 3. PBE versus HSE06 gaps for Ba/Ca/Sr@qHP. The qHP-pristine HSE run failed.*

All three HSE gaps are direct at Gamma (VBM and CBM both at k = 0). The HSE E_F lies in the
gap for all three (Ba -1.6129 eV, Ca -1.7619 eV, Sr -1.6755 eV). The HSE calculation used
AEXX = 0.25, HFSCREEN = 0.2 and the D3-HSE parameters VDW_A1 = 0.383, VDW_A2 = 5.685,
VDW_S8 = 2.310; the self-consistent CGA loop converged in 26 (Ba), 29 (Ca) and 28 (Sr)
iterations.

**Caveats.** The 4x3x1 k-mesh is coarse; the HSE gap is a checkpoint, not a converged band
structure. A denser mesh and a band path should be used before quoting the values. The gaps are
also at 0 K and non-magnetic (ISPIN = 1).

### The failed qHP-pristine HSE run

The job (30380338) had the correct HSE + D3 INCAR; it stopped after 57:49 with exit code 7.
Its OUTCAR ends in the middle of DAV step 4 (57 KB), and vasp.log ends with

    /public/software/mpi/intelmpi/2021.3.0/bin/mpirun: line 106: ... Bus error

The err file contains the "rocm/3.3" module message, which is also present in the successful
Ba/Ca/Sr HSE runs; it is therefore a non-fatal launch warning. If the launcher starts without
the rocm constraint (or on a different node), the run may complete. This is a record of a
hardware/launch failure, not a physical result.

---

## 3. ADP strain runs and preliminary mobility

All 36 ADP jobs completed (18 relax + 18 static for the two pristine networks; 9 strains
each: eps_0, x/y at -1.0, -0.5, +0.5, +1.0%). The 2_static runs provide the total energy, the
band edges (EIGENVAL) and the planar-averaged potential (LOCPOT) for each strain. The vacuum
level is taken as the maximum of the planar average; the analysis follows the delivered
script (Takagi / Bardeen-Shockley 2D deformation-potential formula: C2D from the total-energy
curvature, E1 from the band-edge-versus-vacuum slope, m* from finite differences on the dense
mesh).

| System | C2D x (N/m) | C2D y (N/m) | E1(e) x/y (eV) | E1(h) x/y (eV) | m*_e x/y (m_e) | m*_h x/y (m_e) | mu_e(300 K) x/y (cm2/Vs) | mu_h(300 K) x/y (cm2/Vs) | tau_h(300 K) x/y (ps) |
|---|---|---|---|---|---|---|---|---|---|
| qHP_pristine | 188.8 | 150.9 | -2.93 / -2.99 | -1.00 / -1.28 | 1.79 / 1476.19 | 0.84 / 0.45 | 5.07e+00 / 4.74e-03 | 7.82e+03 / 7.04e+03 | 3.71e+00 / 1.80e+00 |
| qTP2_pristine | 144.8 | 150.3 | -0.38 / 2.72 | -3.10 / -2.14 | 1.30 / 0.48 | 0.54 / 0.70 | 2.04e+04 / 1.13e+03 | 9.74e+02 / 1.63e+03 | 2.97e-01 / 6.49e-01 |

*Table 3. Preliminary ADP parameters and 300 K mobilities. C2D: 2D elastic constant; E1:
deformation potential; m*: effective mass from the dense-mesh finite difference; mu and tau
from the Takagi formula. Values for 300-700 K are in data/adp_qHP_pristine.json and
data/adp_qTP2_pristine.json. The qHP electron values are unreliable because m*_e(y) = 1476 m_e
(flat conduction band along Gamma-Y).*

![Figure 4](../figures/fig4_adp.png)

*Figure 4. Left: C2D from the strain runs. Right: 300 K ADP mobilities. The qHP electron
values are affected by the suspect m*_e(y).*

**qHP_pristine.** C2D is 188.8 N/m along a and 150.9 N/m along b, i.e. the sheet is stiffer
along a. The hole masses (0.84/0.45 m_e) are moderate and the hole mobility is about
7-8 x 10^3 cm2/Vs at 300 K with tau 1.8-3.7 ps. The electron mass along a is 1.79 m_e; along
b the finite difference gives 1476 m_e because the conduction band is flat along Gamma-Y
(E(0, 0.111) = E(0, 0) to 1e-4 eV). This makes both electron mobilities (5 and 0.005 cm2/Vs)
unreliable; the flat band may be a real heavy direction or a band-crossing artefact. It must
be checked on a band path before the qHP electron transport is used.

**qTP2_pristine.** C2D is 144.8 N/m (a) and 150.3 N/m (b). The electron masses are
1.30/0.48 m_e and the hole masses 0.54/0.70 m_e. At 300 K: electron mu = 2.0 x 10^4 (x) and
1.1 x 10^3 (y) cm2/Vs; hole mu = 9.7 x 10^2 and 1.6 x 10^3 cm2/Vs; hole tau = 0.30/0.65 ps.
The very small electron deformation potential along x (-0.38 eV) is what makes the x electron
mobility large; it should be checked with a finer strain grid or a band-path fit.

**Caveats.** (i) Only acoustic phonons are included; optical phonons and anharmonicity are not.
(ii) The Takagi formula assumes parabolic 2D bands and a single isotropic deformation
potential; the networks are anisotropic. (iii) The masses come from finite differences on a
symmetry-reduced mesh and are a few percent uncertain (more for flat bands). (iv) The
temperature dependence is implicit in the 1/T factor only. (v) The strain is +-1% in-plane,
with the cell fixed in shape for the atomic relaxation.

### Why the delivered script fails and what we changed

The delivered adp_analysis.py reads the stage-1 dense EIGENVAL and assumes that, for each band
edge k, both k + step and k - step are present. The stage-1 dense run has ISYM = 0 but the
EIGENVAL still contains only the symmetry/time-reversal representative k-points (73 of 144 for
the 16x9x1 qHP mesh; 130 of 256 for the 16x16x1 qTP2 mesh). The first neighbour lookup
therefore raises KeyError. Our adp_analysis_tr.py (in scripts/stage2/) takes the mesh dimensions
from KPOINTS and adds the mirror/time-reversal images (kx, ky) -> (+-kx, +-ky) to the lookup.
The physical formula is unchanged. The delivered adp_analysis.py is kept unmodified in
scripts/stage2/.

The 36 LOCPOT files (3.3 GB) were read from the extracted archive; they are not mirrored. The
analysis took about 1 minute for both systems.

---

## 4. Boltztrap2 test on qHP_pristine

The test run (job 30381324, log in scripts/stage2/boltztrap2/btp2_qHP_pristine_test.log)
reads the stage-1 dense vasprun.xml for qHP_pristine:

- 73 irreducible k-points, interpolation mult = 5, 427 star functions, 20 bands kept;
- E_F = -2.5655 eV (the dense-run Fermi level, at the VBM of this insulator);
- cell c = 25.00 A, area = 145.04 A^2, effective thickness 7.0 A;
- output table: 1205 rows = 5 temperatures (300-700 K) x 241 chemical potentials
  (mu - E_F = -1.40 to +1.40 eV), with S_xx/S_yy, sigma/tau, PF/tau and kappa_e/tau.

At 300 K the test log reports the best n-type point at mu - EF = +0.875 eV
(S = -209.3 uV/K, PF/tau = 1.25 x 10^11 W K^-2 m^-1 s^-1) and the best p-type point at
-1.388 eV (S = +159.7 uV/K, PF/tau = 1.95 x 10^11). These are per unit tau; the absolute
values require the ADP relaxation time and the rigid-band approximation for doped systems.

For an insulator, the choice of E_F in the dense run (VBM) is not the physical Fermi level;
BoltzTraP2 scans mu relative to E_F, so the table covers the gap and the bands, but one should
refer the mu axis to the midgap or to the 2_scf Fermi level when quoting a Fermi-level
position. This is the same caveat as in the filling-series report.

---

## 5. Old 25% filling and qHP HSE: failure records

| System | job | status | evidence |
|---|---|---|---|
| qHP_pristine HSE | 30380338 | FAILED (exit 7, 57:49) | mpirun bus error at DAV step 4; truncated OUTCAR; rocm/3.3 warning |
| Ba 25% old | 30380339 | CANCELLED by user (11:27) | BRMIX very serious problems; energies ~ -3e9 eV; charge density oscillating |
| Ca 25% old | 30380341 | CANCELLED by user (11:25) | same |
| Ba 25% downstream | 30380362-65 | CANCELLED | not started |

The old 25% runs were already unstable at the electronic level; they are retained only as
records and are not used as results.

---

## 6. What this establishes, and what it does not

**Establishes:**

1. HSE06 gaps of 0.203 eV (Ba), 0.327 eV (Ca) and 0.247 eV (Sr) for the 100% qHP systems,
   direct at Gamma, with E_F in the gap.
2. The qHP-pristine HSE failure is a launch/hardware bus error, not an INCAR or physics
   failure (the D3-HSE parameters are now present).
3. The ADP strain runs are complete; preliminary C2D, E1, masses, mobilities and relaxation
   times are obtained for qHP_pristine and qTP2_pristine.
4. The delivered adp_analysis.py needs the symmetry-image fix; adp_analysis_tr.py provides it.
5. The Boltztrap2 test runs and produces a full S/sigma/PF table for qHP_pristine.

**Does not establish:**

1. Converged HSE gaps: the 4x3x1 mesh is coarse and no band path was computed.
2. A trustworthy qHP electron mobility: m*_e(y) = 1476 m_e needs a band-path check.
3. Absolute transport coefficients: PF/tau needs the ADP tau; the rigid-band approximation for
   doped systems is not checked; only acoustic phonons are included.
4. Bader charges: only the scripts are delivered; AECCAR/CHGCAR are not in the archive.
5. The old 25% or new 25%/75% filling results (failed).
6. HSE for the 50% filling systems.

---

## 7. Caveats

1. **HSE k-mesh.** 4x3x1 (7 irreducible k-points); the gaps could change by tens of meV on a
   denser mesh. The HSE gaps are direct at Gamma; an indirect minimum at another k is not
   sampled.
2. **ADP approximations.** Acoustic phonons only; Takagi formula; finite-difference masses on a
   symmetry-reduced mesh; +-1% strain grid; qHP electron flat band.
3. **Boltztrap test.** Only qHP_pristine, unscaled by tau, and E_F at the VBM of the dense run.
4. **Bader** absent.
5. **0 K, non-magnetic, scalar-relativistic.**
6. **The old 25% failure** is an electronic divergence; not a structural result.

---

## 8. Next steps

1. **Resubmit the qHP-pristine HSE** (same INCAR; the D3-HSE parameters are correct) and
   compute HSE for Ca/Ba 50% filling.
2. **Band paths** for qHP_pristine, qTP2_pristine and Ca/Ba 50% (Gamma-X-M-Gamma) to confirm
   the gaps, the flat conduction band of qHP along Gamma-Y, and the effective masses.
3. **Recompute the effective masses** from the band path and redo the ADP mobilities; in
   particular decide whether the qHP electron flat band is real.
4. **Combine Boltztrap2 with ADP** (combine_btp2_adp.py) for absolute sigma, PF and kappa_e;
   run Boltztrap2 for qTP2_pristine and for the 50% systems (using their dense vasprun.xml and
   a mu in the gap).
5. **Bader charges**: rerun 2_scf with AECCAR0/2 and run the bader scripts.
6. **Retry the 25% and 75% filling** with the SCF fixes from the filling-series report.

---

## 9. Data and reproduction

    round5_2026-12-18/
        report/transport_stage2_2026-12-18.md    this document
        data/hse_gaps.csv / .md                  HSE and PBE gaps
        data/adp_summary.csv / .md               ADP parameters and 300 K mobilities
        data/adp_qHP_pristine.json                full ADP JSON (300-700 K)
        data/adp_qTP2_pristine.json               full ADP JSON (300-700 K)
        data/transport_stage2_jobs.csv            job table
        data/failure_records.json / .md           failure records
        figures/fig3_hse_vs_pbe.png
        figures/fig4_adp.png
        calculations/transport_stage2/hse_gap/<system>/    inputs, OUTCAR.gz, EIGENVAL.gz, logs
        calculations/transport_stage2/adp_strain/<system>/<strain>/{1_relax,2_static}/  inputs,
                                                           CONTCAR, OUTCAR.gz, EIGENVAL.gz, logs
        calculations/transport_stage2/old_25pct/<M>_qHP_25pct/1_relax/  failure records
        scripts/stage2/adp_analysis.py            delivered ADP script (unchanged)
        scripts/stage2/adp_analysis_tr.py         ADP script with symmetry-image lookup
        scripts/stage2/README.md                  stage-2 plan
        scripts/stage2/boltztrap2/                BoltzTraP2 scripts and test results
        scripts/stage2/bader/                     Bader scripts
        scripts/analyze_round5.py                re-derives HSE/ADP/job tables
        scripts/make_round5_tables.py             re-renders the tables
        scripts/make_round5_figures.py            re-draws the figures

Reproduce the HSE and job tables with:

    cd round5_2026-12-18
    python scripts/analyze_round5.py
    python scripts/make_round5_tables.py
    python scripts/make_round5_figures.py

The ADP numbers come from the delivered strain runs; re-run them with:

    python scripts/stage2/adp_analysis_tr.py <extracted>/adp_strain/qHP_pristine <extracted stage1>/qHP_pristine/3_dense_dos_boltztrap

The raw stage-2 archive (1.04 GB tar.gz, 4.2 GB extracted) remains in the workspace and the
55 MB filling review package is a GitHub Release asset (https://github.com/andy-lane-z/c60-endohedral-metal-screening/releases/tag/round5-2026-12-18); the repository keeps the inputs, text outputs and OUTCAR/EIGENVAL
gzipped (no POTCAR, LOCPOT, WAVECAR, CHGCAR or PROCAR).

---

## Appendix A - HSE table

| System | status | PBE gap (eV) | HSE gap (eV) | HSE direct (eV) | HSE VBM (eV) | HSE CBM (eV) | HSE E_F (eV) | nk |
|---|---|---|---|---|---|---|---|---|
| Ba_qHP | valid | 0.0009 | 0.2026 | 0.2026 | -1.7285 | -1.5259 | -1.6129 | 7 |
| Ca_qHP | valid | 0.0396 | 0.3275 | 0.3275 | -1.9124 | -1.5849 | -1.7619 | 7 |
| Sr_qHP | valid | 0.0010 | 0.2471 | 0.2471 | -1.8043 | -1.5572 | -1.6755 | 7 |
| qHP_pristine | failed | 0.8980 | n/a | n/a | n/a | n/a | n/a | n/a |

---

## Appendix B - ADP table

| System | C2D x (N/m) | C2D y (N/m) | E1(e) x/y (eV) | E1(h) x/y (eV) | m*_e x/y (m_e) | m*_h x/y (m_e) | mu_e(300 K) x/y (cm2/Vs) | mu_h(300 K) x/y (cm2/Vs) | tau_h(300 K) x/y (ps) |
|---|---|---|---|---|---|---|---|---|---|
| qHP_pristine | 188.8 | 150.9 | -2.93 / -2.99 | -1.00 / -1.28 | 1.79 / 1476.19 | 0.84 / 0.45 | 5.07e+00 / 4.74e-03 | 7.82e+03 / 7.04e+03 | 3.71e+00 / 1.80e+00 |
| qTP2_pristine | 144.8 | 150.3 | -0.38 / 2.72 | -3.10 / -2.14 | 1.30 / 0.48 | 0.54 / 0.70 | 2.04e+04 / 1.13e+03 | 9.74e+02 / 1.63e+03 | 2.97e-01 / 6.49e-01 |

---

## Appendix C - failure records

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

## Appendix D - Boltztrap2 test columns

T (K), mu - EF (eV), dn (e/cell), n2D (cm^-2), S_xx/S_yy (uV/K), sigma_sheet_xx/yy per tau,
PF_sheet_xx/yy per tau, kappa_e_sheet_xx/yy per tau, sigma_teff_xx per tau (S/m),
PF_teff_xx/yy per tau (W K^-2 m^-1 s^-1). See scripts/stage2/boltztrap2/btp2_qHP_pristine_test.csv.
