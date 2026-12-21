| System | stage | status | evidence |
|---|---|---|---|
| qHP_pristine_HSE | hse_gap | FAILED (exit 7) | mpirun bus error after DAV step 4; OUTCAR truncated at 57 KB; module rocm/3.3 warning in err |
| Ca_qHP_25pct | 1_relax | FAILED at start (exit 127, 3-4 s) | no OUTCAR/CONTCAR; MPI ranks killed (SIGTERM/SIGKILL), rc 139; Ca err: rocm/3.3 module missing |
| Ba_qHP_25pct | 1_relax | FAILED at start (exit 127, 3-4 s) | no OUTCAR/CONTCAR; MPI ranks killed (SIGTERM/SIGKILL), rc 139; Ca err: rocm/3.3 module missing |
| Ca_qHP_75pct | 1_relax | CANCELLED by user after divergence | electronic divergence (BRMIX very serious problems, energies ~1e9 eV); manually cancelled after 8:54 |
| Ba_qHP_75pct | 1_relax | FAILED (exit 1) after divergence | electronic divergence then EDDDAV/ZHEGV returncode 16 2 16; VASP refused to continue |
| Ba_qHP_25pct_old | 1_relax | CANCELLED by user after divergence (11.5 h) | BRMIX very serious problems, energies ~1e9 eV, charge density oscillating 615-685 |
| Ca_qHP_25pct_old | 1_relax | CANCELLED by user after divergence (11.5 h) | BRMIX very serious problems, energies ~1e9 eV, charge density oscillating 615-685 |
