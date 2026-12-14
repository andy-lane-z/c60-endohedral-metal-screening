#!/usr/bin/env python3
"""Figures for the round-4 report (4d isolated + transport stage 1)."""
import csv, json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from collections import defaultdict

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "figures"
OUT.mkdir(exist_ok=True)
D4 = json.loads((ROOT / "data" / "4d_isolated_summary.json").read_text())
PM4 = {r["metal"]: r for r in D4["per_metal"]}
ORDER4 = ["Y", "Zr", "Nb", "Mo", "Tc", "Ru", "Rh", "Pd", "Ag", "Cd"]


def fig_4d_binding():
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.0, 4.0))
    vals = [PM4[m].get("binding_iso") for m in ORDER4]
    disps = [PM4[m].get("disp_iso") for m in ORDER4]
    x = np.arange(len(ORDER4))
    cols = ["#2b8cbe" if d and d > 0.5 else "#8fbcd4" for d in disps]
    bars = ax1.bar(x, vals, color=cols, edgecolor="k", linewidth=0.5)
    for b, v in zip(bars, vals):
        ax1.text(b.get_x() + b.get_width() / 2, v + 0.1, "%.2f" % v, ha="center", fontsize=8)
    ax1.set_xticks(x)
    ax1.set_xticklabels(ORDER4)
    ax1.set_ylabel("binding vs bulk metal (eV per atom)")
    ax1.set_title("4d metals in isolated C60: metastability")
    ax1.set_ylim(0, 7.2)
    ax1.grid(True, axis="y", alpha=0.3)
    ax2.bar(x, disps, color=["#e6a020" if d and d > 0.5 else "#8fbcd4" for d in disps], edgecolor="k", linewidth=0.5)
    ax2.set_xticks(x)
    ax2.set_xticklabels(ORDER4)
    ax2.set_ylabel("metal displacement from cage centre (A)")
    ax2.set_title("Ground-state position: wall-bound (Y-Ru) vs centred (Rh-Cd)")
    ax2.set_ylim(0, 2.1)
    ax2.grid(True, axis="y", alpha=0.3)
    fig.tight_layout()
    fig.savefig(OUT / "fig1_4d_binding_positions.png", dpi=180)
    plt.close(fig)


def fig_4d_spin():
    rows = [(m, PM4[m].get("spin_states", [])) for m in ORDER4]
    fig, ax = plt.subplots(figsize=(7.6, 4.4))
    for i, (m, states) in enumerate(rows):
        for st in states:
            ax.scatter(st["dE"], i, s=55, color="#2b8cbe" if abs(st["dE"]) < 1e-6 else "#e6a020",
                       edgecolor="k", linewidth=0.4, zorder=3)
            ax.annotate("%.0f" % (0.0 if abs(st["mag"]) < 0.05 else st["mag"]),
                        (st["dE"], i), textcoords="offset points", xytext=(5, 4), fontsize=7)
    ax.set_yticks(range(len(rows)))
    ax.set_yticklabels([r[0] for r in rows])
    ax.set_xlabel("energy relative to the lowest computed spin state (eV)")
    ax.set_title("Isolated 4d M@C60: spin states (labels = final moment, uB)")
    ax.grid(True, axis="x", alpha=0.3)
    ax.set_xlim(-0.02, 2.05)
    fig.tight_layout()
    fig.savefig(OUT / "fig2_4d_spin_states.png", dpi=180)
    plt.close(fig)


def fig_dos():
    D = defaultdict(list)
    for r in csv.DictReader(open(ROOT / "data" / "transport_dos_near_ef.csv")):
        D[r["system"]].append((float(r["energy_rel_ef"]), float(r["dos"])))
    systems = ["qHP_pristine", "Ba_qHP", "Ca_qHP", "Sr_qHP", "Na_qHP", "Cs_qHP", "qTP2_pristine"]
    fig, axes = plt.subplots(2, 4, figsize=(13.0, 5.4), sharex=True)
    axes = axes.flatten()
    for i, s in enumerate(systems):
        pts = sorted(D[s])
        e = [p[0] for p in pts]
        d = [p[1] for p in pts]
        ax = axes[i]
        ax.plot(e, d, color="#2b8cbe", lw=1.0)
        ax.axvline(0, color="k", lw=0.8, ls="--")
        ax.set_xlim(-1.5, 1.5)
        ax.set_title(s, fontsize=9)
        ax.tick_params(labelsize=7)
        if i % 4 == 0:
            ax.set_ylabel("DOS (states/eV/cell)", fontsize=8)
        if i >= 4:
            ax.set_xlabel("E - E_F (eV)", fontsize=8)
    axes[-1].axis("off")
    fig.suptitle("Dense-k DOS near the band-run Fermi level (PBE, ISMEAR=-5)", fontsize=10)
    fig.tight_layout()
    fig.savefig(OUT / "fig3_dos_near_ef.png", dpi=180)
    plt.close(fig)


def fig_hessian():
    H = defaultdict(list)
    for r in csv.DictReader(open(ROOT / "data" / "transport_hessian.csv")):
        H[r["system"]].append(float(r["freq_thz"]))
    systems = ["Ba_qHP", "Ca_qHP", "Cs_qHP", "Na_qHP", "Sr_qHP"]
    x = np.arange(len(systems))
    fig, ax = plt.subplots(figsize=(8.0, 4.2))
    rng = np.random.default_rng(0)
    for i, s in enumerate(systems):
        fr = sorted(H[s])
        jit = rng.uniform(-0.08, 0.08, size=len(fr))
        ax.scatter(i + jit, fr, s=45, color="#2b8cbe", edgecolor="k", linewidth=0.4, zorder=3)
        ax.plot([i - 0.18, i + 0.18], [min(fr), min(fr)], color="k", lw=0.6, alpha=0.4)
    ax.set_xticks(x)
    ax.set_xticklabels(systems)
    ax.set_ylabel("frequency (THz)")
    ax.set_title("Metal-site partial Hessian in qHP: six vibrational modes (all real)")
    ax.grid(True, axis="y", alpha=0.3)
    ax.set_ylim(0, 9.2)
    fig.tight_layout()
    fig.savefig(OUT / "fig4_metal_hessian.png", dpi=180)
    plt.close(fig)


if __name__ == "__main__":
    fig_4d_binding()
    fig_4d_spin()
    fig_dos()
    fig_hessian()
    print("wrote figures to", OUT)
