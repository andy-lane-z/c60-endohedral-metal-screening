# Round 3b results, 2026-12-04: 3d metals and the Cs qHP completion

**The 3d series (Sc, Ti, V, Cr, Mn, Fe, Co, Ni, Cu, Zn) plus the missing Cs qHP run**

Version 1.0 — 07 December 2026

Related material: the s-block round-3a report is in
[../round3a_2026-11-23/report/round3a_2026-11-23_results.md](../../round3a_2026-11-23/report/round3a_2026-11-23_results.md),
the pilot and round-2 reports in ../pilot_2026-11-18/ and ../round2_2026-11-19/, and the audit in
[../../report/endohedral_c60_network_feasibility_report.md](../../round0_centre_start_32metals_2026-10/report_centre_start_audit.md).

---

## 0. Summary

Round 3b contains 68 calculations: the 3d metals Sc, Ti, V, Cr, Mn, Fe, Co, Ni, Cu and Zn,
each with a bulk reference, one to three isolated-cage spin states, and high- and low-spin qHP
and qTP2 networks, plus the missing Cs qHP run.

**Only 43 of the 68 runs are usable** (normal termination, converged final SCF, final force
below 0.02 eV/A, intact cage, and network stress below 2 kB). The other 25 runs failed or were
left incomplete, and the failures are concentrated exactly in the qHP networks of the middle
3d metals. This is the dominant result of the round.

**Key results:**

1. **The 3d network calculations are much harder than the s-block ones.** qHP is usable for only
   6 of 18 attempted runs (Co, Cr, Zn, Cs; Cu, Fe, Mn, Ni, Sc, Ti, V failed). qTP2 is usable for
   10 of 17 (Co, Cr, Cu, Ni, Sc, Ti, Zn; Fe, Mn, V failed). Fe, Mn and V have **no usable network
   result at all**; Ni, Cu, Sc and Ti only have qTP2.
2. **All usable 3d metals are metastable with respect to their bulk metal.** The binding energy
   per metal is positive for every 3d case: Sc +0.84 (isolated) / +1.14 (qTP2); Zn +0.92 / +0.89
   (qHP) / +0.87 (qTP2); Ti +2.22 / +2.70; V +3.23 (isolated only); Cu +3.40 / +3.31;
   Mn +3.77 (isolated only); Cr +4.10 / +3.57 (qHP) / +3.61 (qTP2); Fe +4.14 (isolated only);
   Co +4.57 / +4.34 / +4.40; Ni +4.54 (qTP2 only). This contrasts with the heavy s-block metals,
   which were stable against their bulk phase.
3. **Cr and Co strongly stabilise qHP polymerisation.** The change in qHP polymerisation energy is
   Cr -1.05 eV per two cages and Co -0.45 eV; Cs -0.27, Zn -0.07, Cu/Zn small. Sc and Ti slightly
   destabilise qTP2 (+0.30 and +0.49 eV per cage). The 3d metals that do converge therefore show
   a real electronic effect on the networks, but they are not thermodynamically favoured against
   bulk metal.
4. **The Cs qHP run completes the s-block series.** Cs in qHP binds at -0.648 eV per metal (versus
   -0.513 isolated and -0.508 in qTP2), with a qHP polymerisation effect of -0.270 eV per two
   cages. qHP is the best host for Cs, consistent with the s-block trend.
5. **Isolated 3d spin states are mostly cage-wall bound.** Sc, Ti, V, Cr and Fe sit 1.6-1.9 Å
   off-centre with M-C distances of 2.0-2.3 Å; Mn is about 1.0 Å off-centre; Co, Cu and Zn stay
   near the centre (0.01-0.03 Å). In the networks, Co, Cr, Cu, Ni and Zn are centred
   (0.01-0.03 Å), while Sc and Ti in qTP2 remain 1.6-1.7 Å off-centre.
6. **The converged cages and networks are intact:** 90 C-C bonds for the isolated cage, 188 for
   qHP and 94 for qTP2, longest bond 1.627 Å, and all metals inside their cages. The network
   in-plane stress is below 0.5 kB for every usable run.

The practical conclusion is that the 3d metals need a different electronic-structure strategy
(DFT+U, better SCF mixing, possibly a different smearing or occupation scheme) before their
networks can be compared on equal footing with the s-block results. The present round gives a
usable first look at Sc, Zn, Cr, Co, Cu, Ni and Ti, but Fe, Mn and V remain open.

---

## 1. Runs and methods

The 68 directories follow the same layout as the s-block round:

- <M>/0_REF_<M>_bulk_metal: bulk reference. Cr and Mn use two-atom (antiferromagnetic) cells;
  Co, Sc, Ti and Zn use two-atom hcp cells; Cu, Fe, Ni and V use one-atom primitive cells.
- <M>/1_isolated_C60_<M>_inside[_Nunpaired]: one to three fixed spin states per metal.
- <M>/2_qHP_<M>_inside_cage_{high,low}_spin: 120 C + 2 metals, c = 25 A fixed.
- <M>/2_qTP2_<M>_inside_cage_{high,low}_spin: 60 C + 1 metal.

The settings are identical to the previous rounds: PBE + D3(BJ), ENCUT 520 eV, ISYM = 0,
EDIFF = 1E-5, EDIFFG = -0.02 eV/A, NELM = 300, SIGMA = 0.005 eV (isolated) or 0.05 eV
(networks), IDIPOL = 4 or 3, KPAR = 4 for the networks. Bulk runs use KSPACING 0.12,
Methfessel-Paxton smearing 0.1 eV and the energy criterion EDIFFG = 1E-4 eV. **No DFT+U was
used** (LDAU is not set in any INCAR); the 3d runs are plain PBE.

