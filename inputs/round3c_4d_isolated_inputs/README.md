# Round 3c (reduced): 4d metals, bulk + isolated cage only (33 runs)

Run every folder. Network runs (qHP/qTP2) are skipped on purpose: 4d bulk cohesive energies
(up to 7.6 eV) are higher than those of the 3d metals, which were all +0.8 to +4.6 eV above bulk.
Add network runs (from `full_screen_inputs/<M>/2_*`) only for a metal whose isolated-cage binding
is below +0.5 eV vs bulk.

Settings are identical to round 3b, except `NELM = 500` in the isolated runs. If an isolated run
still hits NELM: restart from its CONTCAR; then, for that run only, `SIGMA = 0.02` or `ALGO = All`.
