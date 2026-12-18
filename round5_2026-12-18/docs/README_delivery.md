# Round 5 delivery: provenance and scope

Two source archives were delivered on 2026-12-18:

1. **C60_archives (1).zip** (993 MB): contains
   C60_archives/transport_stage2_archive_20261218_135324.tar.gz (1.04 GB; 4.2 GB extracted),
   its jobs.txt (46 rows), files.txt and sha256. This is the full transport stage-2 archive:
   - hse_gap/: Ba_qHP, Ca_qHP, Sr_qHP (completed), qHP_pristine (failed, bus error);
   - adp_strain/: qHP_pristine and qTP2_pristine, 9 strains each, 1_relax + 2_static (36 runs);
   - partial_filling_25pct/: old Ba25/Ca25 1_relax (diverged, cancelled);
   - boltztrap2/: scripts + btp2_qHP_pristine_test.csv and log;
   - bader/: scripts only;
   - README.md (stage-2 plan), prepare_submit_stage2.py, stage2_job_ids.json.

2. **filling_series_wechat_20261218.zip** (56 MB): the review package filling_review/ for the
   filling series (Ca/Ba x 25/50/75% x 1_relax/2_scf/3_dense, 18 jobs):
   - transport_stage2/partial_filling_{25,50,75}pct/... (results, inputs, logs);
   - README_REVIEW.txt, README_zh (usage note, original name in the zip is garbled),
     validation.json, submit_filling_series.py, submitted_jobs.json, review_manifest.json,
     archive_records/ (jobs.txt, files.txt, sha256 of filling_series_results_20261218_171624.tar.gz).
   The full archive filling_series_results_20261218_171624.tar.gz is referenced but not part of
   this zip; the review package is the delivered subset (55 MB; it keeps the 50% dense
   vasprun.xml for BoltzTraP2 and drops CHGCAR/CHG/AECCAR/PROCAR and non-essential files).

What was copied to the repository (round5_2026-12-18/calculations):
   - filling_50pct/: Ca/Ba 50% x 1_relax, 2_scf, 3_dense (INCAR, POSCAR, CONTCAR, KPOINTS,
     OSZICAR, OUTCAR.gz, EIGENVAL.gz, vasp.log, run scripts, err/out, POTCAR_SPEC, IBZKPT,
     XDATCAR).
   - filling_failures/: new 25% (no OUTCAR) and 75% (OUTCAR.gz) failure records.
   - transport_stage2/hse_gap/: 4 HSE runs (inputs, OUTCAR.gz, EIGENVAL.gz, logs).
   - transport_stage2/adp_strain/: 36 ADP runs (inputs, CONTCAR, OUTCAR.gz, EIGENVAL.gz, logs).
   - transport_stage2/old_25pct/: old 25% failure records (inputs, OUTCAR.gz, EIGENVAL.gz, logs).
   - scripts/stage2/: delivered ADP/Boltztrap2/Bader scripts, stage2 README, jobs/sha256 lists,
     test CSV/log; plus adp_analysis_tr.py (our symmetry-image fix).
   - audit/: delivered jobs.txt, files.txt, manifests, validation, README notes.

What was not copied: POTCAR (licence), LOCPOT (3.3 GB), CHGCAR/CHG, WAVECAR, DOSCAR (58 MB per
dense run), PROCAR, vasprun.xml (329 MB per 50% dense run), PCDAT, backup_* directories,
zero-size .out/.err files. The dense DOS of the 50% systems was reduced to
data/filling_dos_near_ef.csv; the HSE, filling and ADP results to the CSV/JSON tables in data/.
The 55 MB review package itself (minus POTCAR) is offered as a GitHub Release asset.

Reference values used in the tables: round-4 PBE gaps and band edges for 0% (qHP pristine) and
100% (Ca/Ba qHP). No delivered calculation was modified.
