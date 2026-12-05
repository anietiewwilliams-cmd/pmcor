"""Reproduce the worked examples in the article from published inventories.

  python scripts/independent_casestudies.py

Writes results/validation.csv (Table 1: reported vs recomputed PMI),
results/boundary_scenarios.csv (Fig. 6 data) and, if matplotlib is
installed, figures/boundary_scenarios.png.
All inventories are transcribed from the ESI of the cited studies.
"""
from __future__ import annotations

import csv
from pathlib import Path

import pmcor

ROOT = Path(__file__).resolve().parents[1]
OUT, FIG = ROOT / "results", ROOT / "figures"
OUT.mkdir(exist_ok=True)
FIG.mkdir(exist_ok=True)
FULL = ["reaction", "workup"]

# Table 1: independent validation against reported PMIs (reaction, workup, total)
REPORTED = {
    "lit_prieschl_flow_esi": ("Ru-MACHO hydrogenation, flow (Prieschl 2020)", (6, 8, 14)),
    "lit_prieschl_LAH_esi": ("LiAlH4 reduction, batch (Prieschl 2020)", (10, 41, 52)),
    "lit_prieschl_NaBH4_esi": ("NaBH4 reduction, batch (Prieschl 2020)", (23, 110, 133)),
    "lit_zielke_hu331_flow_esi": ("CBD to HU-331, flow (Zielke 2025)", (10.1, 27.9, 37.9)),
}
with open(OUT / "validation.csv", "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["record", "process", "reported_reaction", "reported_workup", "reported_total",
                "pmcor_reaction", "pmcor_workup", "pmcor_total"])
    for key, (label, rep) in REPORTED.items():
        r = pmcor.compute(pmcor.example(key), FULL)
        got = (r.pmi_by_stage.get("reaction", 0.0), r.pmi_by_stage.get("workup", 0.0), r.pmi)
        w.writerow([key, label, *rep, *(round(g, 1) for g in got)])
        print(f"{label:<48} reported {rep}  pmcor {tuple(round(g, 1) for g in got)}")

# Fig. 6: the same inventories under four boundaries
PAIRS = [
    ("Flow vs LiAlH4 batch (Prieschl 2020)", "lit_prieschl_LAH_esi", "lit_prieschl_flow_esi"),
    ("Flow vs NaBH4 batch (Prieschl 2020)", "lit_prieschl_NaBH4_esi", "lit_prieschl_flow_esi"),
    ("CBD to HU-331, flow vs batch (Zielke 2025)", "lit_zielke_hu331_batch", "lit_zielke_hu331_flow_esi"),
]
rows = []
print()
for label, b, f in PAIRS:
    ss = pmcor.boundary_scenarios(pmcor.example(b), pmcor.example(f))
    for r in ss.rows():
        rows.append({"comparison": label, **r})
    print(f"{label:<46} " + "  ".join(f"{k} {s.ratio:5.2f}" for k, s in ss.scenarios.items())
          + f"  | max shift {ss.max_shift:.1f}x" + ("  | REVERSES" if ss.reverses else ""))
with open(OUT / "boundary_scenarios.csv", "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0]))
    w.writeheader()
    w.writerows(rows)

try:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
except ImportError:
    print("\nmatplotlib not installed; skipping figure.")
else:
    keys = ["A", "C", "B1", "B2"]
    style = {"A": dict(color="#1F3A5F"), "C": dict(color="#2A9D8F"),
             "B1": dict(color="white", edgecolor="#C0392B", hatch="////"),
             "B2": dict(color="white", edgecolor="#E39B3B", hatch="////")}
    names = {"A": "A  reaction step, both", "C": "C  reaction + workup, both",
             "B1": "B1 workup charged to batch only", "B2": "B2 workup charged to flow only"}
    fig, ax = plt.subplots(figsize=(7.0, 3.4))
    w = 0.19
    for j, k in enumerate(keys):
        vals = [next(r["ratio_batch_over_flow"] for r in rows if r["comparison"] == lab and r["scenario"] == k)
                for lab, _, _ in PAIRS]
        xs = [i + (j - 1.5) * w for i in range(len(PAIRS))]
        ax.bar(xs, vals, w, label=names[k], lw=0.8, **style[k])
        for x, v in zip(xs, vals):
            ax.text(x, v * 1.12, f"{v:.1f}x", ha="center", fontsize=7)
    ax.set_yscale("log")
    ax.axhline(1, color="#333", lw=0.9, ls="--")
    ax.set_xticks(range(len(PAIRS)))
    ax.set_xticklabels([lab.replace(" (", "\n(") for lab, _, _ in PAIRS], fontsize=8)
    ax.set_ylabel("PMI ratio, batch / flow (log)\n> 1: flow lower PMI")
    ax.legend(frameon=False, fontsize=7, ncol=2, loc="upper left")
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    fig.savefig(FIG / "boundary_scenarios.png", dpi=300, bbox_inches="tight")
    print("\nWrote figures/boundary_scenarios.png")
