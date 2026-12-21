# Round 6 delivery: provenance and scope

Source: filling_stage3_微信精简与结果核查_20261221.zip (68 MB), extracted to
filling_stage3_20261221/ (849 MB). It is the reviewed, trimmed analysis package of
filling_stage3_results_20261221_131410.tar.gz (sha256
a4a545a68d9e373a8b7994a5d6c9ebaac5c6a770b91ee6062a7a84dd4c9dba5f), whose sources are

- transport_stage3_checked_20261218 (HSE gaps, Ba50 band path retry, full-fill Ca/Ba ADP
  strains, 25%/75% rerun, bands_50pct old OOM records, boltztrap2 scripts);
- filling_series_submit_20261217 (the 50% Ca/Ba relax/scf/dense results of round 5, kept for
  the gap verification; the two 50% dense vasprun.xml are retained).

The source archive itself excluded WAVECAR, CHGCAR, CHG, AECCAR0/1/2, PROCAR and POTCAR
(ARCHIVE_MANIFEST.json, excluded_large_restart_files). The review package additionally:
- replaced the 17 three-dimensional LOCPOT files by planar-average CSVs
  (LOCPOT_planar_average.csv, action "replaced with planar average");
- cut two >10 MiB logs to the first 256 KiB + last 1 MiB (marked in the excerpt);
- omitted 53 redundant non-dense vasprun.xml files (action "omitted redundant large XML;
  EIGENVAL OUTCAR DOSCAR preserved");
- kept 965 files as-is (see 精简清单.json, 1037 entries).

Verification tables delivered with the package (in audit/):
- 运行状态核查.csv/json: 74 run directories, normal-end/EDIFF/ionic markers, SCF warnings;
- 能级复算.json, 带隙与带边核查.csv: band edges and gaps from every normal+EDIFF EIGENVAL;
- 静电势复算.json: planar-average vacuum values for the 17 ADP statics;
- 应变数据与初步拟合.json: 17 ADP points and the 4 fits (3 complete + 1 incomplete);
- 精简清单.json / 精简包文件校验.json / ARCHIVE_MANIFEST.json: trim actions, hashes and
  source manifest;
- 结果说明_先读我.md/txt, 给师兄的微信说明.txt: the collaborator's summary;
- 复算脚本/复算带隙与应变.py + 使用说明.txt: the delivered recompute script (kept unchanged
  in scripts/).

What was copied to round6_2026-12-21/calculations:
- hse_gap/{qHP_pristine,Ca_qHP_50pct,Ba_qHP_50pct}: INCAR, POSCAR, CONTCAR, KPOINTS (if
  present), OSZICAR, OUTCAR.gz, EIGENVAL.gz, vasp.log, run scripts, non-empty err/out.
- bands/Ba_qHP_50pct: INCAR, POSCAR, CONTCAR, KPOINTS (Gamma-X-U-Y-Gamma), OSZICAR,
  OUTCAR.gz, EIGENVAL.gz, vasp.log, run.slurm.
- bands_old_OOM/{Ba,Ca}_qHP_50pct: OUTCAR.gz, vasp.log, INCAR.band, KPOINTS.band, err
  (OOM records; EIGENVAL is empty/truncated).
- adp_strain/{Ba,Ca}_qHP/<strain>/{1_relax,2_static}: INCAR, POSCAR, CONTCAR, KPOINTS,
  OSZICAR, OUTCAR.gz, EIGENVAL.gz, vasp.log, run scripts, LOCPOT_planar_average.csv
  (statics), non-empty err/out. The incomplete Ca y_p1.0pct/2_static (no OUTCAR) is kept
  with its INCAR/KPOINTS/err.
- partial_filling_rerun/{25pct,75pct}/{Ba,Ca}_qHP_*pct/1_relax: INCAR, POSCAR, KPOINTS,
  OSZICAR, OUTCAR.gz, vasp.log, run scripts, err (diverged and cancelled; no 2_scf/3_dense
  outputs).
- No 50% relax/scf/dense files are duplicated here: they are in round5_2026-12-18 and the
  two dense vasprun.xml are in the round-5 release asset.

Not copied: POTCAR (absent from the source), the 50% dense vasprun.xml and DOSCAR (in the
round-5 release asset/source archive), 3D LOCPOT (not in the review package), WAVECAR,
CHGCAR, AECCAR, PROCAR, PCDAT, empty .err/.out, ICON/backup files.

Independent verification performed here:
- the three HSE gaps, the Ba50 path gap and the 50% dense gaps were recomputed from EIGENVAL
  with an independent parser; they match 带隙与带边核查.csv exactly (1.467512, 0.509567,
  0.378063, 0.095516, 0.195170, 0.095601 eV);
- the ADP C2D and E1/R2 fits were recomputed from the 17 points; they match
  应变数据与初步拟合.json exactly (Ba x 192.94, Ba y 147.88, Ca x 183.30 N/m; R2 values as in
  data/adp_fits_stage3.csv);
- the 25%/75% rerun logs were inspected: SCF energies reach ~1e9 eV, then the jobs were
  cancelled on 2026-12-19T15:12:33 after 7-9 h; no ionic step converged.
No delivered file was modified.
