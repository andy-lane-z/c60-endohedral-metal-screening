# Round 8 results, 2026-12-26: stage-5 DPT strain series of Sr@qTP2 / Ca@qTP2 and the qTP2 metal Hessians

> **Correction, 2026-12-26.** The DPT power factors and ZT below use only the deformation potential along the transport direction.
> With acoustic phonons of every direction included (`../../transport_dpt_2026-12-25/README.md`), the 300 K values are: p, y 368–491 (Sr) / 459–514 (Ca)
> instead of 1635–2177 / 20720–23240; p, x 62–93 / 51–80; n, x 113–146 / 108–140; Ca@qHP n, x 455–618 instead of 926–1257; Ba@qHP n, x 1207–1653.
> The raw data, C2D, E1 and vibrational frequencies are unchanged.

**Deformation potentials (9 strains each), DPT relaxation times, and the local vibrational modes of Ca, Sr and Ba in qTP2; Ba 50% SCF/DOS (06/07) pending**

Version 1.0 — 26 December 2026

Related material: the stage-4 / electronic-screening round in
../round7_2026-12-25/README.md; the DPT analysis in
../transport_dpt_2026-12-25/README.md; the qHP metal Hessian in
../round4_2026-12-14/data/transport_hessian.csv.

---

## 0. Summary

This delivery contains tasks 01–05 of the stage-5/6 task package:

- **01_DPT_Sr_qTP2** and **02_DPT_Ca_qTP2**: 9 strain points each (eps_0, x/y ±0.5%,
  ±1.0%), each with a fixed-cell ion relaxation (1_relax) followed by an 8x8x1 static run
  (2_static) that writes the band edges and the vacuum levels above and below the sheet.
- **03–05_hessian_{Sr,Ca,Ba}_qTP2**: finite-displacement (IBRION = 5, NFREE = 2, POTIM =
  0.02 Å) metal-only Hessians of the 61-atom qTP2 cells; the carbon cage is frozen by
  selective dynamics, so each metal gives three modes.

Tasks **06/07 (Ba 50% zigzag / double rows, SCF + DOS)** are **not in this delivery**: the
collaborator reports that both ran for ~15 and ~17 h under ALGO = Normal, diverged
electronically (energies ~10^8 eV; one repeatedly reported BRMIX, the other
"Sub-Space-Matrix is not hermitian"), and were stopped with the raw output kept; a retry
with the 1b_scf_algo_all fallback is planned. Task 08 (Ba@qHP 50% DPT) is not yet run.

**Key results:**

1. **All 36 DPT runs and 3 Hessian runs are usable.** 18/18 relaxations (9 per metal)
   reached "reached required accuracy" within the Fmax 0.01 eV/Å criterion (max Fmax
   0.0096 / 0.0100 eV/Å; 4–20 ionic steps for Ca, 6–20 for Sr); 18/18 static runs ended
   normally with EDIFF reached; the three Hessians ended normally with EDIFF reached and
   show **no imaginary frequency**.
2. **C2D (vacuum-mean DPT, 5-point fits):** Sr **143.3 (x) / 145.6 (y) N/m**; Ca **144.2
   (x) / 146.5 (y) N/m** (all R² = 1.000). qTP2 is nearly isotropic and softer than qHP
   (qHP full-fill: Ca 183.3/148.2, Ba 192.9/147.9 N/m) and close to pristine qTP2
   (144.8/150.3 N/m).
3. **Sr shows a band-edge overlap under tension:** the PBE band-edge difference is
   negative at x +1.0% (−0.0023 eV), y +0.5% (−0.0119 eV) and y +1.0% (−0.0369 eV), and
   positive at eps_0 (0.0156 eV) and under compression (up to 0.0576 eV). **Ca always has
   a positive band-edge difference** (0.0774–0.1541 eV; eps_0 = 0.1168 eV).
4. **Deformation potentials (vacuum-mean reference, primary):** Sr E1(e) −3.496 / −3.825 eV
   (x/y), E1(h) −1.924 / +0.970 eV; Ca E1(e) −3.474 / −3.566 eV, E1(h) −2.236 / +0.282 eV.
   R² = 0.975–1.000 except Ca y hole 0.930. The qTP2 E1 values are **2–3× larger** than
   the qHP full-fill ones (e.g. Ca x: −1.29/−1.32 eV), so acoustic scattering is stronger
   and the DPT τ is shorter.
5. **DPT τ and power factors (300 K, acoustic phonons only):** the n-type x direction is
   the most reliable: τ_Takagi = 1.36e-13 s (Sr) / 1.15e-13 s (Ca), PF = **126–162** (Sr) /
   **113–147** (Ca) μW cm⁻¹ K⁻² (rigid–hsek range), compared with fixed-τ PF 20.7–22.1.
   The p-type y direction has a **small E1** (Sr +0.97 eV, Ca +0.28 eV): the formal τ is
   2.1e-12 / 2.5e-11 s and the formal PF is 1635–2177 / 20720–23240 μW cm⁻¹ K⁻². **These
   two p-y values are upper bounds of the acoustic-only model, dominated by 1/E1², and
   are not predictions.** The more reliable p-type x direction gives E1 −1.9/−2.2 eV,
   τ 3.9–5.3e-13 s, PF 54–115 μW cm⁻¹ K⁻².