Reference energies are taken from the pilot (identical settings):
E(C60) = -536.150272 eV, E(qHP) = -1072.433489 eV, E(qTP2) = -536.751538 eV.
Cs isolated, bulk and qTP2 values are taken from round 3a; the Cs qHP value is from this round.

POTCAR files are not included in the repository. The raw tree is provided as a GitHub Release
asset (see Section 8).

---

## 2. Convergence landscape

A run is counted as usable if it terminated normally, its final electronic step converged,
its final maximum force is below 0.02 eV/A, the cage check passes, and the network in-plane
stress is below 2 kB. Runs with an SCF-at-NELM step earlier in the relaxation are kept but
flagged as "usable (SCF history)".

| Metal | isolated usable/total | qHP usable/total | qTP2 usable/total |
|---|---|---|---|
| Sc | 2/2 | 0/1 | 1/1 |
| Ti | 3/3 | 0/2 | 2/2 |
| V | 3/3 | 0/2 | 0/2 |
| Cr | 2/3 | 2/2 | 2/2 |
| Mn | 2/3 | 0/2 | 0/2 |
| Fe | 2/3 | 0/2 | 0/2 |
| Co | 1/2 | 2/2 | 2/2 |
| Ni | 0/2 | 0/2 | 1/2 |
| Cu | 1/1 | 0/1 | 1/1 |
| Zn | 1/1 | 1/1 | 1/1 |

![Figure 1](../figures/fig1_convergence_matrix.png)

*Figure 1. Converged/attempted runs per metal and host. Red = none usable, orange = some usable,
blue = all usable.*

The failure modes are:

- **SCF that does not converge** (electronic loop at NELM, often with a huge residual force
  in the first one or two ionic steps): Fe qHP both spins, Fe qTP2 low, Ni qHP both, Sc qHP,
  Ti qHP, V qHP, Mn qHP low, Mn qTP2 low, Cu qHP. This is the most common failure for the
  middle 3d metals.
- **ZBRENT line-search failure**: Co isolated 1-unpaired, Cr isolated 6-unpaired, Fe isolated
  4-unpaired, Fe qTP2 high.
- **Incomplete runs with no usable final state**: Mn isolated 1-unpaired, Mn qHP low,
  Ti qHP low, V qHP low (no CONTCAR or zero ionic steps).

Only 4 of the 18 qHP attempts (Co two, Cr two, Zn one, Cs one) and 10 of the 17 qTP2 attempts
are usable. The two strongest failure clusters are qHP of Fe/Mn/V/Ni/Cu/Sc/Ti and qTP2 of
Fe/Mn/V. This is not a subtle convergence issue: several of these runs stop after one or two
ionic steps with forces of several eV/A and stresses of tens of kB.

**Interpretation:** the 3d metals are open-shell, magnetic and metallic; combined with the
strained qHP cage and SIGMA = 0.05 eV smearing, the SCF frequently falls into a poorly
converging state. The next round needs a more robust electronic strategy before the missing
3d network data can be obtained (Section 7).

---

## 3. Isolated 3d spin states

For the metals with more than one usable spin state, the relative energies are:

| Metal | state (moment) | relative energy (eV) |
|---|---|---|
| Sc | doublet (1) | 0.000 |
| Sc | 3 unpaired | +0.280 |
| Ti | singlet (0) | 0.000 |
| Ti | 2 unpaired | +0.128 |
| Ti | 4 unpaired | +0.832 |
| V | doublet (1) | 0.000 |
| V | 3 unpaired | +0.659 |
| V | 5 unpaired | +1.396 |
| Cr | singlet (0) | 0.000 |
| Cr | 2 unpaired | +0.232 |
| Mn | 5 unpaired | 0.000 |
| Mn | 7 unpaired | +0.087 |
| Fe | 2 unpaired | 0.000 |
| Fe | singlet (0) | +0.425 |
| Co | 3 unpaired | only usable state |
| Cu | doublet (1) | only state |
| Zn | singlet (0) | only state |
| Ni | no usable isolated state | - |

![Figure 4](../figures/fig4_spin_states_3d.png)

*Figure 4. Energy of each computed isolated M@C60 spin state relative to the lowest one;
labels give the final moment in uB.*

The ground states at the PBE level are Sc doublet, Ti singlet, V doublet, Cr singlet,
Mn 5-unpaired, Fe 2-unpaired, Co 3-unpaired, Cu doublet and Zn singlet. The splittings range
from 0.09 eV (Mn) to 1.40 eV (V). These values are PBE without +U; the spin-state ordering of
3d metal complexes is known to be sensitive to the exchange-correlation treatment, so the
ordering should be re-checked with PBE+U or a hybrid for the metals that will be carried
forward. Co is a special case: only the 3-unpaired state converged (the 1-unpaired state died
with ZBRENT).

**Geometry.** Sc, Ti, V, Cr and Fe bind to the cage wall: displacement 1.6-1.9 Å, M-C minimum
2.0-2.3 Å. Mn is about 1.0 Å off-centre (M-C 2.5-2.6 Å). Co (3-unpaired), Cu and Zn stay near
the centre (0.01-0.03 Å; M-C 3.5 Å). Ni has no usable isolated state. The off-centre binding
is a genuine chemical effect, not a symmetry artefact: the displaced starts were used in every
case.

