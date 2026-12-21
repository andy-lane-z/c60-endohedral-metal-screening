#!/usr/bin/env python3
"""
analyze_round3b.py
==================
Analyse the round-3b campaign (2026-12-04): the 3d metals Sc, Ti, V, Cr, Mn, Fe, Co,
Ni, Cu, Zn plus the missing Cs qHP run.

Reads the raw calculation tree (OUTCARs required) and writes
  data/round3b_cases.csv
  data/round3b_per_metal.csv
  data/round3b_summary.json
  data/round3b_status_matrix.md

Usage:
    python scripts/analyze_round3b.py [path-to-raw-tree]
If no path is given, the script looks for raw/round3b_3d_plus_Cs_qHP next to this folder.
The raw tree is available as a GitHub Release asset (POTCAR-free tarball).
"""
import csv
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve()
ROUND = HERE.parent.parent
REPO = ROUND.parent
sys.path.insert(0, str(REPO / "pilot_2026-11-18" / "scripts"))
import analyze_pilot as ap


def parse_case(d, metal, kind, rel):
    row = dict(path=rel, metal=metal, kind=kind)
    inc = ap.parse_incar(d / "INCAR") if (d / "INCAR").exists() else {}
    row["ispin"] = inc.get("ISPIN")
    row["nupdown"] = inc.get("NUPDOWN")
    row["magmom"] = inc.get("MAGMOM")
    row["ivdw"] = inc.get("IVDW")
    try:
        nelm = int(float(inc.get("NELM", 200)))
    except Exception:
        nelm = 200
    row["nelm"] = nelm
    if (d / "OSZICAR").exists():
        steps, nlimit = ap.parse_oszicar(ap.read_text(d / "OSZICAR"), nelm)
        row["n_ionic"] = len(steps)
        row["n_scf_at_nelm"] = nlimit
        if steps:
            row["final_elec"] = steps[-1]["elec"]
            row["final_mag"] = steps[-1]["mag"]
    outcar = d / "OUTCAR"
    if not outcar.exists() and (d / "OUTCAR.gz").exists():
        outcar = d / "OUTCAR.gz"
    if outcar.exists():
        out = ap.parse_outcar(ap.read_text(outcar))
        row.update(normal_end=out["normal_end"], zbrent=out["zbrent"],
                   energy_sigma0=out["energy_sigma0"], fmax=out["fmax"],
                   nelect=out["nelect"], nkpts=out["nkpts"])
        if out["stress"]:
            row["stress_xx"] = out["stress"][0]
            row["stress_yy"] = out["stress"][1]
            row["stress_zz"] = out["stress"][2]
    if (d / "CONTCAR").exists():
        try:
            lat, sp, cnt, cart, blocks = ap.read_structure(d / "CONTCAR")
            row["species"] = "".join(sp)
            row["counts"] = "/".join(str(c) for c in cnt)
            row["natoms"] = len(cart)
            for i, name in enumerate(("a", "b", "c")):
                row["cell_" + name] = float(np.linalg.norm(lat[i]))
            C = blocks.get("C")
            if C is not None:
                nb, coord, lens = ap.carbon_network(C, lat)
                row["n_CC"] = nb
                row["coord_min"] = int(coord.min())
                row["coord_max"] = int(coord.max())
                row["n_coord4"] = int((coord == 4).sum())
                row["n_coord2"] = int((coord == 2).sum())
                row["bond_max"] = float(lens.max()) if len(lens) else None
                metals = [s for s in sp if s != "C"]
                mi = 0
                for metal_name in metals:
                    for m in blocks[metal_name]:
                        env = ap.metal_environment(C, lat, m, 60)
                        mi += 1
                        for k, v in env.items():
                            row["metal%d_%s" % (mi, k)] = v
                        row["metal%d_species" % mi] = metal_name
        except Exception as exc:
            row["geom_error"] = str(exc)
    return row


