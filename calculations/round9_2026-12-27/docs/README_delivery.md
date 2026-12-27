# Round 9 delivery: provenance and scope

Two deliveries on 2026-12-27:

1. **C60_failed_06_07_17_20261227.zip** (691 KB; sha256
   a19ee5e8f419ebe86713f93760e8bbd8a0aa6d259e4fa83d5e8e96097d2d68f4):
   - 06_Ba50_zigzag: run/fallback slurm, fallback_queued.txt, .out/.err of the earlier and
     fallback jobs (30635381, 30654716), 1b_scf_algo_all/{INCAR,KPOINTS,POSCAR,OSZICAR,
     OUTCAR,CONTCAR,vasp.log}, 2_dos/{INCAR,KPOINTS,POSCAR}.
   - 07_Ba50_double: same structure (jobs 30635380, 30654717).
   - 17_Ba25: run.slurm, JOBID, .out/.err (30640976), 1_relax/{INCAR,KPOINTS,POSCAR,
     CONTCAR,OSZICAR,OUTCAR,vasp.log} (the failed third run), 2_scf and
     3_dense_dos_boltztrap inputs only.
   No POTCAR. Not included: 06/07 original 1_scf outputs and 17 run_1/run_2 outputs.
2. **C60_cage_weights_20261227.tar.gz** (98 KB; sha256
   bc43020548aefc652a28d03f9d838afb3b6c21495e57485103df83500aa3bda1):
   - results/cage_weights__transport_stage4_inputs__2_bands_Ca_qHP_50pct.csv (3200 rows),
     results/cage_weights__bands_retry_mem180G__Ba_qHP_50pct.csv (3200 rows),
     results/cage_weights__Na_qHP__2_bands.csv (3200 rows), cage_weights_summary.txt.
   The CSVs are the small tables produced by inputs/task_package/cage_weights.py from the
   PROCAR files (LORBIT = 11, 160 k, 20 bands; columns spin, k, kx, ky, kz, kweight,
   band, energy_eV, occupation, cage1, empty/cage2, metal).

What was copied to calculations/round9_2026-12-27/calculations:
- failed/{06_Ba50_zigzag,07_Ba50_double,17_Ba25}/: all files of the zip (unchanged).
- cage_weights/*.csv: the three delivered CSVs (unchanged).
- scripts/cage_weights.py: the delivered script (unchanged, copied from
  inputs/task_package/); audit/cage_weights_summary.txt: the delivered summary.

Verification performed here:
- Failure logs: parsed the OSZICAR of the three failed runs (DAV lines 1–5), the OUTCAR
  (IALGO=58, ALGO=All, TIME=0.2, current iteration 1(6)) and vasp.log (rot.F:805, EDWAV
  "gradient is not orthogonal" on 16/24/56 rank lines). All three fail at DAV 6 after 5
  steps, with last energies -2273.27, -2268.45, -2263.10 eV; first DAV energies +8808.8,
  +8811.1, +8703.6 eV. No OOM/MPI node error precedes the EDWAV (the MPI abort follows
  the internal error).
- Cage weights: recomputed the k-weighted band-edge weights from the CSVs (VBM = highest
  band with mean occupation > 0.5 max; CBM = next band). The 6 band edges × 3 groups = 18
  values match the delivered summary after rounding: Ca 87/10/3 and 87/11/3; Ba 89/11/0
  and 94/6/0; Na 47/53/0 and 54/46/0. Band widths: Ca VBM 9.6 meV, CBM 206.1 meV; Ba VBM
  32.0, CBM 183.4; Na 120.1/112.2 meV. Metal atom share at the band edges ≤2.7% (Ca),
  ≤0.3% (Ba), 0% (Na); max over the 20 bands 3.1% (Ca), 1.5% (Ba), 13.2% (Na, band +10).
- Normalization: the classified groups sum to 0.51–0.54 per band (projection_sum). The
  percentages are shares of the atomic projection, not of the total wavefunction; this
  is stated in the report and in data table 14.
- The delivered CSVs and summary were not modified.

Integrated into the repository: data table 14_cage_weights.csv (new; index becomes sheet
15), the paper SI figure S9, the paper and project report text (the "no direct PROCAR
evidence" limitation is replaced by this evidence), PROJECT_STATUS, docs/PROJECT_HISTORY,
inputs/README (06/07/17 status and scheduling), and the calculation index (the failed
attempts 06/07/17 are new folders; see the counts in the commit).
