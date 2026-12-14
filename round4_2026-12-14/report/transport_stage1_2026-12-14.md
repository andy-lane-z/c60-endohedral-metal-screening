# Round 4b results, 2026-12-14: transport stage 1

**Electronic structure, dense DOS, metal-site Hessian and HSE gap for Ba/Ca/Cs/Na/Sr in qHP and pristine qHP/qTP2**

Version 1.0 — 14 December 2026

Related material: the 4d isolated report from the same delivery in
[4d_isolated_2026-12-14.md](4d_isolated_2026-12-14.md); the s-block and 3d reports in
../round3a_2026-11-23/ and ../round3b_2026-12-04/.

---

## 0. Summary

This part of the 2026-12-14 delivery is the first transport-related stage: for five
alkali/alkaline-earth-doped qHP networks (Ba, Ca, Cs, Na, Sr) and the two pristine networks
(qHP, qTP2), the delivery contains

- 1_scf: PBE self-consistent calculation (static, ISPIN = 1, Bader-ready charge density);
- 2_bands: PBE bands along a k-path (NBANDS = 336 for qHP, 208 for qTP2);
- 3_dense_dos_boltztrap: dense-k PBE DOS (ISMEAR = -5, NEDOS = 4001) for Boltzmann transport;
- 4_metal_hessian (doped qHP only): partial Hessian of the two metal atoms (IBRION = 5,
  cage frozen, 6 displacements);
- 5_hse_gap_optional (pristine only): HSE06 gap check.

**Key results:**

1. **The pristine networks are semiconductors at the PBE level:** qHP has a direct gap of
   0.898 eV, qTP2 an indirect gap of 0.964 eV (direct 1.130 eV). The qTP2 HSE gap is
   1.523 eV (direct 1.668 eV); the qHP HSE run failed because the D3-HSE parameters were
   missing from its INCAR (Section 4).
2. **Doping closes the gap.** Ba and Sr qHP become zero-gap semimetals (gap 0.001 eV,
   N(EF) 4.1 and 4.5 states/eV/cell); Ca qHP is a small-gap semiconductor (0.040 eV,
   N(EF) = 0); Na and Cs qHP are metallic with band overlap (indirect gap -0.068 and
   -0.075 eV) and high N(EF) (35 and 42 states/eV/cell).
3. **The metal sites are locally stable.** All six metal-site Hessian modes are real for
   all five doped qHP systems: Ba 1.23-3.13 THz, Ca 3.48-8.34 THz, Cs 1.66-1.84 THz,
   Na 1.61-2.05 THz, Sr 1.84-4.73 THz. No imaginary mode appears. Ca has by far the
   stiffest metal site; Na and Cs are the softest.
4. **The transport coefficients are not yet available.** The dense DOS was produced for
   Boltztrap, but no Boltztrap run (Seebeck, conductivity, effective mass) is part of this
   delivery. Bader charges were also not delivered (LAECHG was set, AECCAR files are
   absent).

The two pristine networks being semiconductors with ~1 eV PBE gaps is good news for a
thermoelectric or transport study: the doped qHP systems span the full range from
zero-gap semimetal to metal, and the metal rattling modes are at 1.2-8.3 THz.

---

## 1. Systems and steps

| System | 1_scf | 2_bands | 3_dense DOS | 4_metal Hessian | 5_HSE |
|---|---|---|---|---|---|
| Ba_qHP | yes | yes | yes | yes | - |
| Ca_qHP | yes | yes | yes | yes | - |
| Cs_qHP | yes | yes | yes | yes | - |
| Na_qHP | yes | yes | yes | yes | - |
| Sr_qHP | yes | yes | yes | yes | - |
| qHP_pristine | yes | yes | yes | - | failed |
| qTP2_pristine | yes | yes | yes | - | yes |

All runs are static (IBRION = -1, NSW = 0) and non-magnetic (ISPIN = 1), with the same
Hamiltonian as the relaxations (PBE + D3(BJ), ENCUT 520 eV, ISYM = 0, IDIPOL = 3,
DIPOL = 0.5 0.5 0.5, EDIFF = 1E-6). The qHP/qTP2 cells are the relaxed 2D cells (c = 25 A,
in-plane lattice from the relaxations).

Note that the Ba/Ca/Sr qHP runs have NELECT = 500 (10-electron PAW datasets) and the
Na/Cs runs have NELECT = 482/498; the effective donation is 2 electrons per alkaline-earth
and 1 electron per alkali.

---

## 2. Band gaps and densities of states

