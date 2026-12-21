#!/usr/bin/env python3
"""Analyse the 4d isolated-cage screening (round 4, delivery 2026-12-14).
Reads calculations/4d_isolated/<M>/<case>/ (OUTCAR.gz) and writes
data/4d_isolated_cases.csv, data/4d_isolated_per_metal.csv, data/4d_isolated_summary.json.
"""
import csv, json, sys
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve()
ROUND = HERE.parent.parent
REPO = ROUND.parent
sys.path.insert(0, str(REPO / "pilot_2026-11-18" / "scripts"))
import analyze_pilot as ap

ROOT = ROUND / "calculations" / "4d_isolated"
P = json.loads((REPO / "pilot_2026-11-18" / "data" / "pilot_summary.json").read_text())
E_REF_C60 = P["derived"]["E_REF_isolated_C60"]


def parse_case(d, metal, kind, rel):
    row = dict(path=rel, metal=metal, kind=kind)
    inc = ap.parse_incar(d / "INCAR") if (d / "INCAR").exists() else {}
    for k in ("ISPIN", "NUPDOWN", "MAGMOM", "IVDW", "SIGMA", "NELM", "ISMEAR", "IDIPOL", "EDIFFG"):
        row["incar_" + k.lower()] = inc.get(k)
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


def usable(r):
    if r["kind"] == "bulk":
        return bool(r.get("normal_end")) and not r.get("zbrent")
    if not r.get("normal_end") or r.get("zbrent"):
        return False
    if r.get("fmax") is None or r["fmax"] > 0.02:
        return False
    if r.get("final_elec") is None or r["final_elec"] >= r.get("nelm", 300):
        return False
    if r.get("n_CC") != 90 or not r.get("metal1_inside"):
        return False
    return True


def main():
    outdir = ROUND / "data"
    outdir.mkdir(exist_ok=True)
    rows = []
    for mdir in sorted([p for p in ROOT.iterdir() if p.is_dir()]):
        M = mdir.name
        for d in sorted([p for p in mdir.iterdir() if p.is_dir()]):
            name = d.name
            kind = "bulk" if name.startswith("0_REF") else ("iso" if name.startswith("1_isolated") else "other")
            rows.append(parse_case(d, M, kind, "%s/%s" % (M, name)))
    for r in rows:
        r["usable"] = usable(r)
        r["clean"] = r["usable"] and (r.get("n_scf_at_nelm") or 0) == 0
    metals = sorted(set(r["metal"] for r in rows))
    summary = []
    for M in metals:
        rr = [r for r in rows if r["metal"] == M]
        bulk = next((r for r in rr if r["kind"] == "bulk"), None)
        iso = [r for r in rr if r["kind"] == "iso" and r["usable"]]
        s = dict(metal=M)
        if bulk:
            s["E_bulk_total"] = bulk["energy_sigma0"]
            s["n_bulk_atoms"] = bulk["natoms"]
            s["E_bulk_per_atom"] = bulk["energy_sigma0"] / bulk["natoms"]
            s["bulk_cell"] = [bulk.get("cell_a"), bulk.get("cell_b"), bulk.get("cell_c")]
            s["bulk_stress"] = [bulk.get("stress_xx"), bulk.get("stress_yy"), bulk.get("stress_zz")]
        if iso:
            b = min(iso, key=lambda r: r["energy_sigma0"])
            s["E_iso_best"] = b["energy_sigma0"]
            s["iso_best_case"] = b["path"]
            s["iso_best_mag"] = b.get("final_mag")
            s["disp_iso"] = b.get("metal1_disp")
            s["mcmin_iso"] = b.get("metal1_mc_min")
            e0 = b["energy_sigma0"]
            s["spin_states"] = [dict(mag=c.get("final_mag"), dE=c["energy_sigma0"] - e0, case=c["path"]) for c in sorted(iso, key=lambda c: c["energy_sigma0"])]
        if s.get("E_bulk_per_atom") is not None and s.get("E_iso_best") is not None:
            s["binding_iso"] = s["E_iso_best"] - E_REF_C60 - s["E_bulk_per_atom"]
        s["n_iso_total"] = sum(1 for r in rr if r["kind"] == "iso")
        s["n_iso_usable"] = len(iso)
        summary.append(s)

    def write_csv(path, data, fields):
        with open(path, "w", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=fields)
            w.writeheader()
            for r in data:
                w.writerow(r)

    fields = []
    for r in rows:
        for k in r:
            if k not in fields:
                fields.append(k)
    write_csv(outdir / "4d_isolated_cases.csv", rows, fields)
    pfields = []
    for r in summary:
        for k in r:
            if k not in pfields:
                pfields.append(k)
    write_csv(outdir / "4d_isolated_per_metal.csv", summary, pfields)
    with open(outdir / "4d_isolated_summary.json", "w") as fh:
        json.dump(dict(cases=rows, per_metal=summary, references=dict(E_REF_C60=E_REF_C60)), fh, indent=2)
    print("M   Ebulk/at   binding_iso  best_mag  disp    mcmin   states")
    for s in summary:
        def f(v, fmt="% .3f"):
            return fmt % v if isinstance(v, (int, float)) else " n/a"
        print("%-3s %s %s %-8s %s %s  %s" % (s["metal"], f(s.get("E_bulk_per_atom"), "% .4f"),
            f(s.get("binding_iso")), s.get("iso_best_mag"), f(s.get("disp_iso")), f(s.get("mcmin_iso")),
            "; ".join("%s:%+.3f" % (x["mag"], x["dE"]) for x in s.get("spin_states", []))))
    print("usable iso: %d/%d" % (sum(s["n_iso_usable"] for s in summary), sum(s["n_iso_total"] for s in summary)))


if __name__ == "__main__":
    main()
