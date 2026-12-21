#!/usr/bin/env python3
"""Analyse the transport stage-1 calculations (round 4, delivery 2026-12-14).

Reads calculations/transport_stage1/<system>/<step>/ (OUTCAR.gz, EIGENVAL.gz, DYNMAT).
The dense/SCF DOSCAR files are not mirrored in the repository (they are 0.5 GB); the
script reads them from --raw (the extracted delivery folder) when available, otherwise
it uses the DOS curve already saved in data/transport_dos_near_ef.csv.

Writes data/transport_stage1.csv, data/transport_stage1_summary.json,
       data/transport_dos_near_ef.csv, data/transport_hessian.csv.
"""
import csv, json, math, re, sys
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve()
ROUND = HERE.parent.parent
REPO = ROUND.parent
sys.path.insert(0, str(REPO / "pilot_2026-11-18" / "scripts"))
import analyze_pilot as ap

ROOT = ROUND / "calculations" / "transport_stage1"
RAW = Path("/mnt/e/backup/joint_research_project/zxy/C60_1207_results_20261214_135406/transport_stage1_inputs")
SYSTEMS = ["Ba_qHP", "Ca_qHP", "Cs_qHP", "Na_qHP", "Sr_qHP", "qHP_pristine", "qTP2_pristine"]
MASS = {"Ba": 137.327, "Ca": 40.078, "Cs": 132.905, "Na": 22.990, "Sr": 87.620}


def text_of(path):
    if path.exists():
        return ap.read_text(path)
    alt = path.with_suffix(path.suffix + ".gz") if path.suffix else path.parent / (path.name + ".gz")
    if alt.exists():
        return ap.read_text(alt)
    return None


def eigen_gap(path):
    lines = text_of(path).splitlines()
    idx = 0
    for i, l in enumerate(lines[:10]):
        parts = l.split()
        if len(parts) == 3 and all(p.isdigit() for p in parts):
            idx = i
            break
    nelect, nkpts, nbands = [int(x) for x in lines[idx].split()]
    nocc = nelect // 2
    vbm, cbm, direct = -1e9, 1e9, 1e9
    i = idx + 1
    k = 0
    while i < len(lines) and k < nkpts:
        if not lines[i].strip():
            i += 1
            continue
        i += 1
        energies = []
        for b in range(nbands):
            if i >= len(lines):
                break
            parts = lines[i].split()
            if len(parts) < 2:
                break
            energies.append(float(parts[1]))
            i += 1
        if len(energies) < nbands:
            break
        e_occ, e_unocc = energies[:nocc], energies[nocc:]
        vbm = max(vbm, max(e_occ))
        cbm = min(cbm, min(e_unocc))
        direct = min(direct, min(e_unocc) - max(e_occ))
        k += 1
    return dict(nelect=nelect, nkpts=nkpts, nbands=nbands, nocc=nocc,
                vbm=vbm, cbm=cbm, gap=cbm - vbm, direct_gap=direct)


def read_ef(txt):
    m = re.search(r"E-fermi\s*:\s*(-?[0-9.]+)", txt or "")
    return float(m.group(1)) if m else None


def dos_from_doscar(doscar, ef, window=1.5):
    lines = doscar.read_text(errors="ignore").splitlines()
    hdr = lines[5].split()
    nedos = int(float(hdr[2]))
    rows = []
    for l in lines[6:6 + nedos]:
        p = l.split()
        if len(p) >= 2:
            rows.append((float(p[0]), float(p[1])))
    E = np.array([r[0] for r in rows])
    D = np.array([r[1] for r in rows])
    n_ef = float(np.interp(ef, E, D)) if E.min() <= ef <= E.max() else None
    m = (E >= ef - window) & (E <= ef + window)
    return n_ef, list(zip(E[m].tolist(), D[m].tolist()))


def metal_hessian(dynmat, metal):
    lines = text_of(dynmat).splitlines()
    head = lines[0].split()
    nions = int(head[1])
    nblocks = int(head[2])
    blocks = []
    i = 2
    while i < len(lines) and len(blocks) < nblocks:
        h = lines[i].split()
        if len(h) < 5:
            i += 1
            continue
        ion = int(h[0])
        delta = math.sqrt(float(h[2]) ** 2 + float(h[3]) ** 2 + float(h[4]) ** 2)
        i += 1
        F = np.zeros((nions, 3))
        for a in range(nions):
            p = lines[i].split()
            F[a] = [float(p[0]), float(p[1]), float(p[2])]
            i += 1
        blocks.append((ion, delta, F))
    metal_idx = [nions - 2, nions - 1]
    K = np.zeros((6, 6))
    for col, (ion, delta, F) in enumerate(blocks[:6]):
        for ri, mi in enumerate(metal_idx):
            for alpha in range(3):
                K[ri * 3 + alpha, col] = -F[mi, alpha] / delta
    K = 0.5 * (K + K.T)
    m = MASS[metal]
    evals = np.linalg.eigvalsh(K / m)
    freqs = [float(math.copysign(15.633 * math.sqrt(abs(ev)), ev)) for ev in evals]
    return dict(evals=evals.tolist(), freqs_thz=freqs)


