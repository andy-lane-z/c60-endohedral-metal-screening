# Cage weights from PROCAR: where do the band-edge states live? (2026-12-27)

**Ca@qHP 50% and Ba@qHP 50%: 87–94% of the band-edge projection is on the metal-containing cage; the empty cage contributes 6–11% and the metal atom itself 0–3%. Na@qHP 100%: the two cages share the bands 47/53 and 54/46, metal 0%.**

Version 1.0 — 27 December 2026

Related material: the delivered PROCAR small tables and summary in
`../calculations/cage_weights/` and `../audit/cage_weights_summary.txt`; the script that
produced them is `inputs/task_package/cage_weights.py` (LORBIT = 11, 160 k-points, the 10
highest occupied and 10 lowest empty bands).

---

## 0. Summary

The three delivered tables are the PROCAR projections of the 20 bands around the gap for
Ca@qHP 50%, Ba@qHP 50% (both from the band calculations with the full cell: 120 C + 1 M;
one metal-containing cage and one empty cage) and Na@qHP 100% (120 C + 2 Na; both cages
contain a metal). We recomputed every number of the delivered summary from the CSVs
(6 band edges × 3 groups = 18 values, all match) and write the tables and figures below.

**Main result:** for Ca and Ba at 50% filling the highest occupied band (VBM) and the lowest
empty band (CBM) are **localised on the cage that contains the metal**: **87% (Ca VBM),
87% (Ca CBM), 89% (Ba VBM), 94% (Ba CBM)** of the classified projection; the empty cage
gives **10–11% (Ca)** and **6–11% (Ba)**; **the metal atom itself gives only 2.6–2.7% (Ca)
and 0.1–0.3% (Ba)**. For Na@qHP 100%, where both cages contain a metal, the two cages
share the band edges almost equally (47/53% and 54/46%), and the metal atoms contribute
0%.

**So the band-edge electrons live on the metal-containing *cage* (its carbon π states),
not on the metal atom.** The metal atom is largely ionised (it has donated its electrons
and is only a small part of the band-edge state); the cage that hosts it becomes
inequivalent to the empty cage, and its carbon states become the new band edges. In Na
100% all cages are equivalent, the two cages share the states, and the system is a metal
(consistent with the PBE bands). This is direct PROCAR evidence for the "electrons sit on
the filled cage" assumption of the two-site model, with the important refinement that
"on the filled cage" means "on the carbon cage around the metal", not "on the metal
atom".

---

## 1. Method and data

- The three CSVs were produced on the cluster by `cage_weights.py` from the PROCAR files of
  the earlier band calculations (Ca 50% `transport_stage4_inputs/2_bands_Ca_qHP_50pct`, Ba
  50% `bands_retry_mem180G/Ba_qHP_50pct`, Na `Na_qHP/2_bands`; LORBIT = 11, ISPIN = 1,
  160 k-points, energies along Γ–X–U–Y–Γ).
- For each structure the script groups the 120 carbon atoms into the 60 C nearest to each
  metal atom ("cage 1", "cage 2") and the remaining C ("empty"); the metal atom(s) form a
  separate group ("metal"). For Ca/Ba 50% there is one metal-containing cage ("cage 1")
  and one empty cage; for Na 100% both cages contain a metal.
- For each band and k-point the CSV lists the weight on each group, the energy and the
  occupation; the k-points are weighted by `kweight` (1/160). We sum `kweight × weight`
  over k for each band and normalise by the sum over the groups; this reproduces the
  delivered summary exactly. The VBM is the highest band with mean occupation > 0.5 of
  the maximum occupation, and the CBM is the next band: bands 245/246 for Ca and Ba,
  241/242 for Na.
