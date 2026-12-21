# Endohedral metals in C60 and qHP/qTP fullerene networks

**Project status, goals and next steps (Chinese): [PROJECT_STATUS.md](PROJECT_STATUS.md)**

This repository contains an independent audit of a 32-metal "endohedral metal in C60"
screening campaign and a feasibility assessment for using endohedral M@C60 units as
building blocks of qHP/qTP fullerene networks.

The full analysis is in **report/endohedral_c60_network_feasibility_report.md**.
The first corrected endohedral calculations (Li and Mg, isolated C60, qHP and qTP2) are in
**pilot_2026-11-18/report/pilot_2026-11-18_results.md**; the round-2 follow-up (qHP Mg
spin states and the [Li@C60]+ calibration) is in
**round2_2026-11-19/report/round2_2026-11-19_results.md**; the round-3a s-block campaign
(Na, K, Rb, Cs, Ca, Sr, Ba, Be) is in
**round3a_2026-11-23/report/round3a_2026-11-23_results.md**; the round-3b 3d-metal campaign
(Sc-Zn plus Cs qHP) is in
**round3b_2026-12-04/report/round3b_2026-12-04_results.md**; the round-4 delivery
(4d isolated screening and transport stage 1) is in
**round4_2026-12-14/README.md** (reports 4d_isolated_2026-12-14.md and
transport_stage1_2026-12-14.md); the round-5 delivery (filling series and transport stage 2)
is in **round5_2026-12-18/README.md** (reports filling_series_2026-12-18.md and
transport_stage2_2026-12-18.md); the round-6 verification (HSE gaps at 0/50% filling, Ba50
band path, full-fill ADP, failure records) is in **round6_2026-12-21/README.md**.

## Key findings

1. **The 20 / 6 / 6 classification is numerically correct.** An independent re-parse of
   the delivered OUTCAR, OSZICAR and CONTCAR files reproduces every final force, every
   SCF-at-NELM count, every termination mode and the 90-bond cage check.
2. **It is not evidence of endohedral stability.** All 32 metals stayed within 0.001 A
   of the exact cage centre (largest 0.00095 A, Fe); 18 of the 20 "passing" systems
   stopped after five or fewer ionic steps, and four stopped after one step. An atom at
   the inversion centre of an Ih-symmetric C60 has zero force by symmetry, so a
   force-based relaxator cannot distinguish a minimum from a saddle or a maximum.
3. **The cage survives all 32 attempts** (90 C-C bonds, all carbons three-coordinated),
   so the 20 are a valid candidate shortlist for a rigorous stability study.
4. **The qHP/qTP route is plausible but must be re-sequenced:** first prove a true
   endohedral minimum and a site preference over exohedral binding, then prove that the
   metal survives polymerisation, and only then build the network. The decisive
   comparison is endohedral versus exohedral energy at the same composition.

## Pilot results (2026-11-18)

Twelve calculations (Li and Mg inside isolated C60, qHP and qTP2, plus references) were
run from off-centre starts with fixed spin states. Eleven finished; the qHP Mg run was
cancelled and is not converged.

- **The method fix works.** Li moves off-centre (1.50 A in the isolated cage, 1.33-1.43 A
  in the networks), while Mg relaxes back to the centre (0.02 A isolated, 0.01 A in qTP2).
  The original centre-start screen could not have seen this difference.
- **The networks survive one metal per cage at 0 K.** 188 C-C bonds (qHP) and 94 (qTP2)
  are preserved, no carbon changes coordination, the longest C-C bond is 1.62 A, and the
  in-plane stress is below 0.5 kB.
- **Energies (PBE+D3, versus bulk metal):** Li in qHP -0.020 eV per Li, Li in isolated
  C60 +0.244, Li in qTP2 +0.261; Mg in isolated C60 +1.506, Mg in qTP2 +1.392. Li makes
  qHP polymerisation more favourable by 0.53 eV per two cages.
- **Caveats:** the bulk references include D3(BJ) and are not fully converged, no free-atom
  references were calculated, the qHP reference is the older ring-opened model, the qHP Mg
  run was missing in the pilot (now completed in round 2), and the exohedral competitors
  have not yet been computed. See the pilot report for the full discussion and next steps.

## Round 2 results (2026-11-19)

Three follow-up calculations completed the open branches of the pilot:

- **The qHP Mg ground state is non-magnetic** (65.5 meV below the 2-uB state). Both Mg
  atoms sit at their cage centres (0.014-0.022 A), so the 0.47 A partial displacement in
  the cancelled pilot run was not converged.
- **The [Li@C60]+ calibration passes:** closed-shell cation, Li off-centre by 1.479 A,
  Li-C minimum 2.285 A, 90 intact C-C bonds - consistent with the neutral Li@C60 case and
  with experiment.
- **Updated binding energies vs bulk metal:** Li in qHP -0.020 eV; Li in isolated C60
  +0.244; Li in qTP2 +0.261; Mg in qHP +1.428; Mg in qTP2 +1.392; Mg in isolated C60
  +1.506. Li is about 1.45 eV per atom more favourable than Mg in qHP.
- **Polymerisation effect:** Li in qHP -0.528 eV per two cages, Mg in qHP -0.157, Li in
  qTP2 +0.017, Mg in qTP2 -0.114.
- Caveats are unchanged: the bulk references include D3(BJ), there are no free-atom or
  exohedral references, everything is at 0 K, and the cation energy is from a charged cell
  and is not used as a binding energy.

## Round 3a results (2026-11-23)

The first full metal series, eight s-block metals (Na, K, Rb, Cs, Ca, Sr, Ba, Be; Cs qHP
excluded as stalled), 35 completed calculations:

- **All s-block metals except Be are stable inside C60 with respect to bulk metal.** qHP
  binding per metal: Ba -1.60, Sr -1.22, Ca -0.95, K -0.74, Rb -0.62, Na -0.35 eV
  (Li -0.02 in the pilot, Mg +1.43 in round 2, Be +3.45).
- **qHP is the best host for every metal**, typically 0.1-0.6 eV stronger than qTP2.
- **Endohedral metals stabilise qHP polymerisation:** Ca -1.37, Sr -1.24, Ba -1.08,
  Na -0.52, K -0.34, Rb -0.31, Be -0.08 eV per two cages; qTP2 is nearly unaffected.
- **Metal positions are non-monotonic:** Na and Cs nearly centred; K/Rb about 0.5 A off-centre;
  Ca/Sr/Ba 0.7-1.25 A off-centre with short M-C distances (2.4-2.9 A); Be centred as a singlet.
- **Spin states:** Be and Ca prefer the singlet; Sr and Ba prefer the 2-unpaired state by
  4-28 meV.
- **Cages and networks survive:** 90/188/94 bonds, longest bond 1.626 A, all metals inside,
  in-plane stress below 0.1 kB.
- **Caveats:** bulk references still include D3(BJ) and are contracted (binding conservative),
  no free-atom or exohedral references, 0 K only, qHP reference is the ring-opened model,
  Sr/Ba network magnetism not checked, Cs qHP missing.

## Round 3b results (2026-12-04)

The 3d series Sc, Ti, V, Cr, Mn, Fe, Co, Ni, Cu, Zn plus the missing Cs qHP run, 68
calculations:

- **Only 43 of 68 runs are usable.** The qHP networks of the middle 3d metals largely failed
  to converge: qHP usable 6/18 (Co, Cr, Zn, Cs), qTP2 10/17 (Co, Cr, Cu, Ni, Sc, Ti, Zn).
  Fe, Mn and V have no usable network result; Ni, Cu, Sc and Ti have qTP2 only.
- **All usable 3d metals are metastable against bulk metal:** Sc +0.84/+1.14 (iso/qTP2),
  Zn +0.87 to +0.92, Ti +2.22/+2.70, V +3.23 (iso), Cu +3.31 to +3.40, Mn +3.77 (iso),
  Cr +3.57 to +4.10, Fe +4.14 (iso), Co +4.34 to +4.57, Ni +4.54 (qTP2). This contrasts
  with the heavy s-block metals, which are stable against their bulk phase.
- **Cr and Co stabilise qHP polymerisation** (Cr -1.05, Co -0.45 eV per two cages); Zn and
  Cu weakly; Sc and Ti destabilise qTP2 (+0.30, +0.49 eV per cage).
- **Cs qHP completes the s-block series:** binding -0.648 eV per Cs (best host), qHP
  polymerisation effect -0.270 eV per two cages.