---

## 4. Usable network results

### 4.1 Binding energies

The binding energy is per metal, relative to the bulk metal; positive means the endohedral
state is above the phase-separated state (metastable).

| Metal | bulk E/atom (eV) | iso usable/total | best iso state | binding iso (eV) | qHP usable/total | binding qHP (eV) | qTP2 usable/total | binding qTP2 (eV) | poly qHP (eV) | poly qTP2 (eV) |
|---|---|---|---|---|---|---|---|---|---|---|
| Cs | -0.9437 | 3a | doublet (1) [3a] | -0.513 | 1/1 | -0.648 | 3a | -0.508 | -0.270 | 0.006 |
| Sc | -6.6471 | 2/2 | doublet (1) | 0.835 | 0/1 | n/a | 1/1 | 1.139 | n/a | 0.304 |
| Ti | -8.4556 | 3/3 | singlet (0) | 2.215 | 0/2 | n/a | 2/2 | 2.703 | n/a | 0.488 |
| V | -9.6878 | 3/3 | doublet (1) | 3.230 | 0/2 | n/a | 0/2 | n/a | n/a | n/a |
| Cr | -10.0022 | 2/3 | singlet (0) | 4.096 | 2/2 | 3.570 | 2/2 | 3.605 | -1.052 | -0.491 |
| Mn | -9.3134 | 2/3 | 5 unpaired | 3.774 | 0/2 | n/a | 0/2 | n/a | n/a | n/a |
| Fe | -8.6063 | 2/3 | 2 unpaired | 4.141 | 0/2 | n/a | 0/2 | n/a | n/a | n/a |
| Co | -7.4607 | 1/2 | 3 unpaired | 4.566 | 2/2 | 4.341 | 2/2 | 4.397 | -0.450 | -0.169 |
| Ni | -5.9408 | 0/2 | n/a | n/a | 0/2 | n/a | 1/2 | 4.539 | n/a | n/a |
| Cu | -4.3189 | 1/1 | doublet (1) | 3.395 | 0/1 | n/a | 1/1 | 3.308 | n/a | -0.087 |
| Zn | -1.5227 | 1/1 | singlet (0) | 0.923 | 1/1 | 0.888 | 1/1 | 0.868 | -0.072 | -0.055 |

![Figure 2](../figures/fig2_binding_3d.png)

*Figure 2. Binding energies of the 3d metals and Cs in the isolated cage and the two networks.
An x marks a host for which no converged run exists.*

The 3d metals are all metastable against bulk metal, by between +0.84 eV (Sc) and +4.57 eV
(Co). The least metastable are Sc (+0.84 isolated, +1.14 qTP2) and Zn (+0.87-0.92 in all
three hosts); the most metastable are Co, Fe and Cr (about +4.1 to +4.6). This ordering
largely follows the bulk cohesive energy (Sc and Zn are weakly bound metals; Fe, Co and Cr
are strongly bound), as in the s-block series.

**Important caveat:** the bulk references still contain D3(BJ) and are not fully relaxed.
Several bulk cells carry large residual stress (Cu 13.5 kB, Mn 4.3, Cr -3.7, V -3.1,
Fe -2.2, Co -2.1, Ni 3.0 kB), and the D3 correction contracts the lattices by 1-4 percent.
This makes the reported binding energies uncertain by roughly 0.3-0.5 eV for the 3d metals,
larger than for the s-block. The qualitative statement "3d metals are metastable against
their bulk phase" is robust, but the numerical ordering should not be used quantitatively
until the bulk references are recomputed without D3.

### 4.2 Effect on polymerisation

![Figure 3](../figures/fig3_polymerisation_3d.png)

*Figure 3. Change in polymerisation energy caused by the metal. Negative means the doped
network is stabilised relative to isolated M@C60.*

The metals with usable data show:

- **Cr strongly stabilises qHP** (-1.05 eV per two cages) and also stabilises qTP2
  (-0.49 eV per cage).
- **Co stabilises both networks** (qHP -0.45, qTP2 -0.17).
- **Cs stabilises qHP** (-0.27) and is neutral for qTP2 (+0.006).
- **Zn and Cu are weakly stabilising** (between -0.05 and -0.09 eV).
- **Sc and Ti destabilise qTP2** (+0.30 and +0.49 eV per cage), and their qHP runs failed.

The Cr result is notable: it is the only 3d metal for which a large qHP polymerisation
stabilisation is obtained from converged calculations. Its qHP binding is also the least
unfavourable of the 3d qHP entries (+3.57 eV per Cr).

### 4.3 The Cs qHP completion

The round-3a Cs series lacked only qHP. The new run gives:

| Host | binding per Cs (eV) | change in polymerisation (eV) |
|---|---|---|
| isolated C60 | -0.513 | - |
| qHP | **-0.648** | -0.270 per two cages |
| qTP2 | -0.508 | +0.006 per cage |

qHP is the best host for Cs, with a moderate polymerisation stabilisation. This is consistent
with Na, K and Rb in round 3a: the heavy alkalis prefer qHP, and the stabilisation decreases
from Na (-0.52) through Cs (-0.27) to Rb (-0.31) in the same range.

### 4.4 Geometry and cage integrity

For the usable network runs:

- Co qHP: both Co about 0.02 Å off-centre, Co-C 3.48 Å; qTP2: 0.01-0.02 Å, Co-C 3.52 Å.
- Cr qHP: 0.02 Å, Cr-C 3.48 Å; qTP2: 0.01-0.02 Å, Cr-C 3.52 Å.
- Cu qTP2: 0.02 Å, Cu-C 3.51 Å.
- Ni qTP2 (SCF history): 0.03 Å, Ni-C 3.50 Å.
- Zn qHP/qTP2: 0.01 Å, Zn-C 3.49-3.51 Å.
- Cs qHP: 0.01 Å, Cs-C 3.49 Å.
- Sc qTP2: 1.60 Å off-centre, Sc-C 2.15 Å.
- Ti qTP2: 1.71 Å, Ti-C 2.06 Å.

The isolated-cage geometries are the opposite for the early 3d metals: Sc, Ti, V, Cr and Fe
are 1.6-1.9 Å off-centre and bound to the cage wall, while Co, Cu and Zn are centred. The
networks therefore change the preferred metal position for Co and Cr (centred in the network,
wall-bound in the isolated cage) but not for Sc and Ti (wall-bound in both).

All usable runs have intact cages: 90 C-C bonds (isolated), 188 (qHP) and 94 (qTP2), with the
reference coordination pattern, longest C-C bond 1.627 Å, and every metal inside its cage.
The network in-plane stress is below 0.5 kB in every usable run.

---

## 5. What round 3b establishes, and what it does not

**Establishes:**

1. The 3d campaign is complete at the level of the delivered runs: 68 calculations, with a
   documented convergence landscape.
2. The 3d metals are much harder to converge than the s-block metals, especially in qHP. Fe,
   Mn and V have no usable network result; Ni, Cu, Sc and Ti have qTP2 only.
3. For the metals that do converge, the 3d metals are metastable against bulk metal
   (+0.84 to +4.57 eV), unlike the heavy s-block metals.
4. Cr and Co show real qHP polymerisation stabilisation in converged calculations
   (-1.05 and -0.45 eV per two cages).
5. Cs qHP completes the s-block series: qHP is its best host (-0.65 eV per Cs, -0.27 eV
   polymerisation effect).
6. The isolated 3d spin-state ordering and the change from cage-wall binding (early 3d) to
   centred (Co, Cu, Zn) are documented.

**Does not establish:**

1. **A complete 3d network comparison.** Fe, Mn and V have no usable network data; Ni, Cu,
   Sc and Ti lack qHP. The 3d row of the comparison table is incomplete.
2. **Quantitative 3d binding energies.** The bulk references contain D3 and carry 2-13 kB
   stress; the uncertainty is roughly 0.3-0.5 eV per metal.
3. **The +U / hybrid spin-state ordering.** All calculations are plain PBE. The relative
   energies of the 3d spin states, and possibly which state is the ground state, can change
   with +U or a hybrid functional.
4. **Endohedral versus exohedral preference.** No exohedral competitor has been computed.
5. **Finite-temperature survival.** All calculations are 0 K relaxations.
6. **The qHP model.** The reference qHP structure is the older ring-opened model; its role in
   the Cr/Co stabilisation should be re-checked with a defect-free model.
7. **The origin of the SCF failures.** The failed runs are reported as failed; they do not
   prove that the corresponding endohedral structures are unstable.

---

## 6. Caveats

1. **PBE, no +U.** This is the largest caveat for the 3d metals. The spin-state ordering and
   the magnetic moments are PBE values.
2. **Convergence bias.** The usable subset is not a random sample: it is the subset that
   happened to converge. Fe, Mn and V networks are missing because of SCF failures, not
   because they were computed and found unfavourable.
3. **Bulk references.** D3(BJ) contracts the metal lattices by 1-4 percent and several cells
   carry 2-13 kB stress. Binding energies are conservative (the true stability against bulk
   would be slightly better), but the numerical values are uncertain by 0.3-0.5 eV.
4. **No free-atom reference.** The binding energies cannot be used to rank the intrinsic cage
   affinity across metals.
5. **0 K only.** No AIMD, no entropy, no vibrational free energy.
6. **qHP reference model.** The ring-opened reference may bias the polymerisation energies.
7. **SCF-history runs.** Co qHP, Co qTP2 (low), Ni qTP2, Sc qTP2, Ti qTP2 (low) and Co
   isolated have at least one SCF-at-NELM step; they are usable because the final step
   converged, but they should be re-run with tighter settings before publication.
8. **Cs isolated/bulk/qTP2 values are from round 3a**, not from this round.

---

## 7. Next steps

1. **Fix the 3d SCF strategy and re-run the missing networks.** Suggested settings:
   ALGO = All, AMIX = 0.1-0.2, BMIX = 0.0001-0.01, larger NELM (400-500), and a smaller
   SIGMA or fixed occupations for the isolated states. For Fe, Mn, V, Ni qHP, Cu qHP, Sc qHP
   and Ti qHP this is the critical path.
2. **Add PBE+U for the 3d metals**, at least as a single-point check on the lowest spin states,
   and re-check the isolated spin-state ordering. The U values should be stated explicitly.
3. **Recompute the bulk references without D3** and with a tighter cell relaxation, and add
   free-atom references.
4. **Add the exohedral competitors** at the same composition for the metals with usable
   network data (Cr, Co, Zn, Cs, and qTP2-only Sc/Ti/Cu/Ni). This remains the decisive
   comparison.
5. **AIMD at 800-1000 K** for the leading systems (Cr@qHP, Co@qHP, Cs@qHP, Zn@qHP) with the
   pristine network as the baseline.
6. **Re-check the qHP reference model** before the Cr/Co qHP stabilisation is used
   quantitatively.