def usable_reason(r):
    kind = r["kind"]
    if kind == "bulk":
        if r.get("normal_end") and not r.get("zbrent"):
            return "reference"
        return "bulk reference not converged"
    if not r.get("energy_sigma0") or r.get("geom_error"):
        return "incomplete (no usable final state)"
    if r.get("zbrent"):
        return "ZBRENT line-search failure"
    if not r.get("normal_end"):
        return "abnormal termination (no normal end)"
    if r.get("fmax") is None or r["fmax"] > 0.02:
        return "force above 0.02 eV/A"
    if r.get("final_elec") is None or r["final_elec"] >= r.get("nelm", 300):
        return "final SCF at NELM"
    if kind == "iso" and r.get("n_CC") != 90:
        return "cage check failed"
    if kind == "qHP" and (r.get("n_CC") != 188 or not r.get("metal1_inside") or not r.get("metal2_inside")):
        return "cage check failed"
    if kind == "qTP2" and (r.get("n_CC") != 94 or not r.get("metal1_inside")):
        return "cage check failed"
    if kind in ("qHP", "qTP2"):
        s = max(abs(r.get("stress_xx") or 0), abs(r.get("stress_yy") or 0))
        if s >= 2.0:
            return "residual in-plane stress > 2 kB"
    if (r.get("n_scf_at_nelm") or 0) > 0:
        return "usable (SCF history)"
    return "usable"


