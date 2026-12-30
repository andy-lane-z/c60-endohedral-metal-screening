# Round 11 delivery: provenance

Delivery: C60_completed_35_41_20261230_103622.zip, sha256
3f2cadc8ffff0b5e427bc8df5116fae7c19ab9f6252b0d65f24cc3b72c024cf1.
Contents: 35_Na_qTP2_100pct.tar.gz, 41_Sc_qHP_100pct.tar.gz,
cage_weights__35_Na_qTP2_100pct__3_dense.csv, cage_weights__41_Sc_qHP_100pct__3_dense.csv,
00_第二批结果说明.txt.

Copied to calculations/round11_2026-12-30/calculations/{35_Na_qTP2_100pct,41_Sc_qHP_100pct}
and calculations/cage_weights/; no POTCAR; OUTCAR/EIGENVAL >100 kB gzipped; raw archives remain
in the workspace C60_completed_35_41_20261230.

Checks:
- Sc binding −0.381 from 1_relax −1086.48990062 and limit −1085.727697 with n=2; delivered
  binding.txt -0.381 yes. 1_relax Fmax 0.01663 (<0.02, reached accuracy); 1b_spin
  −1086.48432; 2_scf −1086.48210; 3_dense −1086.48184; PBE gap −0.0890 eV (NELECT 502, 73 k,
  336 bands); magnetisation 0.0004 μB; modes 181.1/182.2/183.4/183.8/397.5/397.7 cm⁻¹.
- Na@qTP2: 2_scf −538.36306; 3_dense −538.36274; NELECT 241; band 120 full, band 121 mean
  occupation 1.0 (range −0.156 to 2.124), band 122 empty; band 120/121 separation 0.882 eV;
  modes 46.1/49.5/51.6 cm⁻¹; one cage in the cell.
- Cage weights: Sc 42.4–42.5% each cage, Sc 10.5/15.1/13.5% (250/251/252), 1.1% (253); Na
  qTP2 cage 100%, Na 0%; Y from round10 45–46% each, 7–9%.
- Data: 698 old values compared, 0 differ; 37 structures 13/8/16; pending 29 (12 now, 12 on
  hold, 5 later); index 434 (round11 8 ok); no POTCAR.