7. Only after these steps should the 3d results be combined with the s-block ranking into a
   single candidate table.

---

## 8. Data and reproduction

Repository folder:

    round3b_2026-12-04/
        README.md
        report/round3b_2026-12-04_results.md    this document
        data/round3b_cases.csv / .json          per-case results and status
        data/round3b_per_metal.csv / .json      per-metal summary
        data/round3b_per_metal.md               Appendix A, generated
        data/round3b_cases.md                   Appendix B, generated
        data/round3b_status_matrix.md           Appendix C, generated
        figures/fig1..fig4                      convergence, binding, polymerisation, spins
        calculations/<M>/<case>/                INCAR, POSCAR, KPOINTS, OSZICAR, CONTCAR,
                                                vasp.log, Slurm files (no OUTCAR)
        audit/                                  original provenance note and file inventory,
                                                POTCAR dataset titles (no POTCAR content)
        docs/README_package.txt                 original round-3b provenance note
        scripts/analyze_round3b.py              re-derives the data files
        scripts/make_round3b_tables.py          re-renders the tables
        scripts/make_round3b_figures.py         re-draws the figures

**Raw OUTCARs are not stored in the repository.** The eight previous rounds already bring the
repository to about 120 MB, and this round's OUTCARs would add about 100 MB compressed.
Instead, the complete raw tree (all inputs, OUTCARs, CONTCARs, OSZICARs and logs, with POTCAR
excluded) is provided as a GitHub Release asset:

    round3b_3d_plus_Cs_qHP_no_POTCAR.tar.gz

The asset is available at:
https://github.com/andy-lane-z/c60-endohedral-metal-screening/releases/tag/round3b-2026-12-04

Download and extract it next to the repository, then run:

    cd round3b_2026-12-04
    python scripts/analyze_round3b.py ../round3b_3d_plus_Cs_qHP
    python scripts/make_round3b_tables.py
    python scripts/make_round3b_figures.py

The analysis script imports the shared parsers from
../pilot_2026-11-18/scripts/analyze_pilot.py and the reference energies from
../pilot_2026-11-18/data/pilot_summary.json.

OUTCAR files are full and unmodified; POTCAR, WAVECAR, CHGCAR and vasprun.xml are excluded.

---

## Appendix A - per-metal summary

Generated from data/round3b_per_metal.csv. Binding energies are per metal and relative to
bulk metal; positive = metastable against bulk metal plus the empty host. For Cs, "3a" marks
values taken from round 3a (the isolated and qTP2 runs are not part of this bundle).

| Metal | bulk E/atom (eV) | iso usable/total | best iso state | binding iso (eV) | qHP usable/total | binding qHP (eV) | qTP2 usable/total | binding qTP2 (eV) | poly qHP (eV) | poly qTP2 (eV) |
|---|---|---|---|---|---|---|---|---|---|---|
| Cs | -0.9437 | 3a | doublet (1) [3a] | -0.513 | 1/1 | -0.648 | 3a | -0.508 | -0.270 | 0.006 |
| Sc | -6.6471 | 2/2 | doublet (1) | 0.835 | 0/1 | n/a | 1/1 | 1.139 | n/a | 0.304 |
| Ti | -8.4556 | 3/3 | singlet (0) | 2.215 | 0/2 | n/a | 2/2 | 2.703 | n/a | 0.488 |
| V | -9.6878 | 3/3 | doublet (1) | 3.230 | 0/2 | n/a | 0/2 | n/a | n/a | n/a |
| Cr | -10.0022 | 2/3 | singlet (0) | 4.096 | 2/2 | 3.570 | 2/2 | 3.605 | -1.052 | -0.491 |
| Mn | -9.3134 | 2/3 | 5 unpaired | 3.774 | 0/2 | n/a | 0/2 | n/a | n/a | n/a |
| Fe | -8.6063 | 2/3 | 2 unpaired | 4.141 | 0/2 | n/a | 0/2 | n/a | n/a | n/a |
| Co | -7.4607 | 1/2 | 3 unpaired | 4.566 | 2/2 | 4.341 | 2/2 | 4.397 | -0.450 | -0.169 |
| Ni | -5.9408 | 0/2 | n/a | n/a | 0/2 | n/a | 1/2 | 4.539 | n/a | n/a |
| Cu | -4.3189 | 1/1 | doublet (1) | 3.395 | 0/1 | n/a | 1/1 | 3.308 | n/a | -0.087 |
| Zn | -1.5227 | 1/1 | singlet (0) | 0.923 | 1/1 | 0.888 | 1/1 | 0.868 | -0.072 | -0.055 |

---

## Appendix B - per-case table

Generated from data/round3b_cases.csv. "Status" is the usability classification described
in Section 2. An x or a "n/a" in the energy columns means no usable final state.

