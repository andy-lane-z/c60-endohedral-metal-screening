# Round 4 delivery: provenance and scope

Source: C60_1207_results_20261214_135406 (delivered 2026-12-14; archive
C60_1207_results_20261214_135406.tar.gz, 635 MB; extracted tree 12 GB).

The extracted tree contains three parts:

1. results_review_20261214_135406/: task_summary.csv (61 rows), slurm_history.txt,
   current_queue.txt (empty). This is the review table used to classify the calculations.
2. round3c_4d_isolated_inputs/: the 4d isolated screening results (10 metals; 10 bulk +
   23 isolated = 33 calculation directories). The folder name is historical: it contains
   the completed calculations, not only inputs.
3. transport_stage1_inputs/: the transport stage-1 results (7 systems, 28 calculation
   directories: 5 doped qHP x 4 steps + qHP_pristine x 4 + qTP2_pristine x 4).

Review-table status counts:

- 33 4d rows: 32 RELAX_CONVERGED, 1 INCOMPLETE_REVIEW (Pd 2-unpaired, cancelled).
- 28 transport rows: 22 STATIC_NORMAL_END_CHECK_CONVERGENCE, 5
  NORMAL_END_REVIEW_TASK_TYPE (the five 4_metal_hessian jobs), 1 ERROR_REVIEW
  (qHP_pristine/5_hse_gap_optional: missing D3-HSE parameters in the INCAR).
  "STATIC_NORMAL_END_CHECK_CONVERGENCE" is a task-type label for a static run, not a
  convergence failure; the residual forces are 0.01-0.09 eV/A from the relaxed structures.

What was copied to the repository (per case): INCAR, POSCAR, CONTCAR, KPOINTS, OSZICAR,
vasp.log, run*.slurm, *.err, *.out, IBZKPT, XDATCAR; OUTCAR.gz for every case; EIGENVAL.gz
for the transport cases; DYNMAT for the five 4_metal_hessian cases.

What was not copied: POTCAR (VASP licence), WAVECAR/CHGCAR (not present in the delivery),
DOSCAR (0.5 GB), PROCAR (5.2 GB), vasprun.xml (6.6 GB). The DOSCAR-derived N(EF) and the
+/-1.5 eV DOS curves are saved in data/transport_dos_near_ef.csv and
data/transport_stage1.csv. The full raw tree remains in the extracted delivery folder in the
workspace. No calculation files were modified.

Reference energy: E(C60) = -536.150272 eV from the pilot (identical settings).