- **Normalisation caveat:** the percentages are shares of the **projected weight on the
  classified atoms** (cage 1 + cage 2/empty + metal). The sum of these groups is about
  0.51–0.54 per band (column `projection_sum` in `../data/cage_weights_all_bands.csv`);
  the remaining weight is not on these atoms (interstitial/other projector components, as
  LORBIT = 11 does not give a complete atomic projection). The percentages therefore
  describe how the atomic projection is divided among the cages and the metal; they are
  not percentages of the total wavefunction. The absolute per-band weights are in the
  CSVs (e.g. Ca band 245: cage 1 = 0.459, empty = 0.052, metal = 0.014, sum 0.525).
- Band width is the energy range over the 160 k-points (unweighted max − min).

---

## 2. Band-edge weights

| System | band | role | E range (eV) | width (meV) | metal-containing cage | cage 1 | empty cage / cage 2 | metal atom |
|---|---|---|---|---|---|---|---|---|
| Ca@qHP 50% | 245 | VBM | -1.953 – -1.943 | 9.6 | 87.5% | 87.5% | empty cage 9.9% | 2.7% |
| Ca@qHP 50% | 246 | CBM | -1.748 – -1.542 | 206.1 | 86.8% | 86.8% | empty cage 10.6% | 2.6% |
| Ba@qHP 50% | 245 | VBM | -1.843 – -1.811 | 32.0 | 89.3% | 89.3% | empty cage 10.6% | 0.1% |
| Ba@qHP 50% | 246 | CBM | -1.715 – -1.532 | 183.4 | 93.5% | 93.5% | empty cage 6.1% | 0.3% |
| Na@qHP 100% | 241 | VBM | -1.701 – -1.581 | 120.1 | 100.0% | 46.5% | cage 2 53.5% | 0.0% |
| Na@qHP 100% | 242 | CBM | -1.649 – -1.537 | 112.2 | 100.0% | 53.5% | cage 2 46.5% | 0.0% |

*Table 1. Band-edge states: energy range, bandwidth and the k-weighted share of the
projected weight on the metal-containing cage, the empty cage (or cage 2 for Na) and the
metal atom. Delivered summary values (rounded) are 87/10/3, 87/11/3, 89/11/0, 94/6/0,
47/53/0, 54/46/0; all 18 numbers match.*

![Figure 1](../figures/fig1_cage_weights.png)

*Figure 1. (a) Ca@qHP 50% and Ba@qHP 50%: the band-edge states are on the metal-containing
cage (87–94%); the empty cage has 6–11%; the metal atom 0–3%. (b) Na@qHP 100%: the two
cages share the states 47/53 and 54/46; the metal atom 0%.*

**Bandwidths:** the Ca VBM is almost flat (**9.6 meV** over the whole path), the Ba VBM is
narrow (32 meV); the CBM is wider (206 meV Ca, 183 meV Ba). Na VBM/CBM are 120/112 meV.
This is consistent with the earlier observation that the Ca 50% VBM is a flat band: it is
a cage-localised state on the filled cage, with a small hopping width to the next filled
cage. Ba 50% is similar but less extreme.

**All 20 bands:** the band-by-band weights (Table 2, Figure 2) show that the filled-cage
character is not limited to the band-edge pair: several bands above the gap also sit on
the filled cage (e.g. band offsets +6, +7, +8, +10 in Ca/Ba). The metal atom itself stays
small in every band: the maximum over the 20 bands is **3.1% (Ca), 1.5% (Ba), 13.2% (Na,
band offset +10)**; at the band edges it is ≤ 2.7%. The "metal projection is low" is
therefore not an artefact of one band: the metal s/d states are not what forms the band
edges.

