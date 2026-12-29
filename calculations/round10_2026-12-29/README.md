# Round 10 results, 2026-12-29

Deliveries: 17_Ba_qHP_25pct.tar.gz and C60_completed_08_31_39_40_20261229.zip (08, 31, 39, 40).
See **report/round10_2026-12-29.md**.

## Key results

- **Y@qHP stays (binding −0.701 eV); Y@qTP2 leaves (+0.825 eV).** Y is the only transition
  metal that stays, and only in qHP. Y@qHP is metallic (PBE gap −0.105 eV), spin-polarized
  (0.60 μB; nonmagnetic state ~6 meV lower, nearly degenerate), modes 119–274 cm⁻¹, no
  imaginary. 30 metals: **9 stay, 20 do not, Sc undecided (task 41)**.
- **08 Ba@qHP 50%:** modes 40/56/105 cm⁻¹; 9-point DPT n-x PF 171–354 (flat-band caveat:
  upper bound; y E₁ R² 0.686; do not overturn ranking).
- **31 Ba@qTP2:** 5-point DPT p-y 633–1303, n-x 202–295, but PBE is metallic at all five
  strains (HSE06 0.14 eV) → tentative, not for ranking.
- **17 Ba@qHP 25% is NOT finished:** 22 ionic steps in 6 runs (4 EDWAV restarts), Fmax
  0.072 eV/Å, not converged; 2_scf+ not started. New scheme lets it progress but does not
  eliminate EDWAV. Keep task 17 pending.
- **Y@qHP cage weights:** both cages 45–46% each, Y atoms 7–9% in the two partly occupied
  bands; empty bands ~1%; spin up/down equal; not in table 14 (metal).

## Data updated

- 01 binding: Y qHP −0.701, qTP2 +0.825, stays yes, best qHP. 02: +Y qHP/qTP2 relaxations.
  03: 37 structures (11 complete, 9 partly, 17 not). 06: 32 rows (+Ba50/Ba qTP2). 07: 415 rows
  (+43 DPT). 09: 48 rows (+Ba50 3, +Y 6). 13: 31 pending (26 package + 5 later).
- DPT: 8 systems; old 6 rows unchanged; SERIES updated; Ba@qTP2 note; filling_series updated.
- Materials: 37 structures; Y@qHP added; Y@qTP2 omitted (does not stay); Ba DPT caveats; 9/20/1.
- Figure 1 (Y), S1 (Y binding), S6 (Ba50 electron filled); reports/project/paper/README/status
  updated; index 426; PDFs regenerated.

## Reproduce

    cd calculations/round10_2026-12-29
    python3 scripts/analyze_round10.py
    python3 scripts/make_round10_figures.py

DPT: PYTHONPATH=/tmp/btp2_lib python3 calculations/transport_dpt_2026-12-25/scripts/run_dpt.py

## Not included / caveats

- 17 is partial; 2_scf/dense/vibration/strain missing; no General timing for main 1_relax.
- 31 DPT tentative; 08 DPT upper bound due to flat VBM.
- Y@qHP metallic; no HSE; Sc still undecided.
- Full OUTCAR/EIGENVAL >100 kB gzipped; no POTCAR.