| Case | Status | E(sigma->0) (eV) | Fmax (eV/A) | mag (uB) | N_ion | SCF@NELM | n_CC | stress XX/YY (kB) | metal disp (A) | M-C min (A) |
|---|---|---|---|---|---|---|---|---|---|---|
| Co/0_REF_Co_bulk_metal | reference | -14.92141 | 0.000 | 3.16 | 5 | 0 | - | -2.05 / -2.05 | n/a | n/a |
| Co/1_isolated_C60_Co_inside_1unpaired | ZBRENT line-search failure | -538.57887 | 0.109 | 1.00 | 59 | 1 | 90 | 0.18 / -0.26 | 0.013 | 3.533 |
| Co/1_isolated_C60_Co_inside_3unpaired | usable (SCF history) | -539.04508 | 0.020 | 3.00 | 80 | 1 | 90 | -0.03 / -0.03 | 0.028 | 3.528 |
| Co/2_qHP_Co_inside_cage_high_spin | usable (SCF history) | -1078.66628 | 0.017 | 6.04 | 49 | 1 | 188 | 0.10 / 0.17 | 0.023 / 0.022 | 3.481 / 3.478 |
| Co/2_qHP_Co_inside_cage_low_spin | usable (SCF history) | -1078.67351 | 0.019 | -0.00 | 51 | 1 | 188 | -0.08 / -0.04 | 0.024 / 0.029 | 3.481 / 3.478 |
| Co/2_qTP2_Co_inside_cage_high_spin | usable | -539.81499 | 0.016 | -3.07 | 49 | 0 | 94 | -0.06 / 0.01 | 0.018 | 3.515 |
| Co/2_qTP2_Co_inside_cage_low_spin | usable (SCF history) | -539.36231 | 0.018 | 1.24 | 46 | 2 | 94 | -0.07 / -0.01 | 0.009 | 3.523 |
| Cr/0_REF_Cr_bulk_metal | reference | -20.00442 | 0.000 | 0.00 | 4 | 0 | - | -3.74 / -3.74 | n/a | n/a |
| Cr/1_isolated_C60_Cr_inside_0unpaired | usable | -542.05685 | 0.016 | -0.00 | 50 | 0 | 90 | -0.07 / -0.09 | 1.933 | 2.023 |
| Cr/1_isolated_C60_Cr_inside_2unpaired | usable | -541.82514 | 0.015 | 2.00 | 44 | 0 | 90 | -0.05 / -0.06 | 1.844 | 2.064 |
| Cr/1_isolated_C60_Cr_inside_6unpaired | ZBRENT line-search failure | -542.34709 | 0.042 | 6.00 | 100 | 0 | 90 | -0.15 / -0.18 | 0.026 | 3.527 |
| Cr/2_qHP_Cr_inside_cage_high_spin | usable | -1085.29861 | 0.019 | 11.28 | 61 | 0 | 188 | -0.00 / -0.00 | 0.023 / 0.019 | 3.483 / 3.485 |
| Cr/2_qHP_Cr_inside_cage_low_spin | usable | -1085.29857 | 0.018 | 11.28 | 56 | 0 | 188 | 0.01 / 0.03 | 0.023 / 0.022 | 3.482 / 3.482 |
| Cr/2_qTP2_Cr_inside_cage_high_spin | usable | -543.14889 | 0.019 | 5.96 | 47 | 0 | 94 | -0.00 / -0.03 | 0.015 | 3.515 |
| Cr/2_qTP2_Cr_inside_cage_low_spin | usable | -543.14892 | 0.015 | 5.96 | 53 | 0 | 94 | -0.02 / -0.05 | 0.011 | 3.520 |
| Cs/2_qHP_Cs_inside_cage | usable | -1075.61763 | 0.018 | 0.00 | 40 | 0 | 188 | 0.02 / -0.01 | 0.009 / 0.013 | 3.488 / 3.491 |
| Cu/0_REF_Cu_bulk_metal | reference | -4.31890 | 0.000 | n/a | 5 | 0 | - | 13.49 / 13.49 | n/a | n/a |
| Cu/1_isolated_C60_Cu_inside | usable | -537.07462 | 0.020 | 1.00 | 43 | 0 | 90 | -0.02 / -0.06 | 0.021 | 3.533 |
| Cu/2_qHP_Cu_inside_cage | abnormal termination (no normal end) | -1058.15988 | 0.664 | 2.00 | 31 | 0 | 188 | 1.46 / 0.73 | 0.223 / 0.226 | 3.367 / 3.368 |
| Cu/2_qTP2_Cu_inside_cage | usable | -537.76260 | 0.020 | 1.00 | 43 | 0 | 94 | -0.01 / -0.01 | 0.019 | 3.507 |
| Fe/0_REF_Fe_bulk_metal | reference | -8.60629 | 0.000 | 2.15 | 3 | 0 | - | -2.23 / -2.23 | n/a | n/a |
| Fe/1_isolated_C60_Fe_inside_0unpaired | usable (SCF history) | -540.18995 | 0.015 | -0.00 | 48 | 1 | 90 | -0.05 / -0.06 | 1.913 | 2.009 |
| Fe/1_isolated_C60_Fe_inside_2unpaired | usable | -540.61511 | 0.017 | 2.00 | 47 | 0 | 90 | -0.04 / -0.06 | 1.862 | 2.042 |
| Fe/1_isolated_C60_Fe_inside_4unpaired | ZBRENT line-search failure | -540.22242 | 0.035 | 4.00 | 128 | 0 | 90 | 0.13 / 0.13 | 0.053 | 3.504 |
| Fe/2_qHP_Fe_inside_cage_high_spin | abnormal termination (no normal end) | -1059.13251 | 5.066 | 7.08 | 1 | 1 | 188 | 0.31 / 2.31 | 0.803 / 0.794 | 2.805 / 2.793 |
| Fe/2_qHP_Fe_inside_cage_low_spin | abnormal termination (no normal end) | -1060.48464 | 3.783 | 1.52 | 1 | 1 | 188 | 13.27 / 11.88 | 0.798 / 0.797 | 2.799 / 2.801 |
| Fe/2_qTP2_Fe_inside_cage_high_spin | ZBRENT line-search failure | -541.01487 | 0.044 | 4.24 | 72 | 0 | 94 | 0.16 / 0.19 | 0.045 | 3.484 |
| Fe/2_qTP2_Fe_inside_cage_low_spin | abnormal termination (no normal end) | -531.47786 | 7.626 | -0.49 | 2 | 1 | 94 | -7.35 / -7.83 | 0.753 | 2.797 |
| Mn/0_REF_Mn_bulk_metal | reference | -18.62682 | 0.000 | 0.00 | 7 | 0 | - | 4.28 / 4.28 | n/a | n/a |
| Mn/1_isolated_C60_Mn_inside_1unpaired | incomplete (no usable final state) | -532.06297 | n/a | n/a | 0 | 0 | - | n/a / n/a | n/a | n/a |
| Mn/1_isolated_C60_Mn_inside_5unpaired | usable | -541.68974 | 0.019 | 5.00 | 79 | 0 | 90 | -0.05 / -0.08 | 1.061 | 2.508 |
| Mn/1_isolated_C60_Mn_inside_7unpaired | usable | -541.60323 | 0.019 | 7.00 | 24 | 0 | 90 | -0.03 / -0.09 | 1.019 | 2.647 |
| Mn/2_qHP_Mn_inside_cage_high_spin | abnormal termination (no normal end) | -1069.03286 | 0.031 | 10.41 | 72 | 0 | 188 | 0.01 / 0.06 | 0.052 / 0.058 | 3.457 / 3.439 |
| Mn/2_qHP_Mn_inside_cage_low_spin | incomplete (no usable final state) | -1060.60766 | n/a | n/a | 0 | 0 | - | n/a / n/a | n/a | n/a |
| Mn/2_qTP2_Mn_inside_cage_high_spin | abnormal termination (no normal end) | -536.23662 | 0.548 | 5.62 | 19 | 0 | 94 | 1.68 / 0.64 | 0.532 | 3.028 |
| Mn/2_qTP2_Mn_inside_cage_low_spin | abnormal termination (no normal end) | -529.70361 | 4.405 | 0.54 | 1 | 0 | 94 | 16.47 / 10.66 | 0.798 | 2.695 |
| Ni/0_REF_Ni_bulk_metal | reference | -5.94084 | 0.000 | 0.61 | 3 | 0 | - | 3.01 / 3.01 | n/a | n/a |
| Ni/1_isolated_C60_Ni_inside_0unpaired | abnormal termination (no normal end) | -529.27866 | 3.486 | -0.00 | 1 | 0 | 90 | 0.19 / 1.35 | 1.000 | 2.641 |
| Ni/1_isolated_C60_Ni_inside_2unpaired | abnormal termination (no normal end) | -531.53479 | 0.491 | 2.00 | 13 | 1 | 90 | 0.57 / 0.85 | 0.664 | 2.950 |
| Ni/2_qHP_Ni_inside_cage_high_spin | abnormal termination (no normal end) | -1059.10461 | 10.065 | 2.36 | 2 | 2 | 188 | -44.42 / -48.20 | 0.777 / 0.761 | 2.822 / 2.850 |
| Ni/2_qHP_Ni_inside_cage_low_spin | abnormal termination (no normal end) | -1058.85185 | 1.479 | -0.03 | 3 | 2 | 188 | 1.04 / 3.14 | 0.791 / 0.791 | 2.827 / 2.788 |
| Ni/2_qTP2_Ni_inside_cage_high_spin | abnormal termination (no normal end) | -524.92768 | 0.233 | 0.00 | 43 | 0 | 94 | 2.01 / 1.98 | 0.008 | 3.522 |
| Ni/2_qTP2_Ni_inside_cage_low_spin | usable (SCF history) | -538.15379 | 0.017 | -0.00 | 97 | 2 | 94 | 0.45 / 0.43 | 0.026 | 3.499 |
| Sc/0_REF_Sc_bulk_metal | reference | -13.29421 | 0.000 | n/a | 5 | 0 | - | 0.53 / 0.53 | n/a | n/a |
| Sc/1_isolated_C60_Sc_inside_1unpaired | usable | -541.96225 | 0.016 | 1.00 | 50 | 0 | 90 | -0.07 / -0.05 | 1.613 | 2.182 |
| Sc/1_isolated_C60_Sc_inside_3unpaired | usable | -541.68221 | 0.019 | 3.00 | 34 | 0 | 90 | -0.05 / -0.06 | 1.595 | 2.259 |
| Sc/2_qHP_Sc_inside_cage | abnormal termination (no normal end) | -1059.83198 | 5.448 | 1.85 | 1 | 1 | 188 | 17.10 / 22.66 | 0.797 / 0.803 | 2.793 / 2.753 |
| Sc/2_qTP2_Sc_inside_cage | usable (SCF history) | -542.25985 | 0.013 | 0.00 | 48 | 1 | 94 | -0.06 / 0.00 | 1.596 | 2.152 |
| Ti/0_REF_Ti_bulk_metal | reference | -16.91113 | 0.000 | n/a | 3 | 0 | - | -0.86 / -0.86 | n/a | n/a |
| Ti/1_isolated_C60_Ti_inside_0unpaired | usable | -542.39131 | 0.017 | -0.00 | 38 | 0 | 90 | -0.05 / -0.06 | 1.807 | 2.120 |
| Ti/1_isolated_C60_Ti_inside_2unpaired | usable | -542.26341 | 0.013 | 2.00 | 51 | 0 | 90 | -0.07 / -0.06 | 1.762 | 2.089 |
| Ti/1_isolated_C60_Ti_inside_4unpaired | usable | -541.55905 | 0.019 | 4.00 | 36 | 0 | 90 | -0.04 / -0.06 | 1.699 | 2.169 |
| Ti/2_qHP_Ti_inside_cage_high_spin | abnormal termination (no normal end) | -1066.38706 | 1.919 | 4.03 | 9 | 0 | 188 | 1.30 / -0.28 | 1.004 / 1.004 | 2.563 / 2.583 |
| Ti/2_qHP_Ti_inside_cage_low_spin | incomplete (no usable final state) | -1061.04826 | n/a | n/a | 0 | 0 | - | n/a / n/a | n/a | n/a |
| Ti/2_qTP2_Ti_inside_cage_high_spin | usable | -542.50408 | 0.014 | 2.00 | 49 | 0 | 94 | -0.04 / -0.01 | 1.712 | 2.059 |
| Ti/2_qTP2_Ti_inside_cage_low_spin | usable (SCF history) | -542.50451 | 0.019 | 2.00 | 48 | 1 | 94 | -0.05 / 0.03 | 1.713 | 2.059 |
| V/0_REF_V_bulk_metal | reference | -9.68783 | 0.000 | n/a | 3 | 0 | - | -3.06 / -3.06 | n/a | n/a |
| V/1_isolated_C60_V_inside_1unpaired | usable | -542.60794 | 0.018 | 1.00 | 36 | 0 | 90 | -0.04 / -0.06 | 1.880 | 2.065 |
| V/1_isolated_C60_V_inside_3unpaired | usable | -541.94878 | 0.016 | 3.00 | 60 | 0 | 90 | -0.05 / -0.07 | 1.785 | 2.009 |
| V/1_isolated_C60_V_inside_5unpaired | usable | -541.21229 | 0.019 | 5.00 | 40 | 0 | 90 | -0.08 / -0.06 | 1.623 | 2.142 |
| V/2_qHP_V_inside_cage_high_spin | abnormal termination (no normal end) | -1061.42857 | 4.416 | 7.78 | 1 | 0 | 188 | 13.89 / 19.27 | 0.799 / 0.799 | 2.807 / 2.805 |
| V/2_qHP_V_inside_cage_low_spin | incomplete (no usable final state) | -1059.89469 | n/a | n/a | 0 | 0 | - | n/a / n/a | n/a | n/a |
| V/2_qTP2_V_inside_cage_high_spin | abnormal termination (no normal end) | -533.83867 | 1.617 | 4.71 | 25 | 0 | 94 | 9.25 / 8.23 | 0.079 | 3.423 |
| V/2_qTP2_V_inside_cage_low_spin | abnormal termination (no normal end) | -533.81801 | 1.455 | 4.69 | 26 | 0 | 94 | 11.24 / 5.93 | 0.195 | 3.303 |
| Zn/0_REF_Zn_bulk_metal | reference | -3.04539 | 0.000 | n/a | 8 | 0 | - | 1.15 / 1.15 | n/a | n/a |
| Zn/1_isolated_C60_Zn_inside | usable | -536.74947 | 0.017 | 0.00 | 44 | 0 | 90 | -0.06 / -0.06 | 0.010 | 3.546 |
| Zn/2_qHP_Zn_inside_cage | usable | -1073.70356 | 0.015 | 0.00 | 42 | 0 | 188 | -0.05 / -0.03 | 0.011 / 0.011 | 3.492 / 3.491 |
| Zn/2_qTP2_Zn_inside_cage | usable | -537.40594 | 0.018 | 0.00 | 40 | 0 | 94 | -0.03 / -0.06 | 0.012 | 3.514 |