| System | band | offset | role | width (meV) | cage 1 | empty / cage 2 | metal atom |
|---|---|---|---|---|---|---|---|
| Ca@qHP 50% | 236 | -9 | other | 218.1 | 42.0% | 57.8% | 0.2% |
| Ca@qHP 50% | 237 | -8 | other | 209.3 | 70.1% | 28.8% | 1.1% |
| Ca@qHP 50% | 238 | -7 | other | 102.7 | 69.7% | 29.0% | 1.3% |
| Ca@qHP 50% | 239 | -6 | other | 215.6 | 39.5% | 59.9% | 0.6% |
| Ca@qHP 50% | 240 | -5 | other | 149.8 | 61.3% | 38.2% | 0.6% |
| Ca@qHP 50% | 241 | -4 | other | 126.7 | 47.5% | 52.2% | 0.3% |
| Ca@qHP 50% | 242 | -3 | other | 102.5 | 40.8% | 58.9% | 0.4% |
| Ca@qHP 50% | 243 | -2 | other | 102.3 | 13.2% | 86.7% | 0.1% |
| Ca@qHP 50% | 244 | -1 | other | 216.5 | 18.6% | 81.2% | 0.2% |
| Ca@qHP 50% | 245 | +0 | VBM | 9.6 | 87.5% | 9.9% | 2.7% |
| Ca@qHP 50% | 246 | +1 | CBM | 206.1 | 86.8% | 10.6% | 2.6% |
| Ca@qHP 50% | 247 | +2 | other | 56.7 | 53.4% | 46.3% | 0.2% |
| Ca@qHP 50% | 248 | +3 | other | 45.8 | 19.9% | 80.0% | 0.1% |
| Ca@qHP 50% | 249 | +4 | other | 158.8 | 41.2% | 58.3% | 0.4% |
| Ca@qHP 50% | 250 | +5 | other | 246.3 | 8.6% | 91.2% | 0.2% |
| Ca@qHP 50% | 251 | +6 | other | 302.1 | 81.2% | 15.7% | 3.1% |
| Ca@qHP 50% | 252 | +7 | other | 369.6 | 12.9% | 87.0% | 0.1% |
| Ca@qHP 50% | 253 | +8 | other | 190.0 | 84.4% | 15.3% | 0.3% |
| Ca@qHP 50% | 254 | +9 | other | 152.8 | 67.4% | 32.4% | 0.2% |
| Ca@qHP 50% | 255 | +10 | other | 119.0 | 83.2% | 16.5% | 0.3% |
| Ba@qHP 50% | 236 | -9 | other | 217.0 | 42.0% | 58.0% | 0.0% |
| Ba@qHP 50% | 237 | -8 | other | 215.8 | 66.8% | 32.9% | 0.2% |
| Ba@qHP 50% | 238 | -7 | other | 135.8 | 62.6% | 37.2% | 0.2% |
| Ba@qHP 50% | 239 | -6 | other | 204.7 | 49.6% | 50.2% | 0.2% |
| Ba@qHP 50% | 240 | -5 | other | 148.0 | 61.6% | 38.3% | 0.1% |
| Ba@qHP 50% | 241 | -4 | other | 123.4 | 51.0% | 48.9% | 0.1% |
| Ba@qHP 50% | 242 | -3 | other | 118.9 | 37.9% | 62.0% | 0.1% |
| Ba@qHP 50% | 243 | -2 | other | 101.7 | 12.9% | 87.1% | 0.0% |
| Ba@qHP 50% | 244 | -1 | other | 211.5 | 19.6% | 80.3% | 0.1% |
| Ba@qHP 50% | 245 | +0 | VBM | 32.0 | 89.3% | 10.6% | 0.1% |
| Ba@qHP 50% | 246 | +1 | CBM | 183.4 | 93.5% | 6.1% | 0.3% |
| Ba@qHP 50% | 247 | +2 | other | 75.8 | 52.9% | 46.8% | 0.3% |
| Ba@qHP 50% | 248 | +3 | other | 45.3 | 17.9% | 82.1% | 0.0% |
| Ba@qHP 50% | 249 | +4 | other | 164.1 | 41.1% | 58.8% | 0.2% |
| Ba@qHP 50% | 250 | +5 | other | 251.0 | 9.0% | 91.0% | 0.1% |
| Ba@qHP 50% | 251 | +6 | other | 320.3 | 82.7% | 15.8% | 1.5% |
| Ba@qHP 50% | 252 | +7 | other | 372.8 | 13.9% | 86.1% | 0.0% |
| Ba@qHP 50% | 253 | +8 | other | 201.5 | 87.1% | 12.6% | 0.3% |
| Ba@qHP 50% | 254 | +9 | other | 135.8 | 73.8% | 26.0% | 0.2% |
| Ba@qHP 50% | 255 | +10 | other | 139.5 | 86.5% | 13.3% | 0.2% |
| Na@qHP 100% | 233 | -8 | other | 266.7 | 67.7% | 32.3% | 0.0% |
| Na@qHP 100% | 234 | -7 | other | 284.6 | 32.5% | 67.4% | 0.1% |
| Na@qHP 100% | 235 | -6 | other | 146.8 | 54.3% | 45.6% | 0.1% |
| Na@qHP 100% | 236 | -5 | other | 135.3 | 45.6% | 54.3% | 0.1% |
| Na@qHP 100% | 237 | -4 | other | 90.0 | 46.3% | 53.6% | 0.0% |
| Na@qHP 100% | 238 | -3 | other | 103.6 | 54.3% | 45.7% | 0.0% |
| Na@qHP 100% | 239 | -2 | other | 69.6 | 56.5% | 43.5% | 0.0% |
| Na@qHP 100% | 240 | -1 | other | 261.6 | 42.6% | 57.2% | 0.2% |
| Na@qHP 100% | 241 | +0 | VBM | 120.1 | 46.5% | 53.5% | 0.0% |
| Na@qHP 100% | 242 | +1 | CBM | 112.2 | 53.5% | 46.5% | 0.0% |
| Na@qHP 100% | 243 | +2 | other | 143.7 | 60.6% | 39.4% | 0.0% |
| Na@qHP 100% | 244 | +3 | other | 146.4 | 39.3% | 60.7% | 0.0% |
| Na@qHP 100% | 245 | +4 | other | 243.2 | 60.5% | 39.5% | 0.0% |
| Na@qHP 100% | 246 | +5 | other | 295.7 | 39.4% | 60.6% | 0.0% |
| Na@qHP 100% | 247 | +6 | other | 286.5 | 53.6% | 46.3% | 0.1% |
| Na@qHP 100% | 248 | +7 | other | 460.6 | 46.2% | 53.4% | 0.4% |
| Na@qHP 100% | 249 | +8 | other | 206.8 | 50.1% | 49.8% | 0.1% |
| Na@qHP 100% | 250 | +9 | other | 210.7 | 48.7% | 48.3% | 3.1% |
| Na@qHP 100% | 251 | +10 | other | 185.8 | 58.5% | 28.3% | 13.2% |
| Na@qHP 100% | 252 | +11 | other | 175.8 | 34.6% | 60.7% | 4.6% |

