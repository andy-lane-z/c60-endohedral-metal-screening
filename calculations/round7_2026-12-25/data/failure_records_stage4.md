| System | job | status | evidence |
|---|---|---|---|
| T1_algo_all (Ba 75% SCF test) | 30526398 | FAILED before SCF (no OUTCAR) | run_checked.slurm reports mpirun exit=255; MPI ranks killed by SIGKILL on node909; no OUTCAR; retry results not in the package |
| T2_no_dipole (Ba 75% SCF test) | 30526399 | FAILED before SCF (no OUTCAR) | same launcher failure; no OUTCAR; retry results not in the package |
| T3_sigma_0.10 (Ba 75% SCF test) | 30526400 | FAILED before SCF (no OUTCAR) | same launcher failure; no OUTCAR; retry results not in the package |
| Ba 50% zigzag (2x1) | 30545604 | EDWAV error at ionic step 25 (last completed 24) | EDWAV internal error: the gradient is not orthogonal (rot.F:805) in vasp.log; Fmax 0.025249 eV/A; E0 -2152.29936786 eV; 2_scf/3_dense_dos not run |
| Ba 50% double rows (1x2) | 30545603 | EDWAV error at ionic step 33 (last completed 32) | EDWAV internal error: the gradient is not orthogonal; Fmax 0.031028 eV/A; E0 -2152.28617981 eV; 2_scf/3_dense_dos not run |
