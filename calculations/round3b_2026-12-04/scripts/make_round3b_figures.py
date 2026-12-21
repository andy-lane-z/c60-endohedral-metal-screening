#!/usr/bin/env python3
"""Figures for the round-3b report (2026-12-04)."""
import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
D = json.loads((ROOT / "data" / "round3b_summary.json").read_text())
PM = {r["metal"]: r for r in D["per_metal"]}
CASES = D["cases"]
OUT = ROOT / "figures"
OUT.mkdir(exist_ok=True)

ORDER = ["Sc", "Ti", "V", "Cr", "Mn", "Fe", "Co", "Ni", "Cu", "Zn"]


def fig_convergence():
    kinds = ["iso", "qHP", "qTP2"]
    frac = np.full((len(ORDER), 3), np.nan)
    labels = [["" for _ in kinds] for _ in ORDER]
    for i, m in enumerate(ORDER):
        for j, k in enumerate(kinds):
            n = PM[m]["n_%s_total" % k]
            u = PM[m]["n_%s_usable" % k]
            frac[i, j] = u / n if n else np.nan
            labels[i][j] = "%d/%d" % (u, n) if n else "-"
    cmap = matplotlib.colors.ListedColormap(["#c0392b", "#e6a020", "#2b8cbe"])
    fig, ax = plt.subplots(figsize=(5.6, 5.2))
    ax.imshow(frac, cmap=cmap, vmin=0, vmax=1, aspect="auto")
    for i in range(len(ORDER)):
        for j in range(3):
            txt = labels[i][j]
            ax.text(j, i, txt, ha="center", va="center", fontsize=10, color="k")
    ax.set_xticks(range(3))
    ax.set_xticklabels(["isolated C60", "qHP", "qTP2"])
    ax.set_yticks(range(len(ORDER)))
    ax.set_yticklabels(ORDER)
    ax.set_title("Converged / attempted runs per metal and host")
    fig.tight_layout()
    fig.savefig(OUT / "fig1_convergence_matrix.png", dpi=180)
    plt.close(fig)


def fig_binding():
    metals = ["Cs"] + ORDER
    x = np.arange(len(metals))
    w = 0.26
    fig, ax = plt.subplots(figsize=(10.5, 4.4))
    for i, (k, lab, col) in enumerate([("binding_iso", "isolated C60", "#8fbcd4"),
                                       ("binding_qHP", "qHP", "#2b8cbe"),
                                       ("binding_qTP2", "qTP2", "#e6a020")]):
        vals = [PM[m].get(k, np.nan) for m in metals]
        ax.bar(x + (i - 1) * w, vals, w, label=lab, color=col, edgecolor="k", linewidth=0.4)
        for xi, v in zip(x + (i - 1) * w, vals):
            if np.isnan(v):
                ax.text(xi, 0.06, "x", ha="center", va="bottom", fontsize=8, color="k")
    ax.axhline(0, color="k", lw=1)
    ax.set_xticks(x)
    ax.set_xticklabels(metals)
    ax.set_ylabel("binding energy vs bulk metal (eV per metal)")
    ax.set_title("3d metals and Cs: binding in C60 and the two networks")
    ax.legend(fontsize=8)
    ax.grid(True, axis="y", alpha=0.3)
    ax.set_ylim(-1.2, 5.2)
    ax.text(0.01, 0.03, "x = no converged run for this host", transform=ax.transAxes, fontsize=8)
    fig.tight_layout()
    fig.savefig(OUT / "fig2_binding_3d.png", dpi=180)
    plt.close(fig)


def fig_poly():
    metals = ["Cs"] + ORDER
    x = np.arange(len(metals))
    w = 0.36
    vals1 = [PM[m].get("poly_qHP", np.nan) for m in metals]
    vals2 = [PM[m].get("poly_qTP2", np.nan) for m in metals]
    fig, ax = plt.subplots(figsize=(10.0, 4.2))
    ax.bar(x - w / 2, vals1, w, label="qHP (per 2 cages)", color="#2b8cbe", edgecolor="k", linewidth=0.4)
    ax.bar(x + w / 2, vals2, w, label="qTP2 (per cage)", color="#e6a020", edgecolor="k", linewidth=0.4)
    for xi, v in zip(x - w / 2, vals1):
        if np.isnan(v): ax.text(xi, 0.03, "x", ha="center", va="bottom", fontsize=8)
    for xi, v in zip(x + w / 2, vals2):
        if np.isnan(v): ax.text(xi, 0.03, "x", ha="center", va="bottom", fontsize=8)
    ax.axhline(0, color="k", lw=1)
    ax.set_xticks(x)
    ax.set_xticklabels(metals)
    ax.set_ylabel("change in polymerisation energy (eV)")
    ax.set_title("Effect of the 3d metal (and Cs) on network polymerisation")
    ax.legend(fontsize=8)
    ax.grid(True, axis="y", alpha=0.3)
    fig.tight_layout()
    fig.savefig(OUT / "fig3_polymerisation_3d.png", dpi=180)
    plt.close(fig)


def fig_spin():
    rows = []
    for m in ORDER:
        rr = [c for c in CASES if c["metal"] == m and c["kind"] == "iso" and c.get("usable")]
        if not rr:
            continue
        e0 = min(c["energy_sigma0"] for c in rr)
        pts = [(c.get("final_mag"), c["energy_sigma0"] - e0) for c in rr]
        rows.append((m, pts))
    fig, ax = plt.subplots(figsize=(7.2, 4.4))
    for i, (m, pts) in enumerate(rows):
        for mag, de in pts:
            ax.scatter(de, i, s=55, color="#2b8cbe" if de == 0 else "#e6a020",
                       edgecolor="k", linewidth=0.4, zorder=3)
            lab = ("%.0f" % (0.0 if abs(mag) < 0.05 else mag)) if mag is not None else "n/a"
            ax.annotate(lab, (de, i), textcoords="offset points", xytext=(5, 4), fontsize=7)
    ax.set_yticks(range(len(rows)))
    ax.set_yticklabels([r[0] for r in rows])
    ax.set_xlabel("energy relative to the lowest computed spin state (eV)")
    ax.set_title("Isolated M@C60: computed spin states (labels = final moment in uB)")
    ax.grid(True, axis="x", alpha=0.3)
    ax.set_xlim(-0.02, max([max(d for _, d in pts) for _, pts in rows]) * 1.15 + 0.02)
    fig.tight_layout()
    fig.savefig(OUT / "fig4_spin_states_3d.png", dpi=180)
    plt.close(fig)


if __name__ == "__main__":
    fig_convergence()
    fig_binding()
    fig_poly()
    fig_spin()
    print("wrote figures to", OUT)
