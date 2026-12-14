# Transport stage 2: what to run next

Four parts. Parts B and C need no new VASP run; they post-process the stage-1 outputs on the cluster.

| Part | Folder | What | VASP runs |
|---|---|---|---|
| A | `hse_gap/` + `../transport_stage1_inputs/qHP_pristine/5_hse_gap_optional` | HSE06 gap of pristine qHP (rerun, D3-HSE parameters now set) and of Ca, Sr, Ba@qHP | 4 |
| B | `boltztrap2/` | Seebeck, sheet conductance/tau, power factor/tau vs mu and T for all 7 stage-1 systems | 0 |
| C | `bader/` | electrons transferred from each metal to the C60 network | 0 |
| D | `partial_filling_25pct/` | qHP 2x1 supercell with 1 Ba or 1 Ca in 4 cages (241 atoms): relax -> scf -> dense mesh, then part B on it | 6 |

## A. HSE gaps (most important)
Submit the 4 folders with `sbatch run.slurm`. Read the gap from OUTCAR/EIGENVAL (highest occupied vs lowest
unoccupied over all k points). This decides whether the alkaline-earth networks are narrow-gap semiconductors
(useful for thermoelectrics) or semimetals. VASP has no D3(BJ) defaults for hybrids, hence
`VDW_A1 = 0.383`, `VDW_A2 = 5.685`, `VDW_S8 = 2.310`.

## B. BoltzTraP2
    pip install BoltzTraP2
    cd boltztrap2 && ./run_all.sh /path/to/transport_stage1
It reads `<system>/3_dense_dos_boltztrap/vasprun.xml`, writes `results/btp2_<system>.csv` and prints the best
n- and p-type power factor per temperature. Notes:
- The dense runs used `ISYM = 0`; the script keeps only symmetry-irreducible k points before fitting (the fit
  fails otherwise) and raises the interpolation multiplier automatically for the 2D cell.
- Sheet quantities (S s^-1, W K^-2 s^-1) do not depend on the vacuum; the `*_teff_*` columns divide by an
  effective thickness of 7 A (change with `--teff`). Everything is per relaxation time tau.
- Tested on a two-band model with a known answer (symmetric n/p Seebeck, zero carriers at mid-gap, sheet values
  identical within 2 % for two vacuum lengths). The VASP reader itself is BoltzTraP2's own; run one system first.

## C. Bader
    cd bader && ./run_bader.sh /path/to/transport_stage1
Needs `bader` and `chgsum.pl` (VTST) and the AECCAR0/AECCAR2/CHGCAR/POTCAR already in each `1_scf`.
Writes `bader_summary.txt`: charge on each metal and electrons gained by the carbon network.

## D. 25% filling
`1_relax` (ISIF = 3 in-plane, k 2x3x1) -> `2_scf` (copies `../1_relax/CONTCAR`) -> `3_dense_dos_boltztrap`
(copies CONTCAR and `../2_scf/CHGCAR`). Submit them one after another. Then run part B on
`partial_filling_25pct`. Purpose: lower carrier density (1 metal per 4 cages) and a check of the rigid-band picture.