*Table 2. All 20 bands around the gap: offset 0 = VBM, +1 = CBM; share on cage 1 (the
metal-containing cage in Ca/Ba, one of the two cages in Na), empty cage / cage 2, metal
atom.*

![Figure 2](../figures/fig2_band_profiles.png)

*Figure 2. (a) Share on cage 1 versus band offset. (b) Share on the metal atom; the maximum
is 13.2% for Na at band offset +10; at the band edges it is ≤ 2.7% for Ca and ≤ 0.3% for
Ba.*

---

## 3. What this says about the chemistry / the two-site model

1. **The band-edge states are cage states of the filled cage.** For Ca/Ba 50% the
   occupied band and the empty band are both built mainly from the carbon orbitals of the
   60-atom cage that hosts the metal (87–94% of the classified projection); the empty
   cage contributes only 6–11%. The metal atom contributes 0–3%. In the language of the
   two-site model, the "site" that carries the band-edge electron is the **filled cage**
   (its carbon π states), not the metal atom.
2. **The metal acts as a donor / structural perturber, not as the host of the state.**
   This explains why the metal projection is unexpectedly small: after donating its
   valence electrons, the metal is mostly ionised; its remaining effect is electrostatic
   (it makes the filled cage different from the empty cage) and structural (the filled
   cage relaxes/distorts). The bands remain carbon-dominated.