| System | PBE gap (eV) | direct gap (eV) | VBM-EF (eV) | CBM-EF (eV) | N(EF) dense (states/eV/cell) | N(EF) at band EF | HSE gap (eV) |
|---|---|---|---|---|---|---|---|
| Ba_qHP | 0.001 | 0.001 | 0.003 | 0.004 | 4.10 | 2.26 | n/a |
| Ca_qHP | 0.040 | 0.040 | -0.021 | 0.018 | 0.00 | 0.00 | n/a |
| Cs_qHP | -0.075 | 0.000 | 0.025 | -0.050 | 41.72 | 43.72 | n/a |
| Na_qHP | -0.068 | 0.001 | 0.023 | -0.045 | 35.24 | 33.30 | n/a |
| Sr_qHP | 0.001 | 0.002 | -0.001 | -0.000 | 4.51 | 4.55 | n/a |
| qHP_pristine | 0.898 | 0.898 | -0.148 | 0.750 | 0.57 | 0.00 | n/a |
| qTP2_pristine | 0.964 | 1.130 | -0.166 | 0.798 | 0.00 | 0.00 | 1.523 |

*Table 1. PBE band edges relative to the band-run Fermi level, dense-k DOS at E_F, and the
HSE gap where available. "N(EF) dense" is evaluated at the dense run's own E_F; "N(EF) at
band EF" uses the band-run E_F (relevant for the pristine semiconductors, where the dense
run places E_F at the valence-band edge). For Ba the two E_F values differ by 5 meV and the
DOS is steep, so N(EF) changes from 4.1 to 2.3; for Sr, Na and Cs the two values agree
within 10 percent.*

![Figure 3](../figures/fig3_dos_near_ef.png)

*Figure 3. Dense-k DOS near the band-run Fermi level (vertical dashed line). qHP and qTP2
are clean-gap semiconductors; Ba and Sr qHP are zero-gap semimetals; Ca qHP has a 0.04 eV
gap; Na and Cs qHP are metallic.*

**Pristine networks.** qHP: direct gap 0.898 eV (VBM 0.148 eV below E_F, CBM 0.750 eV above).
qTP2: indirect gap 0.964 eV (direct 1.130 eV; VBM 0.166 eV below E_F, CBM 0.798 eV above).
At the HSE06 level qTP2 opens to 1.523 eV (direct 1.668 eV), an upward shift of +0.56 eV
relative to PBE, as expected for a hybrid functional. The qHP HSE check failed before
producing eigenvalues (Section 4), so its HSE gap is still missing.

**Doped qHP.** Adding two alkaline-earth atoms per cell (4 electrons, 2 per cage) moves the
Fermi level up into the conduction band: Ba and Sr leave a 1 meV overlap (N(EF) about
4 states/eV/cell), Ca leaves a 0.040 eV gap (N(EF) = 0). Adding two alkali atoms per cell
(2 electrons, 1 per cage) gives a clear band overlap (indirect gap -0.07 eV) and a high
N(EF) (35-42 states/eV/cell), i.e. a metal. In the rigid-band picture the 1-electron doping
fills only part of the conduction band, while the 2-electron doping fills more of it and
lands close to a band edge; the different relaxations of the doped cells shift the bands
enough to produce the Ba/Sr/Ca differences.

The DOS of Ba and Sr qHP at E_F is steep; a shift of the Fermi level by 5 meV changes
N(EF) by a factor of about two (4.1 versus 2.3 for Ba). This must be kept in mind when
comparing with transport coefficients.

---

## 3. Metal-site Hessian

| System | mode 1 | mode 2 | mode 3 | mode 4 | mode 5 | mode 6 |
|---|---|---|---|---|---|---|
| Ba_qHP | 1.23 | 1.25 | 1.68 | 1.69 | 3.13 | 3.13 |
| Ca_qHP | 3.48 | 3.54 | 3.66 | 3.67 | 8.33 | 8.34 |
| Cs_qHP | 1.66 | 1.66 | 1.80 | 1.81 | 1.83 | 1.84 |
| Na_qHP | 1.61 | 1.62 | 2.00 | 2.01 | 2.02 | 2.05 |
| Sr_qHP | 1.84 | 1.87 | 2.26 | 2.27 | 4.72 | 4.73 |

*Table 2. Six vibrational modes of the two metal atoms in qHP (partial Hessian, cage
frozen, IBRION = 5, NFREE = 2, POTIM = 0.02 A), in THz. All modes are real.*

![Figure 4](../figures/fig4_metal_hessian.png)

*Figure 4. Metal-site vibrational frequencies for the five doped qHP systems.*