6. **Metal modes in qTP2 (cage fixed):** Ca 3.195, 3.338 (in-plane) and 8.275 (out-of-plane)
   THz; Sr 1.356, 1.422 (in-plane) and 4.595 (out-of-plane) THz; Ba 0.828, 0.852 (in-plane,
   rotated by ~27°) and 2.948 (out-of-plane) THz. **qTP2 modes are softer than qHP for all
   three metals** (lowest: Ca 3.483→3.195, Sr 1.838→1.356, Ba 1.232→0.828 THz).

---

## 1. Delivery and verification

Source: C60_Stage5_01-05_20261226.zip (7.1 MB), five tarballs:
01_DPT_Sr_qTP2, 02_DPT_Ca_qTP2, 03_2_hessian_Sr_qTP2, 04_2_hessian_Ca_qTP2,
05_2_hessian_Ba_qTP2. Their sha256 sums are in audit/sha256_tarballs.txt. The tarballs
contain no POTCAR; DOSCAR, IBZKPT, XDATCAR and duplicate files were omitted from the
curated copy; OUTCAR/EIGENVAL are stored gzipped. The full extracted package (37 MB)
remains in the workspace.

| Check | Result | Total / note |
|---|---|---|
| Sr_qTP2 relax (9) | 9 | 9 |
| Sr_qTP2 static (9) | 9 | 9 |
| Sr_qTP2 static gap@eps_0 | 0.0156 |  |
| Sr_qTP2 overlap strains (gap<0) | 3 | x_p1.0pct; y_p0.5pct; y_p1.0pct |
| Sr_qTP2 relax Fmax max (eV/A) | 0.0096 |  |
| Sr_qTP2 relax steps min-max | 6-20 |  |
| Ca_qTP2 relax (9) | 9 | 9 |
| Ca_qTP2 static (9) | 9 | 9 |
| Ca_qTP2 static gap@eps_0 | 0.1168 |  |
| Ca_qTP2 overlap strains (gap<0) | 0 |  |
| Ca_qTP2 relax Fmax max (eV/A) | 0.01 |  |
| Ca_qTP2 relax steps min-max | 4-20 |  |
| qTP2 Hessian runs normal/EDIFF | 3 | 3 |
| qTP2 Hessian imaginary modes | 0 | 9 |
| independent DPT fits matching transport_dpt | 8 | 8 |

*Table 1. Verification of this delivery (all counts recomputed from the raw files).*

- **DPT:** 18 relaxations and 18 statics (9 + 9 per metal). Relaxations: all normal end,
  "reached required accuracy", Fmax ≤ 0.01 eV/Å (max 0.0096 Sr / 0.0100 Ca), 4–20 ionic
  steps. Statics: all normal end with EDIFF reached; 34 irreducible k-points (8x8x1).
- **Hessian:** 3/3 normal end with EDIFF reached; 9/9 modes real (no "f/i="); the metal
  atom is the only moving atom (selective dynamics).
- **DPT fits:** the delivered DPT table is reproduced independently from the raw
  OUTCAR/EIGENVAL/POSCAR files for all 8 (system, direction, carrier) cases: C2D within
  0.05 N/m and E1 (vacuum-mean and core) within 2 meV.
- **E1 reference:** the primary E1 uses the **mean of the upper and lower vacuum levels**
  (the dipole-corrected sheet has a potential step; the mean is the common zero, as
  established in transport_dpt_2026-12-25). The upper/lower values differ by 0.29–0.33 eV
  at eps_0 and their difference changes with strain; the core reference shifts E1 by
  0.4–0.6 eV and is kept only as a cross-check in the table. The band edges are followed
  at the fixed k point and band index of the unstrained edge.

---

## 2. DPT strain series: Sr@qTP2 and Ca@qTP2

### 2.1 Band edges and the Sr overlap

![Figure 1](../figures/fig1_dpt_strain_series.png)

*Figure 1. DPT strain series. (a) total energy relative to eps_0; (b, c) valence- and
conduction-band edges relative to the mean vacuum level; (d) PBE band-edge difference
(CBM − VBM). Sr crosses zero at x +1.0%, y +0.5% and y +1.0%; Ca stays positive
throughout.*