- **Isolated 3d spin states (PBE, no +U):** Sc doublet, Ti singlet, V doublet, Cr singlet,
  Mn 5-unpaired, Fe 2-unpaired, Co 3-unpaired, Cu doublet, Zn singlet. Sc/Ti/V/Cr/Fe bind
  to the isolated cage wall (1.6-1.9 A off-centre); Co/Cu/Zn stay centred.
- **Caveats:** PBE without +U; the usable subset is convergence-biased; bulk references still
  contain D3 and are contracted/stressed (uncertainty ~0.3-0.5 eV); no free-atom or exohedral
  references; 0 K only; qHP reference is the ring-opened model.
- **Raw OUTCARs** for this round are stored as a GitHub Release asset
  (`round3b_3d_plus_Cs_qHP_no_POTCAR.tar.gz`) because the repository is already large; the
  calculations folders contain the inputs, final structures, OSZICAR and logs.

## Round 4 results (2026-12-14)

Two parts: the 4d isolated screening and the first transport stage.

**4d isolated** (Y, Zr, Nb, Mo, Tc, Ru, Rh, Pd, Ag, Cd; 33 calculations: 10 bulk + 23
isolated; 22/23 isolated runs usable):

- **All ten 4d metals are metastable against bulk metal:** Y +0.50, Cd +0.80, Zr +2.23,
  Ag +2.56, Pd +3.18, Nb +4.34, Mo +5.31, Rh +5.32, Tc +6.02, Ru +6.26 eV.
- **Ground-state spins:** Y d1, Zr d0, Nb d1, Mo d0, Tc d1, Ru 2u, Rh d1, Pd d0, Ag d1,
  Cd d0; splittings 0.24-1.88 eV (PBE, no +U).
- **Position switch:** Y-Ru wall-bound (1.43-1.84 A off-centre, M-C 2.05-2.31 A); Rh-Pd-Ag-Cd
  centred (0.003-0.018 A). In Mo/Ru/Tc the higher-spin states are centred while the ground
  state is wall-bound.
- **Caveats:** D3 bulk references with 0.1-3.1 kB stress (~0.2-0.4 eV uncertainty); no
  free-atom or exohedral references; 4d networks not yet run.

**Transport stage 1** (Ba, Ca, Cs, Na, Sr in qHP + pristine qHP/qTP2; 28 runs):

- **Pristine networks are semiconductors at PBE:** qHP direct gap 0.898 eV; qTP2 indirect
  0.964 eV (direct 1.130); HSE06 for qTP2 1.523 eV. The qHP HSE run failed because
  VDW_A1/A2/S8 (and AEXX) were missing from its INCAR - a fixable input error.
- **Doping closes the gap:** Ba/Sr qHP zero-gap semimetals (gap 0.001 eV, N(EF) 4.1/4.5
  states/eV/cell); Ca qHP small-gap semiconductor (0.040 eV, N(EF)=0); Na/Cs qHP metallic
  (indirect gap -0.068/-0.075 eV, N(EF) 35/42).
- **Metal sites locally stable:** all six metal-site Hessian modes are real: Ba 1.23-3.13,
  Ca 3.48-8.34, Cs 1.66-1.84, Na 1.61-2.05, Sr 1.84-4.73 THz.
- **Not yet available:** Boltztrap transport coefficients, Bader charges, qHP HSE gap,
  HSE for doped systems, full phonons, SOC.

## Round 5 results (2026-12-18)

Two parts: the Ca/Ba filling series (25/50/75%) and transport stage 2 (HSE gaps, ADP strain,
Boltztrap2 test).

**Filling series** (18 jobs; 6 valid = Ca/Ba 50% x 3 steps; 25% and 75% failed, records only):

- **Ca 50% and Ba 50% are fully relaxed and electronically converged** (27/24 ionic steps,
  Fmax 0.0157/0.0167 eV/A; static and dense runs reached EDIFF; cages intact; metal site
  unchanged from 100% filling).
- **PBE band-edge energy difference: Ca 0.195170 eV, Ba 0.095601 eV** (indirect; Ca VBM
  (0.3125,0,0) -> CBM (0,0.4444,0); Ba VBM (0.5,0,0) -> CBM (0,0.4444,0); direct at CBM
  0.2015/0.1256 eV). 8x6x1 static mesh agrees to 0.0002 eV; DOS zero across the gap.