3. **Why 50% filling gives a gap and 100% Na is a metal.** At 50% only every other cage
   has a metal; the filled cages form a sublattice separated by empty cages, and the
   filled-cage state is narrow (Ca VBM 9.6 meV) → a gap opens between the filled-cage
   states and the next band. At 100% Na every cage is filled and equivalent; the two cages
   share the states 47/53 and 54/46, the bands are wider (120/112 meV), and the system is
   a metal. This is consistent with the band pictures and with the "filling is a
   structure, not doping" picture.
4. **Direct evidence for the two-site assumption.** The paper report previously listed
   "the two electrons are both on the filled cage has no direct evidence" as a limitation.
   The PROCAR weights now show that the band-edge states are indeed on the filled cage
   (87–94%), with the refinement above: the electrons are in the filled cage's carbon
   states, not on the metal atom. For Na 100%, both cages are equivalent as expected.
5. **Caveat for the two-site model:** the model puts electrons on filled cages; the
   PROCAR supports that at the band edges, but it does not prove the integrated charge
   (Bader) or the occupancy beyond the 20 bands. A Bader/charge integration would be the
   next check if a stronger statement is needed. Also the weights are from PBE band
   calculations (LORBIT = 11), not HSE; the orbital character should be similar but not
   identical.
6. **What "metal projection low" does not mean:** it does not mean the metal is
   irrelevant. The metal determines which cage is filled (and its distortion/charge
   transfer), and the filled-cage band edges exist because the metal has donated
   electrons and shifted the filled-cage states. The electronic structure is still
   "metal-doped C60 network"; the band-edge states are just carbon-dominated, as in
   graphite/graphene or in C60 salts.

---

## 4. Verification

- Delivered summary vs our recomputation: 6 band edges × 3 groups = 18 values; **all
  match** after rounding (Table 3).
- The delivered CSV files are checked against `audit/cage_weights_summary.txt`; the
  script `cage_weights.py` is unchanged (copied in `../scripts/`).
- The band edges chosen from the occupations agree with the earlier band structures
  (Ca 245/246, Ba 245/246, Na 241/242; energies and k-paths consistent).
- The normalization caveat (projection sum 0.51–0.54 per band) is reported above; the
  delivered percentages use the same normalization as the script.

| Check | Recomputed | Delivered / expected | Match |
|---|---|---|---|
| failed jobs: EDWAV at rot.F:805 (gradient not orthogonal) | 3 | 3/3 | True |
| failed jobs: last DAV step | 06_Ba50_zigzag=5; 07_Ba50_double=5; 17_Ba25=5 | 5 for all three | True |
| cage weights Ca_qHP_50pct band 245 (VBM) | cage1 87.5%; empty 9.9%; metal 2.7% | 第 245 带（最高占据带）：笼 1 87 %，空笼 10 %，金属 3 % | True |
| cage weights Ca_qHP_50pct band 246 (CBM) | cage1 86.8%; empty 10.6%; metal 2.6% | 第 246 带（最低空带）：笼 1 87 %，空笼 11 %，金属 3 % | True |
| cage weights Ba_qHP_50pct band 245 (VBM) | cage1 89.3%; empty 10.6%; metal 0.1% | 第 245 带（最高占据带）：笼 1 89 %，空笼 11 %，金属 0 % | True |
| cage weights Ba_qHP_50pct band 246 (CBM) | cage1 93.5%; empty 6.1%; metal 0.3% | 第 246 带（最低空带）：笼 1 94 %，空笼 6 %，金属 0 % | True |
| cage weights Na_qHP_100pct band 241 (VBM) | cage1 46.5%; cage2 53.5%; metal 0.0% | 第 241 带（最高占据带）：笼 1 47 %，笼 2 53 %，金属 0 % | True |
| cage weights Na_qHP_100pct band 242 (CBM) | cage1 53.5%; cage2 46.5%; metal 0.0% | 第 242 带（最低空带）：笼 1 54 %，笼 2 46 %，金属 0 % | True |

