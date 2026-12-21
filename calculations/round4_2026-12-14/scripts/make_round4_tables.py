#!/usr/bin/env python3
"""Render the Markdown tables for the round-4 report (4d isolated + transport stage 1)."""
import csv, json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
D4 = json.loads((ROOT / "data" / "4d_isolated_summary.json").read_text())
PM4 = {r["metal"]: r for r in D4["per_metal"]}
TR = list(csv.DictReader(open(ROOT / "data" / "transport_stage1.csv")))
HS = list(csv.DictReader(open(ROOT / "data" / "transport_hessian.csv")))
ORDER4 = ["Y", "Zr", "Nb", "Mo", "Tc", "Ru", "Rh", "Pd", "Ag", "Cd"]


def f(v, p=3, d="n/a"):
    if v in (None, "", "None"):
        return d
    try:
        return ("%." + str(p) + "f") % float(v)
    except Exception:
        return str(v)


def spin_label(mag):
    if mag is None:
        return "n/a"
    m = float(mag)
    if abs(m) < 0.05:
        return "singlet (0)"
    if abs(m - 1) < 0.05:
        return "doublet (1)"
    return "%.0f unpaired" % m


def per_metal_4d():
    lines = ["| Metal | bulk E/atom (eV) | iso usable/total | best iso state | binding iso (eV) | metal disp (A) | M-C min (A) | spin states, dE (eV) |",
             "|---|---|---|---|---|---|---|---|"]
    for m in ORDER4:
        s = PM4[m]
        states = "; ".join("%s: %+.3f" % (spin_label(x["mag"]), x["dE"]) for x in s.get("spin_states", []))
        lines.append("| %s | %s | %d/%d | %s | %s | %s | %s | %s |" % (
            m, f(s.get("E_bulk_per_atom"), 4), s["n_iso_usable"], s["n_iso_total"],
            spin_label(s.get("iso_best_mag")), f(s.get("binding_iso")),
            f(s.get("disp_iso")), f(s.get("mcmin_iso")), states))
    (ROOT / "data" / "4d_isolated_per_metal.md").write_text("\n".join(lines) + "\n")
    return "\n".join(lines)


def cases_4d():
    lines = ["| Case | Usable | E(sigma->0) (eV) | Fmax (eV/A) | mag (uB) | N_ion | n_CC | bond max (A) | metal disp (A) | M-C min (A) |",
             "|---|---|---|---|---|---|---|---|---|---|"]
    for c in D4["cases"]:
        lines.append("| %s | %s | %s | %s | %s | %s | %s | %s | %s | %s |" % (
            c["path"], "yes" if c.get("usable") else "**no**", f(c.get("energy_sigma0"), 5),
            f(c.get("fmax"), 4), f(c.get("final_mag"), 2), c.get("n_ionic", "n/a"),
            c.get("n_CC", "-"), f(c.get("bond_max")), f(c.get("metal1_disp")), f(c.get("metal1_mc_min"))))
    (ROOT / "data" / "4d_isolated_cases.md").write_text("\n".join(lines) + "\n")
    return "\n".join(lines)


def transport_table():
    lines = ["| System | PBE gap (eV) | direct gap (eV) | VBM-EF (eV) | CBM-EF (eV) | N(EF) dense (states/eV/cell) | N(EF) at band EF | HSE gap (eV) |",
             "|---|---|---|---|---|---|---|---|"]
    for r in TR:
        gap = float(r["pbe_gap"]) if r["pbe_gap"] else None
        kind = "metal" if (gap is not None and gap < 0) else ("semimetal" if (gap is not None and gap < 0.005) else "semiconductor")
        lines.append("| %s | %s | %s | %s | %s | %s | %s | %s |" % (
            r["system"], f(r["pbe_gap"], 3), f(r["pbe_direct_gap"], 3),
            f(r["pbe_vbm_rel_ef"], 3), f(r["pbe_cbm_rel_ef"], 3),
            f(r["n_ef_dense"], 2), f(r["n_ef_dense_at_band_ef"], 2), f(r["hse_gap"], 3)))
    (ROOT / "data" / "transport_stage1.md").write_text("\n".join(lines) + "\n")
    return "\n".join(lines)


def hessian_table():
    lines = ["| System | mode 1 | mode 2 | mode 3 | mode 4 | mode 5 | mode 6 |",
             "|---|---|---|---|---|---|---|"]
    by = {}
    for r in HS:
        by.setdefault(r["system"], []).append(float(r["freq_thz"]))
    for s in ["Ba_qHP", "Ca_qHP", "Cs_qHP", "Na_qHP", "Sr_qHP"]:
        if s in by:
            lines.append("| %s | %s |" % (s, " | ".join("%.2f" % x for x in by[s])))
    (ROOT / "data" / "transport_hessian.md").write_text("\n".join(lines) + "\n")
    return "\n".join(lines)


if __name__ == "__main__":
    print(per_metal_4d())
    print()
    print(transport_table())
    print()
    print(hessian_table())
    cases_4d()
    print("\nwrote tables")