- **Gap closes with filling:** 0% 0.898 -> 50% Ca 0.195 / Ba 0.096 -> 100% Ca 0.040 / Ba 0.001
  eV (PBE). Dense-run E_F sits at the VBM; use the midgap or 2_scf E_F for transport.
  HSE06 (round 6): 0% 1.468 -> 50% Ca 0.510 / Ba 0.378 -> 100% Ca 0.327 / Ba 0.203 eV.
- **Failures:** new 25% failed at start (exit 127, MPI killed, rocm module); 75% Ca diverged
  and was cancelled after 8:54; 75% Ba diverged then EDDDAV/ZHEGV (16 2 16) after 7:05; old
  25% diverged and was cancelled after 11.5 h. Not structural evidence.

**Transport stage 2** (46 jobs: 36 ADP + 4 HSE + 6 old 25%; plus Boltztrap2 test):

- **HSE06 gaps:** Ba 0.2026, Ca 0.3275, Sr 0.2471 eV (direct at Gamma; PBE 0.0009/0.0396/
  0.0010) - narrow-gap semiconductors rather than semimetals.
- **qHP-pristine HSE failed** (exit 7, 57:49) by an mpirun bus error at DAV step 4; the INCAR
  now has the correct D3-HSE parameters; resubmitted in round 6, where it converged
  (gap 1.467512 eV).
- **ADP strain runs 36/36 completed.** Preliminary: C2D qHP 188.8/150.9 N/m, qTP2 144.8/
  150.3 N/m; 300 K hole mobility qHP ~7-8e3 cm2/Vs (tau 1.8-3.7 ps); qTP2 electron
  1-2e4 (x)/1.1e3 (y), hole 1-1.6e3 cm2/Vs. qHP electron values unreliable
  (m*_e(y)=1476 m_e from a flat conduction band along Gamma-Y).
- **Delivered adp_analysis.py fails** on the symmetry-reduced dense EIGENVAL; the
  symmetry-image version is scripts/stage2/adp_analysis_tr.py.
- **Boltztrap2 test** on qHP_pristine works (S/sigma/PF table, 300-700 K, unscaled by tau).
- **Old 25% filling:** diverged after 11.5 h, cancelled by the user.

## Round 6 results (2026-12-21)

Reviewed, trimmed stage-3 verification package (74 run directories: 47 normal + EDIFF,
20 ionic converged, 0 SCF warnings):

- **HSE06 gaps:** pure qHP **1.467512 eV** (direct at Gamma); Ca 50% **0.509567 eV** and
  Ba 50% **0.378063 eV** (both indirect: VBM at a non-Gamma k, CBM at Gamma). The three
  runs converged (CGA 18/22/20, EDIFF, General timing, 0 warnings). With HSE06, the 50%
  systems are 0.38-0.51 eV semiconductors; the 100% systems 0.20-0.33 eV; pure qHP 1.47 eV.
- **Ba 50% band path** (Gamma-X-U-Y-Gamma, 160 k): PBE gap **0.095516 eV** (VBM at X, CBM
  at Y), agreeing with the dense 0.095601 eV to 0.085 meV. The old Ba/Ca bands were
  OOM-killed; the Ba retry succeeded, the **Ca path is still missing**.
- **Full-fill Ca/Ba ADP strains:** 18/18 relaxations, 17/18 statics (Ca y+1.0% static, job
  30477680, exit 127). Verified C2D: Ba x 192.94, Ba y 147.88, Ca x 183.30 N/m (energy R2
  0.995/0.987/1.000); Ca y incomplete. Ca x band-edge fits good (R2 0.95/0.99); Ba fits
  poor (R2 0.21-0.88) - no final mobility/tau/ZT. The delivered recompute script reproduces
  the delivered tables exactly.
- **25%/75% rerun:** all four relaxations diverged in the first ionic step (~1e9 eV) and
  were cancelled after 7-9 h; records only, not structural evidence.
- **Still open:** Ca50 band path, Ca y+1% static, Ba ADP fit validation, HSE k-mesh
  convergence, 25%/75% convergence diagnosis, Bader.

