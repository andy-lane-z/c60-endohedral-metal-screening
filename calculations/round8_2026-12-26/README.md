# Round 8 results, 2026-12-26: stage-5 DPT strains of Sr@qTP2 / Ca@qTP2 and qTP2 metal Hessians

> **Correction, 2026-12-26.** The DPT power factors and ZT below use only the deformation potential along the transport direction.
> With acoustic phonons of every direction included (`../transport_dpt_2026-12-25/README.md`), the 300 K values are: p, y 368–491 (Sr) / 459–514 (Ca)
> instead of 1635–2177 / 20720–23240; p, x 62–93 / 51–80; n, x 113–146 / 108–140; Ca@qHP n, x 455–618 instead of 926–1257; Ba@qHP n, x 1207–1653.
> The raw data, C2D, E1 and vibrational frequencies are unchanged.

This folder contains tasks 01–05 of the stage-5/6 task package
(C60_Stage5_01-05_20261226.zip, 7.1 MB, five tarballs): the deformation-potential strain
series of full-fill Sr@qTP2 and Ca@qTP2 (9 strains each) and the metal-only Hessians of
Ca, Sr, Ba in qTP2. Full report: **report/transport_stage5_2026-12-26.md**.

Tasks 06/07 (Ba 50% zigzag / double rows SCF + DOS) are **not in this delivery**: both
diverged under ALGO = Normal after ~15/17 h (energies ~10^8 eV; BRMIX / "Sub-Space-Matrix
is not hermitian"), raw output kept, 1b_scf_algo_all fallback pending. Task 08
(Ba@qHP 50% DPT) is not yet run. No Ba 50% SCF/DOS/gap/ordering result is confirmed here.

## Key results

- **All 36 DPT runs and 3 Hessian runs usable:** 18/18 relaxations converged (Fmax ≤ 0.01
  eV/Å; max 0.0096 Sr / 0.0100 Ca; 4–20 ionic steps), 18/18 statics normal + EDIFF,
  3/3 Hessians normal + EDIFF, 9/9 modes real (no imaginary frequency).
- **C2D:** Sr 143.3 (x) / 145.6 (y) N/m; Ca 144.2 / 146.5 N/m (R² 1.000). qTP2 is nearly
  isotropic, softer than qHP (Ca/Ba 183.3/148.2, 192.9/147.9) and close to pristine qTP2
  (144.8/150.3).
- **Band edges:** Sr has a PBE band overlap under tension at x +1.0% (−2.3 meV), y +0.5%
  (−11.9 meV), y +1.0% (−36.9 meV); eps_0 +15.6 meV, compression up to +57.6 meV. **Ca is
  positive at all ±1% strains** (77.4–154.1 meV; eps_0 116.8 meV).
- **E1 (vacuum-mean reference):** Sr e −3.496 (x) / −3.825 (y), h −1.924 / +0.970 eV;
  Ca e −3.474 / −3.566, h −2.236 / +0.282 eV. R² 0.975–1.000 except Ca y hole 0.930. The
  qTP2 E1 values are 2–3× larger than qHP full-fill (e.g. Ca x −1.29/−1.32 eV), so
  acoustic scattering is stronger.
- **DPT τ/PF (300 K, acoustic only):** reliable n-x: τ_Takagi 1.36e-13 (Sr) / 1.15e-13
  (Ca) s, PF **126–162** / **113–147** μW cm⁻¹ K⁻² (fixed-τ PF 20.7–21.6 / 20.8–22.1);
  p-x: 77–115 / 54–85. **p-y is an upper-bound artifact:** E1 0.97 (Sr) / 0.28 eV (Ca),
  τ 2.1e-12 / 2.5e-11 s, PF 1635–2177 / 20720–23240 — do not quote as predictions
  (1/E1² divergence; other scattering dominates).
- **qTP2 metal modes (cage fixed, THz):** Ca 3.195, 3.338 (in-plane), 8.275 (out); Sr
  1.356, 1.422 (in), 4.595 (out); Ba 0.828, 0.852 (in, rotated ~27°), 2.948 (out). **qTP2
  is softer than qHP** for all three (lowest: Ca 3.483→3.195, Sr 1.838→1.356, Ba
  1.232→0.828). Ba softest but qTP2 HSE gap only 0.141 eV; Sr@qTP2 combines gap 0.338 eV
  with 1.36 THz; Ca@qTP2 gap 0.462 eV but stiffest (3.19 THz).

## Integration

- DPT data are merged into `../transport_dpt_2026-12-25/` (six systems; SERIES includes
  Sr_qTP2 and Ca_qTP2; new `dpt_Sr_qTP2_rigid.csv.gz`, `dpt_Ca_qTP2_rigid.csv.gz`).
- `../filling_series_2026-12-25/data/filling_series.csv` now has DPT PF for qTP2 Sr/Ca
  (n-x 126–162 / 113–147; p-y 1635–2177 / 20720–23240 — p-y is the upper-bound artifact).
- Paper figures 4 and 5 and the paper report were regenerated (fig 4e/4f now include
  Sr/Ca@qTP2; fig 5a now includes the qTP2 modes).

## Contents

    report/transport_stage5_2026-12-26.md   full report
    data/dpt_strains.csv / .md               per-strain energies, band edges, vacuum, core
    data/dpt_stage5_fits.csv / .md           DPT fits (vacmean, core, upper, lower)
    data/dpt_stage5_independent.csv          independent recomputation (8/8 match)
    data/dpt_stage5_pf.csv / .md             DPT transport summary (300/500/700 K)
    data/hessian_qTP2.csv / .md              modes and polarization
    data/hessian_comparison.csv / .md        qHP vs qTP2
    data/verification.csv / .md              convergence and verification
    data/failure_records_stage5.json / .md   pending 06/07/08
    figures/fig1_dpt_strain_series.png
    figures/fig2_hessian_qhp_qtp2.png
    figures/fig3_dpt_stage5_e1_pf.png
    calculations/dpt/{Sr_qTP2,Ca_qTP2}/<strain>/{1_relax,2_static}/
    calculations/hessian/{Ca,Sr,Ba}_qTP2/vasp/
    scripts/analyze_round8.py, make_round8_tables.py, make_round8_figures.py
    audit/sha256_tarballs.txt
    docs/README_delivery.md

## Reproduce

    cd calculations/round8_2026-12-26
    python3 scripts/analyze_round8.py
    python3 scripts/make_round8_tables.py
    python3 scripts/make_round8_figures.py

## Data policy

- Included: inputs, OUTCAR.gz/EIGENVAL.gz, OSZICAR, vasp.log for 36 DPT runs + 3 Hessian
  runs; the full extracted package (37 MB) remains in the workspace.
- Not included: POTCAR (absent), DOSCAR/IBZKPT/XDATCAR (omitted), 3D LOCPOT (not in the
  source; vacuum levels are in OUTCAR), 06/07 raw output (kept by the collaborator).