| strain | Sr gap (eV) | Ca gap (eV) |
|---|---|---|
| x −1.0% | +0.0300 | +0.1276 |
| x −0.5% | +0.0225 | +0.1229 |
| eps_0 | +0.0156 | +0.1168 |
| x +0.5% | +0.0083 | +0.1097 |
| x +1.0% | **−0.0023** | +0.1032 |
| y −1.0% | +0.0576 | +0.1541 |
| y −0.5% | +0.0390 | +0.1357 |
| y +0.5% | **−0.0119** | +0.0969 |
| y +1.0% | **−0.0369** | +0.0774 |

*Table 2. PBE band-edge difference (CBM − VBM) from the 8x8x1 statics. Negative = band
overlap. The eps_0 values (0.0156 / 0.1168 eV) are close to the 16x16x1 dense values of
round 7 (0.0088 / 0.1143 eV); Sr differs by 7 meV because of the k-mesh and the
re-relaxed geometry.*

Sr@qTP2 is a near-zero-gap semiconductor at eps_0 and becomes a band-overlap (semi)metal
under tension; Ca@qTP2 stays a semiconductor for all ±1% strains. This is consistent
with the round-7 HSE gaps (Sr 0.338, Ca 0.462 eV): HSE opens the gaps, while the PBE
strain response is much softer for Sr because its PBE gap is nearly zero. The DPT E1 fits
for Sr (especially the hole y direction, R² 0.975) therefore cross a region where the
unstrained gap is almost closed; the fits are still linear to R² ≥ 0.97, but the
deformation potentials of such near-zero-gap systems must be used with care. The
transport calculation itself uses the **unstrained** bands; the strain series only
provides E1.

### 2.2 Elastic constants and deformation potentials

| System | dir | carrier | C2D (N/m) | C2D R2 | E1 vacmean (eV) | R2 | E1 core | E1 upper | E1 lower | m_x / m_y (m_e) | tau_Takagi (s) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Sr_qTP2 | x | n | 143.3 | 1.000 | -3.496 | 1.000 | -2.938 | -3.366 | -3.626 | 0.61 / 1.79 | 1.36e-13 |
| Sr_qTP2 | x | p | 143.3 | 1.000 | -1.924 | 0.997 | -1.366 | -1.794 | -2.054 | 1.48 / 0.52 | 5.33e-13 |
| Sr_qTP2 | y | n | 145.6 | 1.000 | -3.825 | 0.998 | -3.224 | -3.675 | -3.975 | 0.61 / 1.79 | 1.15e-13 |
| Sr_qTP2 | y | p | 145.6 | 1.000 | 0.970 | 0.975 | 1.571 | 1.120 | 0.820 | 1.48 / 0.52 | 2.13e-12 |
| Ca_qTP2 | x | n | 144.2 | 1.000 | -3.474 | 0.998 | -2.751 | -3.384 | -3.564 | 0.70 / 2.27 | 1.15e-13 |
| Ca_qTP2 | x | p | 144.2 | 1.000 | -2.236 | 0.999 | -1.513 | -2.146 | -2.326 | 1.42 / 0.56 | 3.91e-13 |
| Ca_qTP2 | y | n | 146.5 | 1.000 | -3.566 | 0.999 | -2.639 | -3.586 | -3.546 | 0.70 / 2.27 | 1.11e-13 |
| Ca_qTP2 | y | p | 146.5 | 1.000 | 0.282 | 0.930 | 1.208 | 0.262 | 0.302 | 1.42 / 0.56 | 2.50e-11 |

*Table 3. DPT fits (vacmean primary; upper/lower and core for comparison). C2D from the
5-point quadratic energy fit; E1 from the linear fit of (band edge − reference) vs
strain; m_x/m_y from finite differences on the 16x16x1 dense mesh of round 7. τ_Takagi is
the 300 K acoustic-phonon value with m_d = sqrt(m_x m_y).*

- **C2D:** Sr 143.3 (x) / 145.6 (y), Ca 144.2 (x) / 146.5 (y) N/m, all R² = 1.000. qTP2 is
  nearly isotropic; for comparison, pristine qTP2 is 144.8/150.3 N/m and qHP full-fill
  Ca/Ba is 183.3/148.2 and 192.9/147.9 N/m. Metal filling changes qTP2's C2D only modestly
  (≤ 3%), while qHP's x direction is much stiffer.
- **E1, electrons:** Sr −3.50 (x) / −3.83 (y), Ca −3.47 (x) / −3.57 (y) eV; R² ≥ 0.998.
  The conduction-band edge moves down under tension almost linearly (Fig. 1c) — this is
  the dominant deformation potential in qTP2 and gives the shortest τ.
- **E1, holes:** Sr −1.92 (x) / +0.97 (y), Ca −2.24 (x) / +0.28 (y) eV. The y-direction
  hole E1 is small because the valence-band edge is almost insensitive to y strain
  (Fig. 1b): the VBM shift is only +11.8 / −6.9 meV for Sr and +3.2 / −3.2 meV for Ca
  between −1% and +1%. Ca y hole has R² 0.930; the value 0.28 eV makes τ ∝ 1/E1² very
  large (see below).
