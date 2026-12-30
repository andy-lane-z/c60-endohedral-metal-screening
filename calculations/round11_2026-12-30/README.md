# Round 11 results, 2026-12-30

Deliveries: 35 (Na@qTP2: 2_scf, 3_dense, 4_vibration, cage weights) and 41 (Sc@qHP:
1_relax, 1b_spin, 2_scf, 3_dense, 4_vibration, cage weights). See report/round11_2026-12-30.md.

## Key results

- **Sc@qHP stays: binding −0.381 eV/Sc** (1_relax converged, Fmax 0.017 eV/Å); metal
  (PBE gap −0.089 eV); modes 181–398 cm⁻¹, no imaginary; both cages 42–45% each, Sc 10–15%.
  Sc@qTP2 +1.139 eV (leaves). **30 metals: 10 stay (alkali, Ca, Sr, Ba, Sc@qHP, Y@qHP),
  20 do not; all decided.** Sc and Y are the only transition metals that stay, only in qHP.
- **Na@qTP2: vibration + dense.** Modes 46/50/52 cm⁻¹; NELECT 241 → odd-electron metal
  (band 121 half-filled; 0.882 eV is a band separation, not a gap; ISMEAR=-5 gives negative
  occupations for band 121). One cage: 100% cage, Na 0%. No HSE/DPT.
- **17 and 11 large cells stopped:** 17 has 21 converged steps, 4 with wrong forces (2-node
  random errors), Fmax 0.072, not converged; large cells on hold. Other 12 small cells continue (09,10,19,26,28,30,32–34,36–38).
- **37 structures: 13 complete, 8 partly, 16 not; pending 29 (24 package = 12 now + 12 on
  hold, plus 5 later); index 434.**

## Data updated

- 01 Sc qHP −0.381, qTP2 +1.139, stays yes, best qHP; 02 128; 03 37 (13/8/16); 04 15;
  09 57; 13 29 (batch now/on hold/later); 06/07/14 unchanged.
- materials: 37 structures (13/8/16), 93 folders, 21 structures; Sc@qHP added; Na@qTP2
  complete (metal); 30 metals 10/20; notes updated.
- Figure 1 (Sc brown; 10/15 qHP, 7/18 qTP2), S1, R1/R2; reports/PDFs; README, status,
  inputs, history.

## Reproduce

    cd calculations/round11_2026-12-30
    python3 scripts/analyze_round11.py

## Caveats

- 17 not converged; 11 large cells on hold; 29 pending.
- Na@qTP2: 0.882 eV not a gap; ISMEAR=-5 negative occupations; no HSE/DPT.
- Sc/Y@qHP metals; no HSE/DPT; not in thermoelectric ranking.
- Cage weights PBE, spin-polarized (Sc/Y), 73 k (Sc/Y) or 130 k (Na qTP2); relative shares.