---

## Appendix C - usability matrix

| Metal | isolated usable/total | qHP usable/total | qTP2 usable/total |
|---|---|---|---|
| Sc | 2/2 | 0/1 | 1/1 |
| Ti | 3/3 | 0/2 | 2/2 |
| V | 3/3 | 0/2 | 0/2 |
| Cr | 2/3 | 2/2 | 2/2 |
| Mn | 2/3 | 0/2 | 0/2 |
| Fe | 2/3 | 0/2 | 0/2 |
| Co | 1/2 | 2/2 | 2/2 |
| Ni | 0/2 | 0/2 | 1/2 |
| Cu | 1/1 | 0/1 | 1/1 |
| Zn | 1/1 | 1/1 | 1/1 |

---

## Appendix D - definitions

- **Usable run:** normal termination, final SCF converged (final electronic step below NELM),
  final maximum force below 0.02 eV/A, cage check passed, and (for networks) in-plane stress
  below 2 kB. "Usable (SCF history)" means at least one earlier ionic step reached NELM.
- **Binding energy:** for the isolated cage, E(M@C60) - E(C60) - E(bulk metal per atom); for a
  network, [E(host + n M) - E(host) - n E(bulk metal per atom)] / n, with n = 2 for qHP and
  n = 1 for qTP2. Positive = metastable against bulk metal plus empty host.
- **Change in polymerisation energy:** for qHP, [E(qHP + 2 M) - 2 E(M@C60)] - [E(qHP) - 2 E(C60)];
  for qTP2 the same expression with one metal. Negative = the metal stabilises the network.
- **Metal displacement:** distance from the metal to the centroid of the 60 carbons of its
  cage, using periodic images.
- **Bond count and coordination:** minimum-image C-C distances with a 1.80 A cutoff.