Every mode is real, so none of the five doped qHP systems shows a local instability of the
metal site within this partial-Hessian calculation. The frequency scale follows the
metal-cage interaction: Ca (3.48-8.34 THz) is the stiffest, followed by Sr (1.84-4.73),
Ba (1.23-3.13), Na (1.61-2.05) and Cs (1.66-1.84). This is consistent with the round-3a
geometry: Ca, Sr and Ba were off-centre and bound to the cage wall (M-C 2.4-2.9 A), while
Na and Cs were nearly centred with M-C about 3.5 A.

Two caveats: (i) the cage is frozen, so these are upper bounds to the fully relaxed
rattling frequencies and do not include coupling to the cage modes; (ii) only the metal
degrees of freedom are included, so this is not a full phonon calculation and cannot
exclude instabilities of the carbon framework. The frequencies are nevertheless a useful
measure of the local stiffness of the metal site and of the temperature scale at which the
metal can move inside the cage.

---

## 4. The failed qHP HSE run

The qHP_pristine 5_hse_gap_optional job stopped immediately with

    Unsupported xc functional, please specify VDW_A1, VDW_A2, and VDW_S8 in the INCAR file.

The qTP2 HSE INCAR contains the D3-HSE parameters (VDW_A1 = 0.383, VDW_A2 = 5.685,
VDW_S8 = 2.310) and AEXX = 0.25; the qHP HSE INCAR contains none of them. This is a
missing-input problem, not a physical failure. The fix is to add the same four tags to the
qHP HSE INCAR and rerun; the qTP2 run took 10 k-points and about 20 CGA iterations.

---

## 5. What this stage establishes, and what it does not

**Establishes:**

1. PBE band gaps of the two pristine networks (0.898 eV direct for qHP, 0.964 eV indirect
   for qTP2) and a first HSE06 value for qTP2 (1.523 eV).
2. The electronic character of the five doped qHP systems: zero-gap semimetal (Ba, Sr),
   small-gap semiconductor (Ca), metal (Na, Cs), with dense-k N(EF).
3. A locally stable metal site for all five doped qHP systems (all six partial-Hessian
   modes real; 1.2-8.3 THz).
4. A reproducible input stage for Boltztrap transport (dense DOS, NEDOS = 4001).

**Does not establish:**

1. **Transport coefficients.** No Boltztrap run is included; Seebeck, electrical
   conductivity, effective masses and the power factor are not yet available.
2. **Bader charges.** LAECHG was set but AECCAR files are not in the delivery; the charge
   transfer is not quantified.
3. **HSE gap of qHP** (the run failed; fix Section 4).
4. **HSE gaps of the doped systems** (only qTP2 pristine was run).
5. **Full phonons or anharmonicity.** The metal Hessian is a partial, frozen-cage
   calculation.
6. **Temperature dependence.** Everything is at 0 K; no electron-phonon or anharmonic
   renormalisation.
7. **Spin-orbit coupling.** All runs are scalar-relativistic, non-magnetic.

---

## 6. Caveats

1. **PBE gaps are underestimated**; the HSE shift is +0.56 eV for qTP2, so the qHP HSE gap
   should be around 1.4-1.5 eV if the same shift applies.
2. **E_F placement in the pristine dense runs.** The ISMEAR = -5 dense run puts E_F at the
   VBM; the band-run E_F (used in Table 1 and Figure 3) is inside the gap. N(EF) for the
   pristine systems is zero in the gap.
3. **Non-magnetic (ISPIN = 1).** The transport runs assume the closed-shell non-magnetic
   state; this is consistent with the relaxed networks but ignores the small spin
   preference seen for isolated Ba/Sr.
4. **No SOC**, no +U (not relevant for the s-block dopants).
5. **10 k-points for the qTP2 HSE gap**; the HSE value is a checkpoint, not a converged
   band-structure result.
6. **D3(BJ) is part of the Hamiltonian** in all stages, as in the relaxations, so the gaps
   are for the D3-corrected PBE functional.

---

## 7. Next steps

1. **Fix the qHP HSE INCAR** (add VDW_A1/A2/S8 and AEXX) and rerun; optionally run HSE for
   the doped qHP systems.
2. **Run Boltztrap on the dense DOS** (qHP_pristine, Ba/Ca/Sr/Na/Cs qHP, qTP2_pristine) and
   extract Seebeck, conductivity and power factor versus chemical potential and temperature.
3. **Add Bader charges** (rerun 1_scf with LAECHG and keep AECCAR0/2) to quantify charge
   transfer.
