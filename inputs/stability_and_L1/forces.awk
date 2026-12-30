# awk -f forces.awk OUTCAR        called by driver.sh and common.sh
# Prints four numbers: finished ionic steps; the first wrong one among them (0 = none); what the forces of that step add up to (eV/A);
# by how much its number of electrons is wrong.  Only cells with more than 200 atoms are judged.
# The forces on all atoms must add up to zero; VASP prints the rest as "total drift".  In the 1528 PBE steps of the 120-atom cells it was
# never above 0.035 eV/A.  In cells with more than 200 atoms on two nodes 5 of 90 steps had 0.4 to 41 eV/A: their orbitals were wrong,
# although VASP called them converged (calculations/round10_2026-12-29/report/task17_random_errors_2026-12-29.md).
/NIONS =/ && !atoms {atoms = $NF}
/NELECT =/ && !nelect {nelect = $3}
/IALGO  =/ {limit = ($3 == 58) ? 0.3 : 0.1}                     # ALGO = All leaves a larger rest than Davidson steps
/^ *number of electron / {off = $4 - nelect; if (off < 0) off = -off}
/total drift:/ {sum = ($0 ~ /\*|[Nn]a[Nn]/) ? 999 : sqrt($3 * $3 + $4 * $4 + $5 * $5)}
/LOOP\+:/ {n++; if (atoms > 200 && !bad && (sum > limit || off > 1e-3)) {bad = n; rest = sum; error = off}}
END {printf "%d %d %.2f %.4f\n", n, bad, rest, error}
