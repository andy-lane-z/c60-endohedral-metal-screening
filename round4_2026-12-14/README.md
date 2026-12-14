# Round 4 results, 2026-12-14: 4d isolated screening and transport stage 1

This folder contains two related parts of the 2026-12-14 delivery (source: C60_1207_results):

1. **4d isolated screening** (round3c): 10 metals Y, Zr, Nb, Mo, Tc, Ru, Rh, Pd, Ag, Cd; bulk
   references and fixed-spin isolated M@C60 cages. Full report:
   **report/4d_isolated_2026-12-14.md**.
2. **Transport stage 1**: Ba, Ca, Cs, Na, Sr in qHP plus pristine qHP and qTP2; SCF, bands,
   dense DOS, metal-site Hessian and an HSE gap check. Full report:
   **report/transport_stage1_2026-12-14.md**.

The 4d networks (qHP/qTP2) have not been run yet; this delivery contains only the isolated
4d stage.

## Key results - 4d isolated (33 calculations: 10 bulk + 23 isolated)

- **All ten 4d metals are metastable against bulk metal** (binding per metal): Y +0.50,
  Cd +0.80, Zr +2.23, Ag +2.56, Pd +3.18, Nb +4.34, Mo +5.31, Rh +5.32, Tc +6.02,
  Ru +6.26 eV. 22 of 23 isolated runs are usable; the Pd 2-unpaired run was cancelled.
- **Ground-state spins:** Y d1, Zr d0, Nb d1, Mo d0, Tc d1, Ru 2u, Rh d1, Pd d0, Ag d1,
  Cd d0. Splittings 0.24-1.88 eV (PBE, no +U).
- **Position switch:** Y-Ru bind to the cage wall (1.43-1.84 A off-centre, M-C 2.05-2.31 A);
  Rh-Pd-Ag-Cd are centred (0.003-0.018 A, M-C 3.54-3.56 A). In Mo, Ru and Tc the higher-spin
  states are centred while the ground state is wall-bound.
- **Cages intact:** 90 C-C bonds, longest bond 1.50 A, all metals inside.
- **Caveats:** bulk references still contain D3(BJ) and carry 0.1-3.1 kB stress (binding
  uncertain by ~0.2-0.4 eV); no free-atom or exohedral references; 0 K; no 4d network data.

## Key results - transport stage 1 (28 runs)

- **Pristine networks are semiconductors at PBE:** qHP direct gap 0.898 eV; qTP2 indirect
  gap 0.964 eV (direct 1.130 eV). HSE06 for qTP2: 1.523 eV (direct 1.668 eV). The qHP HSE
  run failed because VDW_A1/A2/S8 (and AEXX) were missing from its INCAR; this is a
  fixable input error.
- **Doping closes the gap:** Ba and Sr qHP are zero-gap semimetals (gap 0.001 eV, N(EF) 4.1
  and 4.5 states/eV/cell); Ca qHP is a small-gap semiconductor (0.040 eV, N(EF) = 0);
  Na and Cs qHP are metallic (indirect gap -0.068/-0.075 eV; N(EF) 35/42).
- **Metal sites locally stable:** all six partial-Hessian modes are real for all five
  doped qHP systems: Ba 1.23-3.13, Ca 3.48-8.34, Cs 1.66-1.84, Na 1.61-2.05, Sr
  1.84-4.73 THz. Ca is the stiffest, Na/Cs the softest.
- **Not yet available:** Boltztrap transport coefficients, Bader charges, qHP HSE gap,
  HSE for the doped systems, full phonons, SOC, temperature dependence.

## Contents

    report/4d_isolated_2026-12-14.md      4d isolated report
    report/transport_stage1_2026-12-14.md transport stage-1 report
    data/4d_isolated_cases.csv / .json    per-case results (33)
    data/4d_isolated_per_metal.csv / .json per-metal summary (10)
    data/4d_isolated_per_metal.md, 4d_isolated_cases.md   generated tables
    data/transport_stage1.csv / .json     per-system summary (7)
    data/transport_dos_near_ef.csv        total DOS within +/-1.5 eV of E_F
    data/transport_hessian.csv            six metal modes per doped qHP system
    data/transport_stage1.md, transport_hessian.md  generated tables
    figures/fig1_4d_binding_positions.png
    figures/fig2_4d_spin_states.png
    figures/fig3_dos_near_ef.png
    figures/fig4_metal_hessian.png
    calculations/4d_isolated/<M>/<case>/  INCAR, POSCAR, KPOINTS, OSZICAR, CONTCAR,
                                          OUTCAR.gz, vasp.log, Slurm files
    calculations/transport_stage1/<system>/<step>/  INCAR, POSCAR, CONTCAR, KPOINTS,
                                          OSZICAR, EIGENVAL.gz, OUTCAR.gz, DYNMAT,
                                          vasp.log, Slurm files
    audit/task_summary.csv                original 61-row review table
    audit/slurm_history.txt               original Slurm history
    docs/README_delivery.md               provenance and what was omitted
    scripts/analyze_4d_isolated.py        re-derives the 4d data
    scripts/analyze_transport_stage1.py   re-derives the transport data
    scripts/make_round4_tables.py         re-renders the tables
    scripts/make_round4_figures.py        re-draws the figures

## Reproduce

    cd round4_2026-12-14
    python scripts/analyze_4d_isolated.py
    python scripts/analyze_transport_stage1.py
    python scripts/make_round4_tables.py
    python scripts/make_round4_figures.py

The transport script reads OUTCAR/EIGENVAL/DYNMAT from the repository and, when available,
the DOSCAR files from the extracted delivery (pass the transport_stage1_inputs path as the
first argument); otherwise it keeps the saved DOS curve in data/.

## Data policy

- Included in the repository: all inputs, final structures, OSZICAR, OUTCAR.gz, EIGENVAL.gz
  (transport), DYNMAT, logs and Slurm files for the 61 cases (36 MB).
- Not included: POTCAR, WAVECAR, CHGCAR, DOSCAR (0.5 GB), PROCAR (5.2 GB), vasprun.xml
  (6.6 GB). The extracted delivery is 12 GB and remains in the workspace; the original
  archive is C60_1207_results_20261214_135406.tar.gz (635 MB).
- The DOSCAR-derived N(EF) and near-E_F DOS curves are saved in data/.
