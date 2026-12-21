# Transport stage 1: electronic structure, BoltzTraP2 input and metal rattling modes

Systems: pristine qHP and qTP2 (references); Ba, Sr, Ca @qHP (off-centre metals);
Na, Cs @qHP (centred metals, control group). Structures are the relaxed CONTCARs
(PBE+D3, monolayer, c = 25 A). All are non-magnetic, so `ISPIN = 1`.

| Folder | Purpose | Depends on |
|---|---|---|
| `1_scf` | static, k 8x6x1 (qHP) / 8x8x1 (qTP2); writes CHGCAR and AECCAR0/2 for Bader | - |
| `2_bands` | band structure G-X-U-Y-G | CHGCAR from `1_scf` (copied by run.slurm) |
| `3_dense_dos_boltztrap` | dense mesh 16x9x1 / 16x16x1, tetrahedron DOS; its vasprun.xml is the BoltzTraP2 input | CHGCAR from `1_scf` |
| `4_metal_hessian` | finite displacements of the metal atoms only (cage frozen): rattling frequencies | - |
| `5_hse_gap_optional` | HSE06 single point, band gap of the pristine networks | - |

Order: `1_scf` and `4_metal_hessian` first (in parallel), then `2_bands` and `3_dense_dos_boltztrap`.

Notes
- Bader: `chgsum.pl AECCAR0 AECCAR2` then `bader CHGCAR -ref CHGCAR_sum`.
- `4_metal_hessian` freezes the cage, so its frequencies are upper bounds for the rattling modes;
  read them from the OUTCAR eigenvalue list (12 modes for two metals).
- 2D units: report conductance per sheet, or state the thickness used (about 7 A) when converting.
