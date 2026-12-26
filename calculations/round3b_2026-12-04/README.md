# Round 3b results, 2026-12-04: 3d metals and Cs qHP

This folder contains the round-3b calculations for the 3d metals Sc, Ti, V, Cr, Mn, Fe, Co,
Ni, Cu and Zn (bulk references, isolated-cage spin states, high/low-spin qHP and qTP2
networks) plus the missing Cs qHP run.

The full analysis is in **report/round3b_2026-12-04_results.md**.

## Key results

1. **Only 43 of 68 runs are usable.** The failures are concentrated in the qHP networks of
   the middle 3d metals. qHP is usable for 6/18 attempts (Co, Cr, Zn, Cs); qTP2 for 10/17
   (Co, Cr, Cu, Ni, Sc, Ti, Zn). **Fe, Mn and V have no usable network result**; Ni, Cu, Sc
   and Ti have qTP2 only.
2. **All usable 3d metals are metastable against their bulk metal:** Sc +0.84 (isolated) /
   +1.14 (qTP2); Zn +0.92 / +0.89 (qHP) / +0.87 (qTP2); Ti +2.22 / +2.70; V +3.23
   (isolated only); Cu +3.40 / +3.31; Mn +3.77 (isolated only); Cr +4.10 / +3.57 / +3.61;
   Fe +4.14 (isolated only); Co +4.57 / +4.34 / +4.40; Ni +4.54 (qTP2 only).
3. **Cr and Co stabilise qHP polymerisation:** Cr -1.05 eV per two cages, Co -0.45; Zn and
   Cu weakly (-0.05 to -0.09); Sc and Ti destabilise qTP2 (+0.30, +0.49 per cage).
4. **Cs qHP completes the s-block series:** binding -0.648 eV per Cs (best host), qHP
   polymerisation effect -0.270 eV per two cages.
5. **Isolated 3d spin states:** Sc doublet, Ti singlet, V doublet, Cr singlet, Mn 5-unpaired,
   Fe 2-unpaired, Co 3-unpaired (only converged state), Cu doublet, Zn singlet; Ni failed.
   These are plain PBE values (no +U).
6. **Geometry:** Sc/Ti/V/Cr/Fe bind to the isolated cage wall (1.6-1.9 A off-centre, M-C
   2.0-2.3 A); Co, Cu and Zn stay near the centre. In the networks, Co, Cr, Cu, Ni and Zn are
   centred (0.01-0.03 A); Sc and Ti in qTP2 remain wall-bound (1.6-1.7 A).
7. **Cages and networks are intact in every usable run:** 90/188/94 C-C bonds, longest bond
   1.627 A, all metals inside, network stress below 0.5 kB.

## Caveats

- **PBE, no DFT+U.** 3d spin-state ordering and moments may change with +U/hybrids.
- **Convergence bias:** the usable subset is not a random sample; Fe/Mn/V networks are
  missing because the SCF failed, not because they were found unfavourable.
- **Bulk references still include D3(BJ)** and are contracted and partly stressed
  (2-13 kB). Binding energies are conservative and uncertain by ~0.3-0.5 eV.
- No free-atom references, no exohedral competitors, all calculations at 0 K.
- The qHP reference is the older ring-opened model.
- Cs isolated/bulk/qTP2 values are taken from round 3a.

## Contents

    report/round3b_2026-12-04_results.md   full report
    data/round3b_cases.csv / .json         per-case results and status
    data/round3b_per_metal.csv / .json     per-metal summary
    data/round3b_d3_energies.csv           total energy and its D3 part of every run (from the OUTCAR files in the
                                           release), written by scripts/d3_energies_from_release.py
    data/round3b_per_metal.md              Appendix A, generated
    data/round3b_cases.md                  Appendix B, generated
    data/round3b_status_matrix.md          Appendix C, generated
    figures/fig1_convergence_matrix.png
    figures/fig2_binding_3d.png
    figures/fig3_polymerisation_3d.png
    figures/fig4_spin_states_3d.png
    calculations/<M>/<case>/               INCAR, POSCAR, KPOINTS, OSZICAR, CONTCAR, vasp.log,
                                           Slurm files (no OUTCAR)
    audit/README.txt                       original provenance note
    audit/FILE_INVENTORY.txt               original file inventory
    audit/potcar_titles.txt                POTCAR dataset titles (no POTCAR content)
    docs/README_package.txt                original round-3b provenance note
    scripts/analyze_round3b.py             re-derives the data files
    scripts/make_round3b_tables.py         re-renders the tables
    scripts/make_round3b_figures.py        re-draws the figures

## Raw OUTCARs

The raw OUTCARs are not in the repository (they would add about 100 MB). The complete raw tree,
with POTCAR excluded, is provided as a GitHub Release asset:

    round3b_3d_plus_Cs_qHP_no_POTCAR.tar.gz

Download: https://github.com/andy-lane-z/c60-endohedral-metal-screening/releases/tag/round3b-2026-12-04

Extract it next to this folder and run:

    cd round3b_2026-12-04
    python scripts/analyze_round3b.py ../round3b_3d_plus_Cs_qHP
    python scripts/make_round3b_tables.py
    python scripts/make_round3b_figures.py

## Data policy

POTCAR, WAVECAR, CHGCAR and vasprun.xml are excluded (VASP licence and size). The repository
copy keeps the inputs, final structures, OSZICAR files and per-run logs; the release asset keeps
the full OUTCARs and the remaining raw files. OUTCAR files in the asset are unmodified.