def main():
    if len(sys.argv) > 1:
        root = Path(sys.argv[1])
    else:
        root = ROUND / "raw" / "round3b_3d_plus_Cs_qHP"
    outdir = ROUND / "data"
    outdir.mkdir(exist_ok=True)
    pilot = json.loads((REPO / "pilot_2026-11-18" / "data" / "pilot_summary.json").read_text())
    der = pilot["derived"]
    e_ref_c60 = der["E_REF_isolated_C60"]
    e_ref_qhp = der["E_REF_qHP"]
    e_ref_qtp2 = der["E_REF_qTP2"]

    cases = []
    for mdir in sorted([p for p in root.iterdir() if p.is_dir()]):
        metal = mdir.name
        for d in sorted([p for p in mdir.iterdir() if p.is_dir()]):
            name = d.name
            if name.startswith("0_REF"):
                kind = "bulk"
            elif name.startswith("1_isolated"):
                kind = "iso"
            elif "qHP" in name:
                kind = "qHP"
            elif "qTP2" in name:
                kind = "qTP2"
            else:
                kind = "other"
            cases.append(parse_case(d, metal, kind, "%s/%s" % (metal, name)))

    for c in cases:
        c["status"] = usable_reason(c)
        c["usable"] = c["status"].startswith("usable") or c["status"] == "reference"
        c["clean"] = c["status"] == "usable" or c["status"] == "reference"

    # round-3a Cs values (isolated, bulk, qTP2) complete the Cs series
    cs_extra = dict(E_bulk_per_atom=-0.9436961, E_iso_best=-537.60736274,
                    E_qTP2=-538.20312209, source="round3a")

    metals = sorted(set(c["metal"] for c in cases))
    per_metal = []
    for M in metals:
        rr = [c for c in cases if c["metal"] == M]
        s = dict(metal=M)
        bulk = next((c for c in rr if c["kind"] == "bulk"), None)
        if bulk is not None and bulk.get("usable"):
            s["n_bulk_atoms"] = bulk["natoms"]
            s["E_bulk_total"] = bulk["energy_sigma0"]
            s["E_bulk_per_atom"] = bulk["energy_sigma0"] / bulk["natoms"]
            s["bulk_stress_xx"] = bulk.get("stress_xx")
            s["bulk_cell_a"] = bulk.get("cell_a")
            s["bulk_cell_c"] = bulk.get("cell_c")
        elif M == "Cs":
            s.update(cs_extra)
        iso_all = [c for c in rr if c["kind"] == "iso"]
        iso_ok = [c for c in iso_all if c.get("usable")]
        qhp_ok = [c for c in rr if c["kind"] == "qHP" and c.get("usable")]
        qtp2_ok = [c for c in rr if c["kind"] == "qTP2" and c.get("usable")]
        if iso_ok:
            b = min(iso_ok, key=lambda c: c["energy_sigma0"])
            s["E_iso_best"] = b["energy_sigma0"]
            s["iso_best_case"] = b["path"]
            s["iso_best_mag"] = b.get("final_mag")
        elif M == "Cs":
            s["E_iso_best"] = cs_extra["E_iso_best"]
            s["iso_best_case"] = "round3a Cs isolated"
        if qhp_ok:
            b = min(qhp_ok, key=lambda c: c["energy_sigma0"])
            s["E_qHP"] = b["energy_sigma0"]
            s["qHP_case"] = b["path"]
            s["qHP_mag"] = b.get("final_mag")
        if qtp2_ok:
            b = min(qtp2_ok, key=lambda c: c["energy_sigma0"])
            s["E_qTP2"] = b["energy_sigma0"]
            s["qTP2_case"] = b["path"]
            s["qTP2_mag"] = b.get("final_mag")
        elif M == "Cs":
            s["E_qTP2"] = cs_extra["E_qTP2"]
            s["qTP2_case"] = "round3a Cs qTP2"
        if s.get("E_bulk_per_atom") is not None:
            if s.get("E_iso_best") is not None:
                s["binding_iso"] = s["E_iso_best"] - e_ref_c60 - s["E_bulk_per_atom"]
                e_rel = s["E_iso_best"] - e_ref_c60
            if s.get("E_qHP") is not None:
                s["binding_qHP"] = (s["E_qHP"] - e_ref_qhp - 2 * s["E_bulk_per_atom"]) / 2
                if s.get("E_iso_best") is not None:
                    s["poly_qHP"] = (s["E_qHP"] - e_ref_qhp) - 2 * e_rel
            if s.get("E_qTP2") is not None:
                s["binding_qTP2"] = s["E_qTP2"] - e_ref_qtp2 - s["E_bulk_per_atom"]
                if s.get("E_iso_best") is not None:
                    s["poly_qTP2"] = (s["E_qTP2"] - e_ref_qtp2) - e_rel
        for kind in ("iso", "qHP", "qTP2"):
            s["n_%s_total" % kind] = sum(1 for c in rr if c["kind"] == kind)
            s["n_%s_usable" % kind] = sum(1 for c in rr if c["kind"] == kind and c.get("usable"))
            s["n_%s_clean" % kind] = sum(1 for c in rr if c["kind"] == kind and c.get("clean"))
        per_metal.append(s)

    # ---- write ----------------------------------------------------------
    def write_csv(path, rows, fields):
        with open(path, "w", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=fields)
            w.writeheader()
            for r in rows:
                w.writerow(r)

    fields = []
    for c in cases:
        for k in c:
            if k not in fields:
                fields.append(k)
    write_csv(outdir / "round3b_cases.csv", cases, fields)
    pfields = []
    for r in per_metal:
        for k in r:
            if k not in pfields:
                pfields.append(k)
    write_csv(outdir / "round3b_per_metal.csv", per_metal, pfields)
    with open(outdir / "round3b_summary.json", "w") as fh:
        json.dump(dict(cases=cases, per_metal=per_metal,
                       references=dict(E_REF_C60=e_ref_c60, E_REF_qHP=e_ref_qhp,
                                       E_REF_qTP2=e_ref_qtp2)),
                  fh, indent=2)

    # status matrix
    metals_order = [m for m in ["Sc", "Ti", "V", "Cr", "Mn", "Fe", "Co", "Ni", "Cu", "Zn"] if m in metals]
    lines = []
    lines.append("| Metal | isolated usable/total | qHP usable/total | qTP2 usable/total |")
    lines.append("|---|---|---|---|")
    pm = {r["metal"]: r for r in per_metal}
    for m in metals_order:
        r = pm[m]
        lines.append("| %s | %d/%d | %d/%d | %d/%d |" % (
            m, r["n_iso_usable"], r["n_iso_total"], r["n_qHP_usable"], r["n_qHP_total"],
            r["n_qTP2_usable"], r["n_qTP2_total"]))
    (outdir / "round3b_status_matrix.md").write_text("\n".join(lines) + "\n")

    print("M   usable iso/qHP/qTP2   binding iso   binding qHP   binding qTP2   poly qHP   poly qTP2")
    for r in per_metal:
        def f(v, fmt="% .3f"):
            return fmt % v if isinstance(v, (int, float)) else "  n/a"
        print("%-3s %d/%d %d/%d %d/%d      %s %s %s %s %s" % (
            r["metal"], r["n_iso_usable"], r["n_iso_total"], r["n_qHP_usable"], r["n_qHP_total"],
            r["n_qTP2_usable"], r["n_qTP2_total"], f(r.get("binding_iso")), f(r.get("binding_qHP")),
            f(r.get("binding_qTP2")), f(r.get("poly_qHP")), f(r.get("poly_qTP2"))))
    print("\nwrote data/round3b_cases.csv, data/round3b_per_metal.csv, data/round3b_summary.json")


if __name__ == "__main__":
    main()
