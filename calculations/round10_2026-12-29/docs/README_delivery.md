# Round 10 delivery: provenance

Deliveries (2026-12-29):
- 17_Ba_qHP_25pct.tar.gz, sha256 88dc858536f50b54d9259720bc4c3f928e8e462688fd59943d8dc8ae32f1fb7a:
  1_relax (start, run_1..run_4, main current run, inputs), 2_scf/3_dense/4_vibration inputs.
- C60_completed_08_31_39_40_20261229.zip, sha256 1d81573573863ba3b2d8719b47509db463033ecac2cf89f3c185676020453773:
  08_Ba_qHP_50pct (4_vibration, 9-point 6_strain), 31_Ba_qTP2_100pct (5-point 6_strain),
  39_Y_qHP_100pct (1_relax, 1b_spin, 2_scf, 3_dense, 4_vibration), 40_Y_qTP2_100pct (1_relax;
  2_scf/3_dense/4_vibration inputs only), plus
  cage_weights__39_Y_qHP_100pct__3_dense.csv.

Copied unchanged to calculations/round10_2026-12-29/calculations/...; no POTCAR. OUTCAR and
EIGENVAL >100 kB gzipped; other files plain. The raw archives remain in the workspace
(C60_17_Ba25_20261229, C60_completed_08_31_39_40_20261229).

Checks:
- Y binding: −0.7013 (qHP) from 1_relax −1087.38680829 and limit −1085.985616 with n=2; +0.8246
  (qTP2); delivered binding.txt -0.701 yes / 0.825 no. Fmax 0.0171/0.0170 (<0.02).
- Y@qHP modes: 119.4, 119.9, 128.2, 129.3, 273.6, 273.9 cm⁻¹; 3_dense PBE gap −0.1051 eV
  (metal, 502 electrons, 73 k, 336 bands); 2_scf magnetic moment 0.6003 μB; 1b_spin 0.0001 μB.
- 31 PBE gaps at eps_0, x±1%, y±1%: −0.1098, −0.1020, −0.1342, −0.0820, −0.1486 eV; HSE06
  0.14 eV; DPT marked tentative in deformation_potentials.csv.
- 08 modes 39.7, 56.5, 104.8 cm⁻¹; 9-point DPT C2D 182.3/134.5 N/m; n-x 171/354, n-y 39.5,
  p-x 8.8, p-y 0.2 μW cm⁻¹ K⁻²; flat-band caveat.
- 17: start 1 ionic step, run_1 7, run_2 4, run_3 5, run_4 2, main 3 → 22 ionic steps; EDWAV
  lines 64/64/8/64 in run_1..run_4; main has no General timing and Fmax 0.0719 eV/Å (241 atoms);
  2_scf+ inputs only.
- DPT old 6 systems' rows byte-identical before/after adding the new two (0 changes); 694 older
  table values compared, 0 differ; 37 structures 11/9/17; index 426.
- Y cage weights: 73 k of 144 (kweight 1/144) listed; projection sum 0.51–0.54; percentages
  relative within cage1+cage2+Y; bands 250–253 both spins; metal 7.0–9.1% in 251/252, 0.8% in
  253; cages 45–46% each. Not added to table 14 (metal; no VBM/CBM).