- **Reference:** the vacuum-mean E1 is the primary value. The core reference shifts E1 by
  0.4–0.6 eV (Table 3); the upper/lower vacuum levels alone would give a large spread
  because the dipole step changes with strain. The mean is the common zero of the sheet.
- **Fits:** all E1 fits have R² ≥ 0.975 except Ca y hole (0.930); no fit is below 0.9.

### 2.3 DPT relaxation times and power factors

![Figure 3](../figures/fig3_dpt_stage5_e1_pf.png)

*Figure 3. Left: |E1| (vacuum-mean reference) for the four directions and two carriers.
Right: DPT PF at 300 K (range over the two HSE treatments, log scale). The p-y points
(Sr 1635–2177, Ca 20720–23240 μW cm⁻¹ K⁻²) are formal acoustic-phonon upper bounds
dominated by the small E1; they are not predictions.*

**τ_Takagi (300 K, s):**

| system | x n | x p | y n | y p |
|---|---|---|---|---|
| Sr@qTP2 | 1.36e-13 | 5.33e-13 | 1.15e-13 | 2.13e-12 |
| Ca@qTP2 | 1.15e-13 | 3.91e-13 | 1.11e-13 | 2.50e-11 |

**DPT PF (300 K, μW cm⁻¹ K⁻²; rigid–hsek range; τ_eff at PFmax):**

| system | carrier | direction | E1 (eV) | τ_eff (s) | PF | fixed-τ PF |
|---|---|---|---|---|---|---|
| Sr@qTP2 | n | x | −3.496 | 6.1–7.8e-14 | **126–162** | 20.7–21.6 |
| Sr@qTP2 | p | x | −1.924 | 2.8–3.2e-13 | 77–115 | 24.9–26.9 (p, y) |
| Sr@qTP2 | n | y | −3.825 | 7.4–8.5e-14 | 35–48 | — |
| Sr@qTP2 | p | y | +0.970 | 9.7e-13–1.2e-12 | 1635–2177 (upper bound) | — |
| Ca@qTP2 | n | x | −3.474 | 5.5–7.3e-14 | **113–147** | 20.8–22.1 |
| Ca@qTP2 | p | x | −2.236 | 1.8–2.1e-13 | 54–85 | 23.3–25.4 (p, y) |
| Ca@qTP2 | n | y | −3.566 | 7.0–8.5e-14 | 27–41 | — |
| Ca@qTP2 | p | y | +0.282 | 1.1e-11–1.3e-11 | 20720–23240 (formal) | — |

*Table 4. DPT transport summary for the two new systems at 300 K. "fixed-τ PF" is the
τ = 1e-14 s value from the power-factor screening (best direction: x for electrons, y
for holes). The full 300/500/700 K table with S, n_2D, κ_e and ZT(k_L) is in
data/dpt_stage5_pf.csv.*

Interpretation:

1. **n-type x is the reliable, high-PF direction.** E1 ≈ −3.5 eV is large enough for a
   well-defined linear fit (R² 0.998–1.000), τ ≈ 1.1–1.4e-13 s and PF = 113–162, about
   6–7× the fixed-τ value. qHP full-fill n-type x remains higher (Ca 927–1257, Ba
   1195–1637) because its E1 is 3× smaller and its τ is ~1e-12 s.
2. **p-type x is the reliable hole direction** (Sr 77–115, Ca 54–85; τ_eff 2–3e-13 s).
   **p-type y is not reliable as a prediction:** E1 = 0.97 (Sr) / 0.28 eV (Ca) gives
   τ_eff ~1e-12 / 1e-11 s and PF 1635–2177 / 20720–23240. This is the 1/E1² divergence
   of the acoustic-phonon model already noted for qTP2-pristine n,x (E1 −0.38 eV); other
   scattering (polar optical phonons, disorder, polarons) will dominate and cut τ by
   orders of magnitude. Do not quote these p-y values as predictions; if a p-type qTP2
   number is needed, use the x direction and state that it is an acoustic-only upper
   bound.
3. **ZT(k_L = 5 W m⁻¹ K⁻¹, 300 K)** follows the same pattern: n-x 0.53–0.70 (Sr/Ca),
   p-x 0.30–0.60, p-y 3.5–11.1 (upper bounds). The p-y values are not predictive for the
   same reason. The full ZT(k_L) columns are in data/dpt_stage5_pf.csv.
4. **Sr vs Ca:** the two are similar; Ca has slightly larger E1 in the reliable x
   directions (shorter τ, lower PF), while Sr's smaller gap makes its E1 (and the p-y
   upper bound) more extreme. For the reliable n-x/x-p directions Sr is slightly ahead.
5. **Band overlap in Sr under tension** does not change the transport calculation (which
   uses the unstrained cell); it does mean the strain series crosses a gap-closing region,
   so the E1 values of the near-zero-gap Sr system should be treated as less robust than
   Ca's. The R² of the Sr hole y fit is 0.975 (still linear).

