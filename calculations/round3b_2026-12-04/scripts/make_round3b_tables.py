#!/usr/bin/env python3
"""Render the Markdown tables for the round-3b report."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
D = json.loads((ROOT / "data" / "round3b_summary.json").read_text())
PM = {r["metal"]: r for r in D["per_metal"]}
ORDER = ["Cs", "Sc", "Ti", "V", "Cr", "Mn", "Fe", "Co", "Ni", "Cu", "Zn"]


def fmt(v, p=3, d="n/a"):
    return ("%." + str(p) + "f") % v if isinstance(v, (int, float)) else d


def spin_label(mag):
    if mag is None:
        return "n/a"
    if mag == 0.0:
        return "singlet (0)"
    if mag == 1.0:
        return "doublet (1)"
    if mag == 2.0:
        return "2 unpaired"
    if mag == 3.0:
        return "3 unpaired"
    if mag == 4.0:
        return "4 unpaired"
    if mag == 5.0:
        return "5 unpaired"
    if mag == 7.0:
        return "7 unpaired"
    return "%.2f uB" % mag


def per_metal_table():
    lines = []
    lines.append("| Metal | bulk E/atom (eV) | iso usable/total | best iso state | binding iso (eV) | qHP usable/total | binding qHP (eV) | qTP2 usable/total | binding qTP2 (eV) | poly qHP (eV) | poly qTP2 (eV) |")
    lines.append("|---|---|---|---|---|---|---|---|---|---|---|")
    for m in ORDER:
        s = PM[m]
        if m == "Cs":
            iso_ct, qhp_ct, qtp2_ct = "3a", "1/1", "3a"
            spin = "doublet (1) [3a]"
        else:
            iso_ct = "%d/%d" % (s["n_iso_usable"], s["n_iso_total"])
            qhp_ct = "%d/%d" % (s["n_qHP_usable"], s["n_qHP_total"])
            qtp2_ct = "%d/%d" % (s["n_qTP2_usable"], s["n_qTP2_total"])
            spin = spin_label(s.get("iso_best_mag"))
        lines.append("| %s | %s | %s | %s | %s | %s | %s | %s | %s | %s | %s |" % (
            m, fmt(s.get("E_bulk_per_atom"), 4), iso_ct, spin, fmt(s.get("binding_iso")),
            qhp_ct, fmt(s.get("binding_qHP")), qtp2_ct, fmt(s.get("binding_qTP2")),
            fmt(s.get("poly_qHP")), fmt(s.get("poly_qTP2"))))
    (ROOT / "data" / "round3b_per_metal.md").write_text("\n".join(lines) + "\n")
    return "\n".join(lines)


def case_table():
    lines = []
    lines.append("| Case | Status | E(sigma->0) (eV) | Fmax (eV/A) | mag (uB) | N_ion | SCF@NELM | n_CC | stress XX/YY (kB) | metal disp (A) | M-C min (A) |")
    lines.append("|---|---|---|---|---|---|---|---|---|---|---|")
    for c in D["cases"]:
        disps = [c.get("metal1_disp"), c.get("metal2_disp")]
        disps = [d for d in disps if d is not None]
        disp = " / ".join("%.3f" % d for d in disps) if disps else "n/a"
        mcs = [c.get("metal1_mc_min"), c.get("metal2_mc_min")]
        mcs = [m for m in mcs if m is not None]
        mc = " / ".join("%.3f" % m for m in mcs) if mcs else "n/a"
        lines.append("| %s | %s | %s | %s | %s | %s | %s | %s | %s / %s | %s | %s |" % (
            c["path"], c.get("status", ""), fmt(c.get("energy_sigma0"), 5),
            fmt(c.get("fmax"), 3), fmt(c.get("final_mag"), 2), c.get("n_ionic", "n/a"),
            c.get("n_scf_at_nelm", "n/a"), c.get("n_CC", "-"),
            fmt(c.get("stress_xx"), 2), fmt(c.get("stress_yy"), 2), disp, mc))
    (ROOT / "data" / "round3b_cases.md").write_text("\n".join(lines) + "\n")
    return "\n".join(lines)


if __name__ == "__main__":
    print(per_metal_table())
    case_table()
    print("wrote data/round3b_per_metal.md and data/round3b_cases.md")