4. **Test the sensitivity to the Fermi level** for Ba/Sr (5 meV shifts N(EF) by a factor of
   two) with a finer k-mesh or a small smearing.
5. **Full phonons** (at least for qHP_pristine and Ca_qHP) to check the carbon framework and
   the metal rattling beyond the frozen-cage approximation.
6. **Relate the gaps and N(EF) to the candidate ranking** once the 4d networks and the
   exohedral competitors are available.

---

## 8. Data and reproduction

    round4_2026-12-14/
        calculations/transport_stage1/<system>/<step>/   INCAR, POSCAR, CONTCAR, KPOINTS,
                                                        OSZICAR, EIGENVAL.gz, OUTCAR.gz,
                                                        DYNMAT, vasp.log, Slurm files
        data/transport_stage1.csv / .json                per-system summary
        data/transport_dos_near_ef.csv                   total DOS within +/-1.5 eV of E_F
        data/transport_hessian.csv                       six metal modes per system
        data/transport_stage1.md                         Table 1, generated
        data/transport_hessian.md                        Table 2, generated
        scripts/analyze_transport_stage1.py              re-derives the data files
        scripts/make_round4_tables.py                    re-renders the tables
        scripts/make_round4_figures.py                   re-draws the figures

Reproduce with:

    cd round4_2026-12-14
    python scripts/analyze_transport_stage1.py
    python scripts/make_round4_tables.py
    python scripts/make_round4_figures.py

The script reads OUTCAR/EIGENVAL/DYNMAT from the repository and, if available, the DOSCAR
files from the extracted delivery (pass the transport_stage1_inputs path as the first
argument). If the DOSCAR files are absent, the saved DOS curve in data/ is used.

The large DOSCAR (0.5 GB), PROCAR (5.2 GB) and vasprun.xml (6.6 GB) files are not mirrored
in the repository or in the release asset; they remain in the extracted delivery archive.
POTCAR, WAVECAR and CHGCAR are not included.

---

## Appendix A - system table

| System | PBE gap (eV) | direct gap (eV) | VBM-EF (eV) | CBM-EF (eV) | N(EF) dense (states/eV/cell) | N(EF) at band EF | HSE gap (eV) |
|---|---|---|---|---|---|---|---|
| Ba_qHP | 0.001 | 0.001 | 0.003 | 0.004 | 4.10 | 2.26 | n/a |
| Ca_qHP | 0.040 | 0.040 | -0.021 | 0.018 | 0.00 | 0.00 | n/a |
| Cs_qHP | -0.075 | 0.000 | 0.025 | -0.050 | 41.72 | 43.72 | n/a |
| Na_qHP | -0.068 | 0.001 | 0.023 | -0.045 | 35.24 | 33.30 | n/a |
| Sr_qHP | 0.001 | 0.002 | -0.001 | -0.000 | 4.51 | 4.55 | n/a |
| qHP_pristine | 0.898 | 0.898 | -0.148 | 0.750 | 0.57 | 0.00 | n/a |
| qTP2_pristine | 0.964 | 1.130 | -0.166 | 0.798 | 0.00 | 0.00 | 1.523 |

---

## Appendix B - Hessian table

| System | mode 1 | mode 2 | mode 3 | mode 4 | mode 5 | mode 6 |
|---|---|---|---|---|---|---|
| Ba_qHP | 1.23 | 1.25 | 1.68 | 1.69 | 3.13 | 3.13 |
| Ca_qHP | 3.48 | 3.54 | 3.66 | 3.67 | 8.33 | 8.34 |
| Cs_qHP | 1.66 | 1.66 | 1.80 | 1.81 | 1.83 | 1.84 |
| Na_qHP | 1.61 | 1.62 | 2.00 | 2.01 | 2.02 | 2.05 |
| Sr_qHP | 1.84 | 1.87 | 2.26 | 2.27 | 4.72 | 4.73 |

---

## Appendix C - definitions

- **PBE gap:** CBM - VBM from the 2_bands EIGENVAL along the k-path. Positive = gap;
  negative = band overlap (metal). "direct" is the minimum direct separation at the same
  k-point.
- **N(EF):** total DOS at the Fermi level, states/eV/cell, from the dense-k DOSCAR.
- **Metal Hessian:** force-constant matrix of the two metal atoms (6 degrees of freedom)
  from the IBRION = 5 finite differences with the cage frozen; frequencies in THz via
  f = 15.633 sqrt(lambda/m).
- **HSE gap:** PBE0-like HSE06 (HFSCREEN = 0.2, AEXX = 0.25) gap from the 10-k-point SCF
  EIGENVAL.