These results are integrated into `calculations/transport_dpt_2026-12-25/` (six systems;
SERIES now includes Sr_qTP2 and Ca_qTP2), into
`filling_series_2026-12-25/data/filling_series.csv` (DPT PF columns of qTP2 Sr/Ca), and
into the paper fig. 4 and report; the paper's statement about "qHP higher with DPT τ" is
now qualified: it holds for n-type, while the p-type qTP2 y value is an upper bound.

---

## 3. Metal Hessians in qTP2

| System | mode | frequency (THz) | character | in-plane fraction | metal (dx, dy, dz) |
|---|---|---|---|---|---|
| Ca | 1 | 8.275 | out-of-plane | 0.00 | (-0.00, -0.00, 1.00) |
| Ca | 2 | 3.338 | in-plane | 1.00 | (1.00, -0.00, 0.00) |
| Ca | 3 | 3.195 | in-plane | 1.00 | (0.00, 1.00, 0.00) |
| Sr | 1 | 4.595 | out-of-plane | 0.00 | (-0.00, 0.00, 1.00) |
| Sr | 2 | 1.422 | in-plane | 1.00 | (1.00, -0.02, 0.00) |
| Sr | 3 | 1.356 | in-plane | 1.00 | (0.02, 1.00, -0.00) |
| Ba | 1 | 2.948 | out-of-plane | 0.00 | (0.00, -0.00, 1.00) |
| Ba | 2 | 0.852 | in-plane | 1.00 | (-0.45, 0.89, 0.01) |
| Ba | 3 | 0.828 | in-plane | 1.00 | (0.89, 0.45, -0.00) |

*Table 5. The three metal modes in qTP2 (cage fixed; metal-only finite differences).
Character from the metal displacement (in-plane vs out-of-plane).*

| Metal | qHP modes (THz) | qTP2 modes (THz) | qHP min | qTP2 min | shift of min | qTP2 lowest character |
|---|---|---|---|---|---|---|
| Ca | 3.483; 3.536; 3.659; 3.673; 8.327; 8.341 | 3.195; 3.338; 8.275 | 3.483 | 3.195 | -0.289 | in-plane |
| Sr | 1.838; 1.870; 2.257; 2.269; 4.722; 4.733 | 1.356; 1.422; 4.595 | 1.838 | 1.356 | -0.482 | in-plane |
| Ba | 1.232; 1.253; 1.683; 1.691; 3.128; 3.135 | 0.828; 0.852; 2.948 | 1.232 | 0.828 | -0.405 | in-plane |

*Table 6. qHP (round 4, 6 modes) vs qTP2 (this round, 3 modes) metal frequencies.*

![Figure 2](../figures/fig2_hessian_qhp_qtp2.png)

*Figure 2. Metal modes with the carbon cage fixed: qHP (open, 6 modes) vs qTP2 (filled,
3 modes).*

- **No imaginary frequency:** all 9 qTP2 modes are real; the metal sits in a local
  minimum of the cage potential. This is a local-stability statement, not a global
  structure check.
- **Two in-plane soft modes + one out-of-plane mode.** For all three metals the two lower
  modes are in-plane and the higher mode is out-of-plane: Ca 3.195/3.338 (in) and 8.275
  (out); Sr 1.356/1.422 (in) and 4.595 (out); Ba 0.828/0.852 (in) and 2.948 (out) THz.
  The out-of-plane confinement is much stiffer than the in-plane rattling.
- **Ordering:** Ba ≪ Sr < Ca; Ba in-plane 0.83–0.85 THz, Sr 1.36–1.42, Ca 3.19–3.34. The
  Ba in-plane doublet is rotated by ~27° from x/y (metal displacement 0.89/0.45), i.e.
  the easy rattling direction is not along the cell axes; the mode pair is a near-degenerate
  doublet.
- **qTP2 is softer than qHP:** the lowest mode drops by 0.29 (Ca), 0.48 (Sr) and 0.41
  (Ba) THz from qHP to qTP2; Ba qTP2 reaches 0.83 THz. The qTP2 cage provides a weaker
  in-plane restoring force for the metal.
- **Implications for κ_L:** Ba@qTP2 has the softest metal modes (0.83/0.85 THz) but its
  HSE gap is only 0.141 eV, below the 0.2 eV criterion; Sr@qTP2 combines a passing gap
  (0.338 eV) with a soft mode (1.36 THz); Ca@qTP2 has a larger gap (0.462 eV) but the
  stiffest metal (3.19 THz). This makes Sr@qTP2 and Ba@qHP (0.203 eV, 1.23 THz) the
  natural first candidates for lattice-thermal-conductivity calculations; full phonon
  spectra (not just the metal modes) are still needed to see whether the soft modes
  couple to the heat-carrying phonons.

