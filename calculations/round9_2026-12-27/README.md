# Round 9 results, 2026-12-27: failed tasks 06/07/17 (EDWAV) and cage weights from PROCAR

Two deliveries: (a) the failed jobs 06, 07 (Ba@qHP 50% alternative arrangements, SCF+DOS)
and 17 (Ba@qHP 25% relax) with their inputs and error logs; (b) the PROCAR cage-weight
tables for Ca@qHP 50%, Ba@qHP 50% and Na@qHP 100%. Reports:

- **[../round10_2026-12-29/report/task17_random_errors_2026-12-29.md](../round10_2026-12-29/report/task17_random_errors_2026-12-29.md)** — the cause of the failures and the inputs that are used now (read this one);
- **[report/cause_and_fix_2026-12-27.md](report/cause_and_fix_2026-12-27.md)** — second diagnosis; its counts of electrons are right, its cause is incomplete and its fix was not enough;
- **report/failure_06_07_17_2026-12-27.md** — first diagnosis from the logs; its fixes and its schedule are out of date;
- **report/cage_weights_2026-12-27.md** — where the band-edge states live.

## Key results

### 06/07/17: EDWAV at rot.F:805

**Corrected on 2026-12-29:** the cause and the fix below are incomplete. VASP makes random errors in these cells when it runs on
two nodes; the Davidson steps only amplify them. With the fix below task 17 stopped with EDWAV four more times.

- **Cause:** in cells with more than 200 atoms the first Davidson steps lose the orthonormality of the orbitals
  (VASP known issue 111). `ALGO = All` starts with five Davidson steps, finds a gradient that is not orthogonal in step 6
  and stops. The number of electrons shows it: 0.17 (06), 0.11 (07) and 0.03 (17) electrons too many or too few at step 5.
- All 15 runs with 241–243 atoms ended abnormally: 8 with `ALGO = Normal` diverged, 7 with `ALGO = All` stopped with EDWAV (4 of
  them after 5–32 ionic steps). None of the 236 runs with 60–122 atoms has the problem (`data/electron_count.csv`).
- **Fix:** orthonormal first orbitals from a short run with one RMM-DIIS step, then `ALGO = All` from that WAVECAR; the
  number of electrons is watched. In `inputs/stability_and_L1/`; not yet tested on the cluster.
- **Schedule:** 17 first, as the test; `2_submit.sh` submits the other large cells (11–16, 18, 23–25, 27) once it works. All small cells go now;
  06 and 07 are left for later (`inputs/later_checks/`).
- 17 finished 8 ionic steps in run 1 and 5 in run 2; the logs are in `calculations/failed/17_Ba25/1_relax/run_1`, `run_2`.

### Cage weights (PROCAR, LORBIT=11, 160 k)

| system | band | weight on metal-containing cage | empty cage / other cage | metal atom | width (meV) |
|---|---|---|---|---|---|
| Ca@qHP 50% | VBM 245 | **87.5%** | 9.9% empty | 2.7% | 9.6 |
| Ca@qHP 50% | CBM 246 | **86.8%** | 10.6% empty | 2.6% | 206.1 |
| Ba@qHP 50% | VBM 245 | **89.3%** | 10.6% empty | 0.1% | 32.0 |
| Ba@qHP 50% | CBM 246 | **93.5%** | 6.1% empty | 0.3% | 183.4 |
| Na@qHP 100% | VBM 241 | 46.5% cage 1 + 53.5% cage 2 | — | 0.0% | 120.1 |
| Na@qHP 100% | CBM 242 | 53.5% cage 1 + 46.5% cage 2 | — | 0.0% | 112.2 |

- Band-edge states are **cage-carbon states of the metal-containing cage**, not metal
  states. Metal atom projection is low throughout the 20 bands: max 3.1% (Ca), 1.5%
  (Ba), 13.2% (Na, band +10); ≤ 2.7% at the band edges.
- Na@qHP 100%: both cages equivalent, 47/53 and 54/46, metal 0% — consistent with a
  metallic, carbon-dominated band.
- Ca@qHP 50% VBM is a flat band (9.6 meV); Ba VBM 32 meV; CBM 206/183 meV.
- **Normalization:** percentages are shares of the classified atomic projection
  (cage 1 + cage 2/empty + metal; sum ≈ 0.51–0.54 per band), not of the total
  wavefunction; details in the report.
- This is direct evidence for "the band-edge electrons sit on the filled cage" (the
  two-site model), with the refinement that they sit on the **cage carbons**, not the
  metal atom. It replaces the "no direct evidence (needs PROCAR)" limitation. Integrated
  into data table 14, SI figure S9, the project/paper reports and PROJECT_STATUS.

## Contents

    report/cause_and_fix_2026-12-27.md      second diagnosis (cause incomplete, corrected in round 10)
    report/failure_06_07_17_2026-12-27.md   first diagnosis (fixes and schedule out of date)
    report/cage_weights_2026-12-27.md       cage-weight analysis
    data/failed_jobs.csv / .md              settings, last DAV/energy, EDWAV lines
    data/failed_scf_steps.csv / .md         the five DAV steps of each failed run
    data/task_status_2026-12-27.csv / .md   tasks 06–18 status and recommendation
    data/cage_weights_bands.csv / .md       VBM/CBM weights and bandwidths
    data/cage_weights_all_bands.csv / .md   all 20 bands around the gap
    data/cage_weights_k.csv                 per-k energies and weights of the VBM/CBM
    data/electron_count.csv                 error in the number of electrons of all 251 runs with 60 or more atoms
    data/verification.csv / .md             recomputation vs delivered summary
    figures/fig1_cage_weights.png
    figures/fig2_band_profiles.png
    figures/fig3_failed_scf.png
    figures/fig4_electron_count.png
    calculations/failed/{06_Ba50_zigzag,07_Ba50_double,17_Ba25}/
    calculations/cage_weights/*.csv         delivered PROCAR tables (unchanged)
    scripts/analyze_round9.py               recomputes tables and verification
    scripts/electron_count.py               writes electron_count.csv and figure 4
    scripts/make_round9_tables.py, make_round9_figures.py
    scripts/cage_weights.py                 delivered script (unchanged)
    audit/sha256_deliveries.txt, cage_weights_summary.txt
    docs/README_delivery.md                 provenance and omissions

## Reproduce

    cd calculations/round9_2026-12-27
    python3 scripts/analyze_round9.py
    python3 scripts/make_round9_tables.py
    python3 scripts/make_round9_figures.py
    python3 scripts/electron_count.py

## Data policy

- Included: failure inputs/logs (OSZICAR, OUTCAR, vasp.log, run/fallback scripts, .out/.err),
  the delivered cage-weight CSVs and summary, the delivered cage_weights.py; no POTCAR.
- Not included: the full PROCAR files (too large), the 06/07 original 1_scf logs
  (not delivered; kept on the cluster), 08/09 results (not delivered;
  status as reported by the collaborator).