*Table 3. Recomputed vs delivered summary.*

---

## 5. What this establishes, and what it does not

**Establishes:**

1. For Ca@qHP 50% and Ba@qHP 50%, the VBM and CBM are **localised on the
   metal-containing cage**: 87/87% (Ca) and 89/94% (Ba) of the classified projection; the
   empty cage contributes 10/11% (Ca) and 11/6% (Ba); the metal atom 2.7/2.6% (Ca) and
   0.1/0.3% (Ba).
2. For Na@qHP 100% both cages are equivalent: 47/53% and 54/46% on cage 1/2, metal 0%.
3. The metal atom projection is low throughout the 20 bands: max 3.1% (Ca), 1.5% (Ba),
   13.2% (Na, band +10); the band-edge states are carbon-dominated.
4. The Ca 50% VBM is a flat band (9.6 meV); Ba VBM 32 meV; CBM 206/183 meV; Na 120/112 meV.

**Does not establish:**

1. **Integrated charge / Bader.** The band-edge projection is not a charge analysis; the
   statement is about the 20 bands around the gap, not the total electron density.
2. **A complete orbital decomposition.** The classified groups sum to ~0.51–0.54 per
   band; the percentages are shares of the atomic projection, not of the total
   wavefunction. The interstitial/other weight is not assigned.
3. **HSE-level orbital character.** The PROCAR comes from PBE band runs; HSE changes the
   gap and can mix states, though the carbon-dominated character is unlikely to change
   qualitatively.
4. **Why the metal atom is so low** beyond the donor/ionised picture; a Bader analysis
   and a metal-projected DOS would quantify it.
5. **Anything about qTP2 or other fillings.** Only the three delivered structures were
   analysed.

---

## 6. Next steps

1. **Report/figure:** add the cage weights to the paper's evidence for the two-site
   model: the VBM/CBM are on the filled cage (87–94%), not on the metal atom; replace
   the "no direct evidence" limitation; add the caveat about the projection normalization
   and carbon-dominated character. (A new SI figure and one sentence in the main text are
   enough; the main figures need not change.)
2. **If a stronger statement is needed:** run a Bader/charge integration on the same
   cells (PROCAR is already there; CHGCAR is on the cluster) or a metal-projected DOS to
   quantify the ionised metal; this would also show where the donated electrons reside
   in real space.
3. **Na@qHP 100%:** the 47/53 and 54/46 split confirms equivalent cages; the metal atom
   0% is consistent with a metallic, carbon-dominated band. No further calculation is
   needed for the present claim.
4. **Other fillings:** if Ca/Ba@qHP 25%/75% and qTP2 50% become available, run
   `cage_weights.py` on their band directories (it is cheap) to check whether the
   filled-cage localisation persists; this would test the two-site model across filling.

---

## 7. Data and files

    calculations/round9_2026-12-27/
        report/cage_weights_2026-12-27.md   this report
        data/cage_weights_bands.csv / .md   VBM/CBM weights and bandwidths
        data/cage_weights_all_bands.csv / .md  20 bands around the gap
        data/cage_weights_k.csv             per-k energies and weights of the VBM/CBM
        data/verification.csv / .md         recomputation vs delivered summary
        figures/fig1_cage_weights.png, fig2_band_profiles.png
        calculations/cage_weights/*.csv     the delivered PROCAR tables (unchanged)
        scripts/cage_weights.py             the delivered script (unchanged)
        scripts/analyze_round9.py           recomputes the tables and the verification

Reproduce with:

    cd calculations/round9_2026-12-27
    python3 scripts/analyze_round9.py
    python3 scripts/make_round9_tables.py
    python3 scripts/make_round9_figures.py

The delivered tables are unchanged; `cage_weights.py` on the cluster produced them from
the PROCAR files. Full PROCAR files were not delivered (too large).