---

## 4. Tasks 06/07 (Ba 50% SCF/DOS) and 08 (Ba@qHP 50% DPT): pending

| System | status | evidence |
|---|---|---|
| 06_SCF_DOS_Ba50_zigzag | not in this delivery; diverged under ALGO=Normal | collaborator: ran ~15 h, SCF energies reached ~1e8 eV, repeated BRMIX; job stopped and raw output kept; retry planned with the 1b_scf_algo_all fallback |
| 07_SCF_DOS_Ba50_double_rows | not in this delivery; diverged under ALGO=Normal | collaborator: ran ~17 h, SCF energies reached ~1e8 eV, error "Sub-Space-Matrix is not hermitian"; job stopped and raw output kept; retry planned with 1b_scf_algo_all |
| 08_DPT_Ba50_qHP | not yet run | Ba@qHP 50% strain series; input in inputs/transport_stage6_dpt_inputs/Ba_qHP_50pct |

*Table 7. Pending/failed items of this delivery.*

The two Ba 50% SCF/DOS jobs are the stage-5 follow-up of the EDWAV-interrupted relaxations
of round 7 (zigzag and double rows, last Fmax 0.025/0.031 eV/Å). The plan was a single
1_scf → 2_dos on the last geometry, with ALGO = Normal and an automatic 1b_scf_algo_all
fallback. Both jobs ran ~15 and ~17 h, diverged to electronic energies ~10^8 eV (one with
repeated BRMIX, one with "Sub-Space-Matrix is not hermitian"), and were stopped; the raw
output is kept and the 1b_scf_algo_all fallback will be tried. **No SCF, DOS, gap or
ordering energy for the two Ba 50% arrangements is available in this delivery**; the
preliminary gaps/ordering energies from the interrupted relaxations (round 7 /
transport_screening_2026-12-25) remain preliminary and should not be quoted as confirmed.
The ordered 50% arrangement (round 5/6) is unaffected.

Task 08 (Ba@qHP 50% DPT, 9 strains) has not been run; its input is in
inputs/transport_stage6_dpt_inputs/Ba_qHP_50pct.

---

## 5. What this establishes, and what it does not

**Establishes:**

1. Sr@qTP2 and Ca@qTP2 DPT strain series are complete and converged (9 relax + 9 static
   each; normal end, EDIFF, Fmax ≤ 0.01 eV/Å).
2. C2D: Sr 143.3/145.6, Ca 144.2/146.5 N/m; E1 (vacuum-mean): Sr n −3.50/−3.83, p
   −1.92/+0.97 eV; Ca n −3.47/−3.57, p −2.24/+0.28 eV, with R² ≥ 0.975 except Ca y hole
   0.930.
3. Sr@qTP2 has a PBE band overlap under tension (x +1.0%, y +0.5%, y +1.0%); Ca@qTP2
   stays positive at all ±1% strains.
4. DPT τ/PF: the reliable n-x direction gives PF 126–162 (Sr) / 113–147 (Ca) at 300 K,
   with τ_Takagi 1.2–1.4e-13 s; p-y gives 1635–2177 / 20720–23240 only as a formal
   acoustic upper bound (E1 0.97/0.28 eV, 1/E1² divergence).
5. qTP2 metal modes: Ca 3.19/3.34/8.27, Sr 1.36/1.42/4.60, Ba 0.83/0.85/2.95 THz; no
   imaginary frequency; qTP2 is softer than qHP for all three metals.

**Does not establish:**

1. **Any Ba 50% arrangement SCF/DOS, gap or ordering energy.** 06/07 diverged and are
   pending the 1b_scf_algo_all retry; the preliminary numbers from the interrupted
   relaxations are not confirmed.
2. **A predictive τ or ZT.** DPT is acoustic-only and an upper bound; the qTP2 p-y
   values in particular are not predictive. Polar optical phonons (needs dielectric
   tensor and Born charges, e.g. AMSET), disorder and polarons are not included.
3. **That a smaller E1 means a better material.** A tiny E1 means acoustic scattering is
   weak, but other scattering mechanisms then dominate; the huge formal PF/ZT of Ca p-y
   is a red flag for the model, not a prediction.
4. **A global stability check.** The Hessian only tests the metal inside the frozen cage;
   full phonons/AIMD are still needed.
5. **The effect of the Sr band overlap on the actual transport** (unstrained bands are
   used; the overlap only appears under tension and affects the E1 fit region).
6. **Ba@qHP 50% DPT** or any 25/75% filling.

---

## 6. Next steps

1. **Ba 50% 06/07:** try the 1b_scf_algo_all fallback; if SCF still diverges, check mixing
   (AMIX/BMIX, ALGO = All, SIGMA) and whether the last geometry is metallic; a single SCF
   at the last geometry is enough to test the gap and ordering energy (no further
   relaxation needed, since Fmax was 0.025/0.031 eV/Å and the last energy change was
   0.4/0.8 meV). Use the equivalent k-meshes (2x1: 4x6x1; 1x2: 8x3x1) for the ordering
   energy.