def main():
    outdir = ROUND / "data"
    outdir.mkdir(exist_ok=True)
    raw = Path(sys.argv[1]) if len(sys.argv) > 1 else RAW
    records = {}
    dos_rows = []
    hess_rows = []
    for s in SYSTEMS:
        base = ROOT / s
        rec = {}
        scf = base / "1_scf"
        if scf.exists():
            txt = text_of(scf / "OUTCAR")
            ef = read_ef(txt)
            rec["ef_scf"] = ef
            raw_scf = raw / s / "1_scf" / "DOSCAR"
            if raw_scf.exists() and ef is not None:
                rec["n_ef_scf"], _ = dos_from_doscar(raw_scf, ef, window=0.0)
        bands = base / "2_bands"
        if bands.exists():
            g = eigen_gap(bands / "EIGENVAL.gz")
            g["ef"] = read_ef(text_of(bands / "OUTCAR"))
            if g["ef"] is not None:
                g["vbm_rel_ef"] = g["vbm"] - g["ef"]
                g["cbm_rel_ef"] = g["cbm"] - g["ef"]
            rec["pbe"] = g
        dense = base / "3_dense_dos_boltztrap"
        if dense.exists():
            ef = read_ef(text_of(dense / "OUTCAR"))
            rec["ef_dense"] = ef
            # the dense run (ISMEAR=-5) puts E_F at the VBM for an insulator, while the
            # band run puts it inside the gap; use the band-run E_F as the physical reference
            ef_band = rec.get("pbe", {}).get("ef")
            ef_ref = ef_band if ef_band is not None else ef
            rec["ef_dense_ref"] = ef_ref
            raw_dense = raw / s / "3_dense_dos_boltztrap" / "DOSCAR"
            if raw_dense.exists() and ef is not None:
                rec["n_ef_dense"] = dos_from_doscar(raw_dense, ef, window=0.0)[0]
            if raw_dense.exists() and ef_ref is not None:
                n_ef, curve = dos_from_doscar(raw_dense, ef_ref)
                rec["n_ef_dense_band"] = n_ef
                for e, d in curve:
                    dos_rows.append(dict(system=s, energy_rel_ef=e - ef_ref, dos=d))
        hess = base / "4_metal_hessian"
        if hess.exists():
            metal = re.match(r"[A-Z][a-z]?", s.split("_")[0]).group(0)
            h = metal_hessian(hess / "DYNMAT", metal)
            rec["hessian"] = h
            for i, f in enumerate(h["freqs_thz"]):
                hess_rows.append(dict(system=s, mode=i + 1, freq_thz=f))
        hse = base / "5_hse_gap_optional"
        if hse.exists():
            try:
                g = eigen_gap(hse / "EIGENVAL.gz")
                g["ef"] = read_ef(text_of(hse / "OUTCAR"))
                rec["hse"] = g
            except Exception as exc:
                rec["hse_err"] = str(exc)
        records[s] = rec

    # if raw was unavailable, load the saved DOS curve
    if not dos_rows and (outdir / "transport_dos_near_ef.csv").exists():
        print("NOTE: raw DOSCAR not found; keeping existing data/transport_dos_near_ef.csv")
    else:
        with open(outdir / "transport_dos_near_ef.csv", "w", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=["system", "energy_rel_ef", "dos"])
            w.writeheader()
            w.writerows(dos_rows)
    if hess_rows:
        with open(outdir / "transport_hessian.csv", "w", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=["system", "mode", "freq_thz"])
            w.writeheader()
            w.writerows(hess_rows)

    flat = []
    for s in SYSTEMS:
        r = records[s]
        p = r.get("pbe", {})
        h = r.get("hse", {})
        hs = r.get("hessian", {})
        flat.append(dict(system=s,
                         ef_scf=r.get("ef_scf"), ef_dense=r.get("ef_dense"),
                         pbe_gap=p.get("gap"), pbe_direct_gap=p.get("direct_gap"),
                         pbe_vbm=p.get("vbm"), pbe_cbm=p.get("cbm"),
                         pbe_vbm_rel_ef=p.get("vbm_rel_ef"), pbe_cbm_rel_ef=p.get("cbm_rel_ef"),
                         pbe_nkpts=p.get("nkpts"), pbe_nocc=p.get("nocc"),
                         n_ef_scf=r.get("n_ef_scf"), n_ef_dense=r.get("n_ef_dense"),
                         n_ef_dense_at_band_ef=r.get("n_ef_dense_band"),
                         hse_gap=h.get("gap"), hse_direct_gap=h.get("direct_gap"),
                         freq_min=min(hs["freqs_thz"]) if hs else None,
                         freq_max=max(hs["freqs_thz"]) if hs else None,
                         freqs=" ".join("%.2f" % f for f in hs.get("freqs_thz", []))))
    with open(outdir / "transport_stage1.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(flat[0].keys()))
        w.writeheader()
        w.writerows(flat)
    with open(outdir / "transport_stage1_summary.json", "w") as fh:
        json.dump(records, fh, indent=2)

    print("system        PBE gap  direct  N(EF) dense  HSE gap  freqs (THz)")
    for r in flat:
        def f(v, fmt="%.3f"):
            return fmt % v if isinstance(v, (int, float)) else "n/a"
        print("%-13s %8s %8s %11s %8s  %s" % (r["system"], f(r["pbe_gap"]), f(r["pbe_direct_gap"]),
            f(r["n_ef_dense"], "%.2f"), f(r["hse_gap"]), r["freqs"] or "-"))


if __name__ == "__main__":
    main()
