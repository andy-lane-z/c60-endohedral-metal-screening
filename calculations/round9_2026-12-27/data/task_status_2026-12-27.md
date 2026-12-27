> The recommendations are out of date: 11-14 fail like 17 with the old inputs. See `../report/cause_and_fix_2026-12-27.md`.

| task | system | status on 2026-12-27 | recommendation |
|---|---|---|---|
| 06 | Ba@qHP 50% zigzag SCF+DOS | failed (EDWAV at DAV 5 in 1b ALGO=All; 1_scf ALGO=Normal diverged) | hold; retry with a converged starting guess / smaller TIME (see report) |
| 07 | Ba@qHP 50% double-rows SCF+DOS | failed (EDWAV at DAV 5 in 1b ALGO=All; 1_scf ALGO=Normal diverged) | hold; retry with a converged starting guess / smaller TIME |
| 08 | Ba@qHP 50% DPT | running: 14/18 (per collaborator) | let it finish |
| 09 | Sr@qTP2 50% | relax + SCF done; dense mesh running (per collaborator) | continue; HSE after dense |
| 10 | Ca@qTP2 50% | not started | submit now (121-atom cell, same as 09; lowest risk) |
| 11 | Sr@qTP2 25% | not started | submit now (241 atoms, qTP2; watch first 1-2 h) |
| 12 | Sr@qTP2 75% | not started | submit now (243 atoms, qTP2; watch first 1-2 h) |
| 13 | Ca@qTP2 25% | not started | submit now (241 atoms, qTP2; watch first 1-2 h) |
| 14 | Ca@qTP2 75% | not started | submit now (243 atoms, qTP2; watch first 1-2 h) |
| 15 | Ca@qHP 25% | not started | hold until 17 is fixed (241 atoms, qHP family) |
| 16 | Ca@qHP 75% | not started | hold until 17 is fixed (243 atoms, qHP family) |
| 17 | Ba@qHP 25% | failed: run 1 8 ionic steps, run 2 5 ionic steps, run 3 EDWAV at DAV 5 | hold; retry with a converged starting guess / smaller TIME |
| 18 | Ba@qHP 75% | not started | hold until 17 is fixed (243 atoms, qHP family) |
