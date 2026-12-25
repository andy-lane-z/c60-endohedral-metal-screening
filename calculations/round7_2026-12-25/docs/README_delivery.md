# Round 7 delivery: provenance and scope

Source: C60_review_20261225_141854_001762.zip (47 MB), extracted to C60_review_20261225/
(660 MB). It contains two reviewed batches:

1. transport_stage4_checked_20261221/transport_stage4_inputs:
   - 1_Ca_qHP_adp_y_p1.0pct_static (job 30526395; new Ca y+1% static);
   - 2_bands_Ca_qHP_50pct (job 30526396; Ca 50% path; scf/ is the auxiliary SCF);
   - 3_scf_tests_Ba_qHP_75pct/{T1_algo_all,T2_no_dipole,T3_sigma_0.10} (jobs
     30526398/99, 30526400; no OUTCAR in the raw directories);
   - adp_results/ (historical 4-point ADP fits: adp_<M>_qHP.json with core reference,
     *_vacmax.* with vacuum-max reference, and txt summaries);
   - scripts/ (updated adp_analysis.py with --ref core|vacmax|vacmean, run_btp2.py with
     --scissor, combine_btp2_adp.py with --tau, run_transport_all.sh);
   - README.md (stage-4 plan: scissors table, core-reference rationale, ADP upper bounds).
2. electronic_screening_checked_20261222/electronic_screening_inputs:
   - A_qTP2_{Ca,Sr,Ba}_full_filling/{1_scf,2_bands,3_dense_dos_boltztrap,4_hse_gap}
     (jobs 30544501/30544502/30544500);
   - B_Ba_qHP_50pct_{2x1_zigzag_chains,1x2_double_rows}/{1_relax,2_scf,3_dense_dos}
     (jobs 30545604/30545603);
   - README.md (screening plan and criteria).
Top level: 00_README.txt (initial-check summary: 14/23 pass, 9 review), 01_summary.csv
(24 rows: 23 main steps + the auxiliary Ca-path SCF), prepared/submitted JSONs.

No POTCAR is in the zip (POTCAR omitted by the packager); WAVECAR, CHGCAR, AECCAR and PROCAR
are also absent. The zip keeps OUTCAR/OSZICAR/EIGENVAL/DOSCAR, the three A-group dense
vasprun.xml (181 MB each), the planar-average CSV for the new Ca y static point, logs,
screening tables and scripts. The 3D LOCPOT files remain on the server; the Ca y+1% static
dir only carries LOCPOT_planar_average.csv.

What was copied to calculations/round7_2026-12-25/calculations:
- stage4/Ca_qHP_adp_strain_y_p1.0pct_static: inputs, POSCAR/CONTCAR, OSZICAR, OUTCAR.gz, EIGENVAL.gz,
  LOCPOT_planar_average.csv, vasp.log, Slurm files and err/out.
- stage4/Ca_qHP_50pct_bands: inputs, KPOINTS (Gamma-X-U-Y-Gamma), POSCAR/CONTCAR, OSZICAR,
  OUTCAR.gz, EIGENVAL.gz, vasp.log; the auxiliary SCF is in stage4/Ca_qHP_50pct_scf_aux/.
- stage4/Ba_qHP_75pct_scf_tests/T1..T3: INCAR, POSCAR, KPOINTS, vasp.log, run scripts, err (no OUTCAR).
- stage4/adp_results_history: the delivered historical ADP JSON/txt files (4-point Ca y
  included).
- stage4/scripts: the delivered updated scripts (unchanged).
- electronic/A_qTP2_*: inputs, POSCAR/CONTCAR, KPOINTS, OSZICAR, OUTCAR.gz, EIGENVAL.gz,
  vasp.log, err/out (no DOSCAR, no vasprun.xml).
- electronic/B_*: 1_relax inputs, CONTCAR, OUTCAR.gz, EIGENVAL.gz (truncated), vasp.log,
  err/out; 2_scf/3_dense_dos inputs only (no OUTCAR).
- audit/: 00_README.txt, 01_summary.csv, prepared/submitted JSONs.
Not copied: POTCAR (absent), DOSCAR (112.7 MB), the three qTP2 dense vasprun.xml
(544 MB), 3D LOCPOT (not in the zip), empty err/out and backup files.

Release asset: the original C60_review_20261225_141854_001762.zip (47 MB, no POTCAR) is
uploaded unchanged as release round7-2026-12-25 so the three qTP2 dense vasprun.xml and all DOSCAR files are available
for BoltzTraP2. The full extracted package remains in the workspace.

Independent verification and recomputation performed here:
- all 24 rows of 01_summary.csv were re-checked: 14 rows have an EIGENVAL and a summary gap;
  all 14 gaps match our independent recomputation to < 2e-5 eV (Ca y static 0.067322,
  Ca50 path 0.195009, A group PBE/HSE values). All 14 have normal end + EDIFF + 0 warnings.
  The 9 review rows (T1/T2/T3, B groups) have no OUTCAR/EIGENVAL, so no gap.
- the B-group OUTCARs were parsed for Fmax history (TOTAL-FORCE blocks) and for the EDWAV
  message in vasp.log; 24/32 ionic steps, Fmax 0.025249/0.031028 eV/A, EDWAV at steps 25/33.
- the full-fill Ca/Ba ADP was recomputed by merging the 17 round-6 static points with the
  new Ca y+1% static point and running the delivered updated adp_analysis.py with --ref core
  for Ca and Ba. This reproduces the historical Ca x and Ba x/y values and updates Ca y to
  5 points: C2D 148.20 N/m, E1(e) +1.543 (R2 0.998), E1(h) -0.636 eV (R2 0.937). The
  recomputed JSONs are data/adp_Ca_qHP.json and data/adp_Ba_qHP.json.
- the core-vs-vacmax comparison uses the delivered historical 4-point files; the difference
  is large for Ba x electron (R2 0.974 vs 0.454), which is why the core reference is used.
No delivered file was modified.