## Repository layout

    report/
        endohedral_c60_network_feasibility_report.md    main English report
    data/
        screening_summary.csv / .json                   per-system audit table
        screening_table.md                              generated table (Appendix A)
        network_geometry.csv / network_table.md          generated table (Appendix D)
        accounting.txt, collection_manifest.json,
        existing_inventory.json, queue.txt              original bundle metadata
    calculations/
        center32_screen/                                19 new centre-start runs
        pilot_Li_Fe/, batch_20261016/, batch_20261021/,
        batch_20261023/, stage4_20261106/,
        stage5_controlled_20261109/, Mg_center_m0_tight_s002/
                                                        13 reused calculations
    network_reference/
        *.POSCAR                                        qHP/qTP and Mg2C60 reference cells
        band_gaps/*.json                                PBEsol/HSE band summaries
    figures/
        fig1_force_convergence.png
        fig2_symmetry_trap.png
        fig3_scf_history.png
        fig4_cage_breathing.png
    scripts/
        audit_screening.py                              independent audit
        network_geometry.py                             network descriptors
        make_figures.py                                 figures
        make_tables.py                                  Markdown tables
    docs/
        32种金属C60中心初筛汇报.docx                      original Chinese source report
    pilot_2026-11-18/
        report/pilot_2026-11-18_results.md              pilot report (Li/Mg, C60/qHP/qTP2)
        data/pilot_summary.csv / .json                  machine-readable pilot results
        data/pilot_table.md                             generated run table
        figures/fig1..fig3                              binding, positions, polymerisation
        calculations/<case>/                            INCAR, POSCAR, KPOINTS, OSZICAR,
                                                        CONTCAR, OUTCAR.gz, vasp.log
        audit/, docs/, scripts/                         provenance, inputs, analysis scripts
    round2_2026-11-19/
        report/round2_2026-11-19_results.md             round-2 report (qHP Mg, Li+ check)
        data/round2_summary.csv / .json                 machine-readable round-2 results
        data/round2_table.md                            generated run table
        figures/fig1..fig3                              binding, polymerisation, spin states
        calculations/<case>/                            INCAR, POSCAR, KPOINTS, OSZICAR,
                                                        CONTCAR, OUTCAR.gz
        audit/, docs/, scripts/                         provenance, inputs, analysis scripts
    round3a_2026-11-23/
        report/round3a_2026-11-23_results.md            round-3a s-block report
        data/round3a_cases.csv / .json                  per-case results
        data/round3a_per_metal.csv / .json              per-metal summary
        data/round3a_per_metal.md, round3a_cases.md     generated tables
        figures/fig1..fig4                              binding, polymerisation, positions, spins
        calculations/<M>/<case>/                        INCAR, POSCAR, KPOINTS, OSZICAR,
                                                        CONTCAR, OUTCAR.gz, vasp.log
        audit/, docs/, scripts/                         provenance, POTCAR titles, analysis scripts
    round3b_2026-12-04/
        report/round3b_2026-12-04_results.md            round-3b 3d-metal report
        data/round3b_cases.csv / .json                  per-case results and status
        data/round3b_per_metal.csv / .json              per-metal summary
        data/round3b_*.md                               generated tables and status matrix
        figures/fig1..fig4                              convergence, binding, polymerisation, spins
        calculations/<M>/<case>/                        inputs, CONTCAR, OSZICAR, logs (no OUTCAR)
        audit/, docs/, scripts/                         provenance, POTCAR titles, analysis scripts
    round4_2026-12-14/
        README.md                                       round-4 overview
        report/4d_isolated_2026-12-14.md                4d isolated report
        report/transport_stage1_2026-12-14.md           transport stage-1 report
        data/4d_isolated_*.csv / .json / .md            per-case and per-metal 4d results
        data/transport_*.csv / .json / .md              bands, DOS, Hessian summaries
        figures/fig1..fig4                              4d binding/positions, spins, DOS, Hessian
        calculations/4d_isolated/<M>/<case>/            inputs, CONTCAR, OSZICAR, OUTCAR.gz
        calculations/transport_stage1/<system>/<step>/   inputs, EIGENVAL.gz, OUTCAR.gz, DYNMAT
        audit/, docs/, scripts/                         task summary, provenance, analysis scripts
    round5_2026-12-18/
        README.md                                       round-5 overview
        report/filling_series_2026-12-18.md             filling-series report
        report/transport_stage2_2026-12-18.md           transport stage-2 report
        data/filling_series.csv / .json / .md           filling results
        data/filling_dos_near_ef.csv                    Ca50/Ba50 dense DOS near midgap
        data/hse_gaps.csv / .md, adp_summary.csv / .md  HSE and ADP summaries
        data/adp_qHP_pristine.json, adp_qTP2_pristine.json  full ADP JSON (300-700 K)
        data/failure_records.json / .md, *_jobs.csv     failure records and job tables
        figures/fig1..fig4                              gap vs filling, DOS, HSE vs PBE, ADP
        calculations/filling_50pct/<M>_qHP_50pct/<step>/  valid 50% runs
        calculations/filling_failures/{25pct_new,75pct}/  failure records
        calculations/transport_stage2/hse_gap/<system>/   HSE runs
        calculations/transport_stage2/adp_strain/<system>/<strain>/  ADP runs
        calculations/transport_stage2/old_25pct/          old 25% failure records
        scripts/stage2/, scripts/*.py                   delivered and analysis scripts
        audit/, docs/                                   provenance, manifests, job lists
    round6_2026-12-21/
        README.md                                       round-6 overview
        report/filling_stage3_2026-12-21.md             stage-3 verification report
        data/gap_comparison.csv / .md                   PBE dense, PBE path, HSE gaps
        data/hse_stage3.csv / .md                       HSE runs and convergence markers
        data/adp_points_stage3.csv / .md                17 strain points
        data/adp_fits_stage3.csv / .md                  C2D and E1 fits (verified)
        data/stage3_jobs.csv, status_summary.csv        job and status tables
        data/band_path_Ba50.csv                         Ba50 bands near the gap
        data/failure_records_stage3.json / .md          failure records
        figures/fig1..fig3                              gap vs filling, ADP fits, band path
        calculations/hse_gap/<system>/                  HSE runs
        calculations/bands/Ba_qHP_50pct/, bands_old_OOM/  band path and OOM records
        calculations/adp_strain/<Ba|Ca>_qHP/...         full-fill ADP strain runs
        calculations/partial_filling_rerun/             25%/75% divergence records
        scripts/, scripts/复算带隙与应变.py              analysis and delivered recompute scripts
        audit/, docs/                                   verification tables, manifests, provenance

## Reproducing the audit

Requirements: Python 3.9 or newer, numpy, matplotlib; scipy is optional (used only for
the point-in-cage convex-hull test) and matplotlib is needed only for the figures.

    python scripts/audit_screening.py
    python scripts/network_geometry.py
    python scripts/make_figures.py
    python scripts/make_tables.py

The audit script writes data/screening_summary.csv and data/screening_summary.json.
The tables in the report are generated by make_tables.py from those CSV files, so the
report and the machine-readable data cannot drift apart.

## Data provenance and caveats

- The 32-metal calculations were delivered as the bundle
  "review_center32_final_20261116_102102_870377" and are copied here unchanged, except that
  the original archive itself is not duplicated.
- The pilot calculations were delivered as "pilot_all_for_senior_20261118_151225_993533",
  the round-2 calculations as "round2_all_for_senior_20261120_133446_670448", the round-3a
  calculations as "round3a_for_senior_20261123_100824_159761", the round-3b calculations as
  "round3b_for_senior_20261204_121033_045805", the round-4 calculations as
  "C60_1207_results_20261214_135406", and the round-5 calculations as
  "filling_series_wechat_20261218" and "C60_archives (1)" (transport stage 2 archive), and
  the round-6 calculations as "filling_stage3_微信精简与结果核查_20261221" (review package of
  filling_stage3_results_20261221_131410.tar.gz).
  OUTCAR files are gzip-compressed in the repository for rounds 1-3a, 4 and 5; for round 3b
  the raw tree is a GitHub Release asset (POTCAR-free); for round 4 the DOSCAR/PROCAR/vasprun
  files (12 GB extracted) are not mirrored; for round 5 the 55 MB filling review package
  (with the 50% dense vasprun.xml) is a GitHub Release asset and the full 1.04 GB stage-2
  archive remains in the workspace. POTCAR files are excluded from all data sets.
- POTCAR, WAVECAR and CHGCAR files are not included, following the original bundle policy
  (POTCAR licensing and file size).
- The original bundle README notes that historical reuse flags must be reviewed, especially
  for V, Fe, Co and Zr, and that the records do not by themselves certify convergence.
- No new density-functional calculations were performed for this audit. All conclusions
  about stability that go beyond the delivered data are clearly marked as recommendations
  or as proposed calculations in the report.

## License and citation

This is unpublished research material. No open licence is granted at this stage; please
contact the authors before reusing the data or the text. If you cite this work, cite the
report file and this repository.
