# Round 9 results, 2026-12-27: failed tasks 06/07/17 (EDWAV) and cage weights from PROCAR

Two deliveries: (a) the failed jobs 06, 07 (Ba@qHP 50% alternative arrangements, SCF+DOS)
and 17 (Ba@qHP 25% relax) with their inputs and error logs; (b) the PROCAR cage-weight
tables for Ca@qHP 50%, Ba@qHP 50% and Na@qHP 100%. Reports:

- **report/failure_06_07_17_2026-12-27.md** — diagnosis, fixes and the scheduling answer;
- **report/cage_weights_2026-12-27.md** — where the band-edge states live.

## Key results

### 06/07/17: EDWAV at rot.F:805

- All three stop in the **first SCF from random wavefunctions**: `ALGO = All` (IALGO=58),
  `TIME = 0.2`, no WAVECAR (`LWAVE = .FALSE.`), first DAV energy +8808/+8811/+8704 eV,
  five DAV steps, then `EDWAV: internal error, the gradient is not orthogonal` in
  `rot.F` line 805 at DAV 6.
- Last energies: 06 −2273.3, 07 −2268.5, 17 −2263.1 eV — **~110–120 eV from the physical
  ≈ −2152 eV**; the failure is early and algorithmic, not at a converged SCF.
- 17's current run is the third restart (no ionic step); per the collaborator runs 1
  and 2 finished 8 and 5 ionic steps. The 17 run_1/run_2 logs and the original 06/07
  `1_scf` (ALGO=Normal) logs are not in the package.
- **Fixes (in order):** save and reuse WAVECAR/CHGCAR (LWAVE=.TRUE., ISTART=1; stop
  deleting them in the restart scripts); reduce `TIME` to 0.1 (or 0.05); try
  `ALGO = Damped` or `ALGO = Normal` with `AMIX=0.1, BMIX=1.0, AMIN=0.01, NELMDL=-12`;
  test `NCORE = 4` or `KPAR = 2`; for 2_dos use `ISMEAR = 0` instead of `-5` if the
  arrangement is metallic. Do not resubmit the same random-start All run; do not change
  ENCUT/k/SIGMA/LDIPOL/IDIPOL for the final data.
- **Scheduling:** **submit 10–14 (qTP2) now; hold 15, 16, 18 (qHP 25/75) until 17 is
  fixed.** 10 (Ca@qTP2 50%, 121 atoms) is the safest; 11–14 are 241-atom (25%) / 243-atom (75%) qTP2 cells
  (watch the first 1–2 h); 17/06/07 retry with the fix; 08 (14/18) and 09 (dense mesh)
  continue; 19–22 anytime.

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

    report/failure_06_07_17_2026-12-27.md   failed-job diagnosis and scheduling
    report/cage_weights_2026-12-27.md       cage-weight analysis
    data/failed_jobs.csv / .md              settings, last DAV/energy, EDWAV lines
    data/failed_scf_steps.csv / .md         the five DAV steps of each failed run
    data/task_status_2026-12-27.csv / .md   tasks 06–18 status and recommendation
    data/cage_weights_bands.csv / .md       VBM/CBM weights and bandwidths
    data/cage_weights_all_bands.csv / .md   all 20 bands around the gap
    data/cage_weights_k.csv                 per-k energies and weights of the VBM/CBM
    data/verification.csv / .md             recomputation vs delivered summary
    figures/fig1_cage_weights.png
    figures/fig2_band_profiles.png
    figures/fig3_failed_scf.png
    calculations/failed/{06_Ba50_zigzag,07_Ba50_double,17_Ba25}/
    calculations/cage_weights/*.csv         delivered PROCAR tables (unchanged)
    scripts/analyze_round9.py               recomputes tables and verification
    scripts/make_round9_tables.py, make_round9_figures.py
    scripts/cage_weights.py                 delivered script (unchanged)
    audit/sha256_deliveries.txt, cage_weights_summary.txt
    docs/README_delivery.md                 provenance and omissions

## Reproduce

    cd calculations/round9_2026-12-27
    python3 scripts/analyze_round9.py
    python3 scripts/make_round9_tables.py
    python3 scripts/make_round9_figures.py

## Data policy

- Included: failure inputs/logs (OSZICAR, OUTCAR, vasp.log, run/fallback scripts, .out/.err),
  the delivered cage-weight CSVs and summary, the delivered cage_weights.py; no POTCAR.
- Not included: the full PROCAR files (too large), the 06/07 original 1_scf logs and the
  17 run_1/run_2 logs (not delivered; kept on the cluster), 08/09 results (not delivered;
  status as reported by the collaborator).