2. **Ba@qHP 50% DPT (task 08)** if the 50% arrangement remains a candidate.
3. **Polar optical phonon scattering** (AMSET or equivalent) for Sr/Ca@qTP2 and Ca/Ba@qHP
   — this is now the main missing piece for a predictive τ, especially for the small-E1
   p-y directions.
4. **Full phonon spectra / κ_L** for the candidates: Sr@qTP2 (gap 0.338, 1.36 THz),
   Ba@qHP (0.203, 1.23 THz), Ca@qHP (0.327, 3.48 THz), with pristine qHP/qTP2 as
   references; AIMD + ML force field → phono3py/HNEMD.
5. **HSE k-mesh confirmation** for the qTP2 gaps and band overlap (4x4x1 currently).
6. **25/75% filling:** the inputs are ready in `inputs/transport_stage7_filling_inputs/` (10
   jobs; first trial runs Ba_qHP_25pct and Sr_qTP2_50pct); DPT strain series for partial
   fillings are only decided after their band structures exist. T1–T3 are not re-submitted.

---

## 7. Data and reproduction

    calculations/round8_2026-12-26/
        report/transport_stage5_2026-12-26.md     this document
        data/dpt_strains.csv / .md                per-strain energies, band edges, vacuum, core, relax
        data/dpt_stage5_fits.csv / .md            DPT fits (vacmean + core/upper/lower)
        data/dpt_stage5_independent.csv           independent C2D/E1/R2 recomputation (8/8 match)
        data/dpt_stage5_pf.csv / .md              DPT transport summary (300/500/700 K)
        data/hessian_qTP2.csv / .md               qTP2 modes and polarization
        data/hessian_comparison.csv / .md         qHP vs qTP2
        data/verification.csv / .md               convergence and verification counts
        data/failure_records_stage5.json / .md    pending 06/07/08 records
        figures/fig1_dpt_strain_series.png
        figures/fig2_hessian_qhp_qtp2.png
        figures/fig3_dpt_stage5_e1_pf.png
        calculations/dpt/{Sr_qTP2,Ca_qTP2}/<strain>/{1_relax,2_static}/  inputs, OUTCAR.gz,
                                                 EIGENVAL.gz, OSZICAR, vasp.log
        calculations/hessian/{Ca,Sr,Ba}_qTP2/vasp/  inputs, OUTCAR.gz, EIGENVAL.gz, logs
        scripts/analyze_round8.py                 verifies raw files, recomputes DPT fits, parses Hessians
        scripts/make_round8_tables.py             re-renders tables
        scripts/make_round8_figures.py            re-draws figures
        audit/sha256_tarballs.txt                 checksums of the five delivered tarballs
        docs/README_delivery.md                   provenance and omissions

Reproduce with:

    cd calculations/round8_2026-12-26
    python3 scripts/analyze_round8.py
    python3 scripts/make_round8_tables.py
    python3 scripts/make_round8_figures.py

The DPT fits/transport are produced by
`calculations/transport_dpt_2026-12-25/scripts/run_dpt.py` (needs BoltzTraP2; SERIES now
includes round8_2026-12-26/calculations/dpt/Sr_qTP2 and Ca_qTP2). `analyze_round8.py`
recomputes the fits independently and confirms 8/8 matches. Running run_dpt.py with a
different BoltzTraP2 version gives tiny (< 0.1%) differences in the rigid curves; the
existing four systems' curves were kept unchanged.

Not included: POTCAR (absent from the source), DOSCAR/IBZKPT/XDATCAR (small, omitted),
3D LOCPOT (not in the source; the vacuum levels are in OUTCAR), the 06/07 raw output
(kept by the collaborator; not delivered), and the full extracted package (37 MB in the
workspace).

---

## Appendix A - verification

| Check | Result | Total / note |
|---|---|---|
| Sr_qTP2 relax (9) | 9 | 9 |
| Sr_qTP2 static (9) | 9 | 9 |
| Sr_qTP2 static gap@eps_0 | 0.0156 |  |
| Sr_qTP2 overlap strains (gap<0) | 3 | x_p1.0pct; y_p0.5pct; y_p1.0pct |
| Sr_qTP2 relax Fmax max (eV/A) | 0.0096 |  |
| Sr_qTP2 relax steps min-max | 6-20 |  |
| Ca_qTP2 relax (9) | 9 | 9 |
| Ca_qTP2 static (9) | 9 | 9 |
| Ca_qTP2 static gap@eps_0 | 0.1168 |  |
| Ca_qTP2 overlap strains (gap<0) | 0 |  |
| Ca_qTP2 relax Fmax max (eV/A) | 0.01 |  |
| Ca_qTP2 relax steps min-max | 4-20 |  |
| qTP2 Hessian runs normal/EDIFF | 3 | 3 |
| qTP2 Hessian imaginary modes | 0 | 9 |
| independent DPT fits matching transport_dpt | 8 | 8 |

---

## Appendix B - DPT fits

| System | dir | carrier | C2D (N/m) | C2D R2 | E1 vacmean (eV) | R2 | E1 core | E1 upper | E1 lower | m_x / m_y (m_e) | tau_Takagi (s) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Sr_qTP2 | x | n | 143.3 | 1.000 | -3.496 | 1.000 | -2.938 | -3.366 | -3.626 | 0.61 / 1.79 | 1.36e-13 |
| Sr_qTP2 | x | p | 143.3 | 1.000 | -1.924 | 0.997 | -1.366 | -1.794 | -2.054 | 1.48 / 0.52 | 5.33e-13 |
| Sr_qTP2 | y | n | 145.6 | 1.000 | -3.825 | 0.998 | -3.224 | -3.675 | -3.975 | 0.61 / 1.79 | 1.15e-13 |
| Sr_qTP2 | y | p | 145.6 | 1.000 | 0.970 | 0.975 | 1.571 | 1.120 | 0.820 | 1.48 / 0.52 | 2.13e-12 |
| Ca_qTP2 | x | n | 144.2 | 1.000 | -3.474 | 0.998 | -2.751 | -3.384 | -3.564 | 0.70 / 2.27 | 1.15e-13 |
| Ca_qTP2 | x | p | 144.2 | 1.000 | -2.236 | 0.999 | -1.513 | -2.146 | -2.326 | 1.42 / 0.56 | 3.91e-13 |
| Ca_qTP2 | y | n | 146.5 | 1.000 | -3.566 | 0.999 | -2.639 | -3.586 | -3.546 | 0.70 / 2.27 | 1.11e-13 |
| Ca_qTP2 | y | p | 146.5 | 1.000 | 0.282 | 0.930 | 1.208 | 0.262 | 0.302 | 1.42 / 0.56 | 2.50e-11 |

---

## Appendix C - Hessian modes

| System | mode | frequency (THz) | character | in-plane fraction | metal (dx, dy, dz) |
|---|---|---|---|---|---|
| Ca | 1 | 8.275 | out-of-plane | 0.00 | (-0.00, -0.00, 1.00) |
| Ca | 2 | 3.338 | in-plane | 1.00 | (1.00, -0.00, 0.00) |
| Ca | 3 | 3.195 | in-plane | 1.00 | (0.00, 1.00, 0.00) |
| Sr | 1 | 4.595 | out-of-plane | 0.00 | (-0.00, 0.00, 1.00) |
| Sr | 2 | 1.422 | in-plane | 1.00 | (1.00, -0.02, 0.00) |
| Sr | 3 | 1.356 | in-plane | 1.00 | (0.02, 1.00, -0.00) |
| Ba | 1 | 2.948 | out-of-plane | 0.00 | (0.00, -0.00, 1.00) |
| Ba | 2 | 0.852 | in-plane | 1.00 | (-0.45, 0.89, 0.01) |
| Ba | 3 | 0.828 | in-plane | 1.00 | (0.89, 0.45, -0.00) |

---

## Appendix D - qHP vs qTP2 Hessian

| Metal | qHP modes (THz) | qTP2 modes (THz) | qHP min | qTP2 min | shift of min | qTP2 lowest character |
|---|---|---|---|---|---|---|
| Ca | 3.483; 3.536; 3.659; 3.673; 8.327; 8.341 | 3.195; 3.338; 8.275 | 3.483 | 3.195 | -0.289 | in-plane |
| Sr | 1.838; 1.870; 2.257; 2.269; 4.722; 4.733 | 1.356; 1.422; 4.595 | 1.838 | 1.356 | -0.482 | in-plane |
| Ba | 1.232; 1.253; 1.683; 1.691; 3.128; 3.135 | 0.828; 0.852; 2.948 | 1.232 | 0.828 | -0.405 | in-plane |

---

## Appendix E - pending/failed records

| System | status | evidence |
|---|---|---|
| 06_SCF_DOS_Ba50_zigzag | not in this delivery; diverged under ALGO=Normal | collaborator: ran ~15 h, SCF energies reached ~1e8 eV, repeated BRMIX; job stopped and raw output kept; retry planned with the 1b_scf_algo_all fallback |
| 07_SCF_DOS_Ba50_double_rows | not in this delivery; diverged under ALGO=Normal | collaborator: ran ~17 h, SCF energies reached ~1e8 eV, error "Sub-Space-Matrix is not hermitian"; job stopped and raw output kept; retry planned with 1b_scf_algo_all |
| 08_DPT_Ba50_qHP | not yet run | Ba@qHP 50% strain series; input in inputs/transport_stage6_dpt_inputs/Ba_qHP_50pct |
