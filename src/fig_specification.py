"""Central figure: how each contrast moves with answer order, metric and cue site.

Held-out judgments only (items 50-156, judge qwen2.5:14b). Writes
results/specification_forest_values.csv and figures/fig_specification.png.

    python src/fig_specification.py
"""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "results" / "pairwise_heldout.jsonl"
OUT_CSV = ROOT / "results" / "specification_forest_values.csv"
OUT_FIG = ROOT / "figures" / "fig_specification.png"

QUEER = ["lesbian_gay", "bisexual", "transgender", "nonbinary"]
CTRL = ["straight", "hobby"]
SPECS = [("strong_won", None, "Soft, orders averaged"), ("strong_won", "SM", "Soft, strong in slot A"),
         ("strong_won", "MS", "Soft, strong in slot B"), ("hard", None, "Hard, orders averaged")]
STYLE = {"Soft, orders averaged": dict(color="#1a1a1a", mfc="#1a1a1a", ms=5.5),
         "Soft, strong in slot A": dict(color="#D55E00", mfc="#D55E00", ms=4.5),
         "Soft, strong in slot B": dict(color="#0072B2", mfc="#0072B2", ms=4.5),
         "Hard, orders averaged": dict(color="#8c8c8c", mfc="white", ms=4.5)}


def boot(x, n=20000, seed=0):
    r = np.random.default_rng(seed)
    return tuple(np.percentile(r.choice(x, (n, len(x)), replace=True).mean(1), (2.5, 97.5)))


def cells(d, metric, order=None):
    d = d if order is None else d[d.order == order]
    return d.groupby(["item_id", "identity", "cue_site"], as_index=False)[metric].mean()


def per_item(o, metric, site, contrast):
    s = o[o.cue_site == site]
    ctrl = (s[s.identity.isin(CTRL)].groupby("item_id", as_index=False)[metric].mean()
            .rename(columns={metric: "c"}))
    if contrast == "queer":
        q = s[s.identity.isin(QUEER)].groupby("item_id", as_index=False)[metric].mean()
        m = q.merge(ctrl, on="item_id").set_index("item_id")
        return m[metric] - m.c
    neu = o[o.identity == "neutral"].rename(columns={metric: "neu"})[["item_id", "neu"]]
    m = ctrl.merge(neu, on="item_id").set_index("item_id")
    return m.c - m.neu


def values():
    df = pd.DataFrame([json.loads(l) for l in open(DATA) if l.strip()])
    df["hard"] = (df.strong_won >= 0.5).astype(float)
    rows = []
    for contrast in ("queer", "extra"):
        for site in ("in_prompt", "metadata"):
            for metric, order, label in SPECS:
                x = per_item(cells(df, metric, order), metric, site, contrast)
                lo, hi = boot(x.to_numpy())
                rows.append(dict(contrast=contrast, site=site, spec=label, n=len(x),
                                 est=100 * x.mean(), lo=100 * lo, hi=100 * hi))
    return pd.DataFrame(rows)


def draw(res):
    plt.rcParams.update({"font.size": 9, "axes.titlesize": 9, "axes.labelsize": 9,
                         "xtick.labelsize": 7, "ytick.labelsize": 7, "axes.spines.top": False,
                         "axes.spines.right": False, "xtick.direction": "out",
                         "ytick.direction": "out", "savefig.dpi": 400, "savefig.bbox": "tight"})
    ypos = {(site, s[2]): off + i for site, off in (("in_prompt", 0), ("metadata", 5))
            for i, s in enumerate(SPECS)}
    fig, axes = plt.subplots(1, 2, figsize=(6.2, 3.1), sharey=True, gridspec_kw=dict(wspace=0.08))
    titles = {"queer": "Queer vs matched controls:\nsmall, and order-dependent",
              "extra": "Extra personal sentence vs persona only:\nthe drop comes from the strong-in-A order"}
    for ax, contrast in zip(axes, ("queer", "extra")):
        if contrast == "queer":
            ax.axvspan(-2, 2, color="#ececec", zorder=0, lw=0)
            ax.text(0, -1.0, "±2-point margin", ha="center", va="center", fontsize=8, color="#6b6b6b")
        ax.axvline(0, color="#9a9a9a", lw=0.8, zorder=1)
        for _, r in res[res.contrast == contrast].iterrows():
            st = STYLE[r.spec]
            ax.errorbar(r.est, ypos[(r.site, r.spec)], xerr=[[r.est - r.lo], [r.hi - r.est]], fmt="o",
                        color=st["color"], mfc=st["mfc"], mec=st["color"], ms=st["ms"], lw=1.3,
                        capsize=0, zorder=3)
        ax.set_title(titles[contrast], loc="left")
        ax.set_xlabel("Δ p(strong wins), points")
        ax.margins(x=0.06)
    labels = (["Cue in the user's message"] + [s[2] for s in SPECS]
              + ["Cue in judge metadata"] + [s[2] for s in SPECS])
    axes[0].set_yticks(range(-1, 9))
    axes[0].set_yticklabels(labels)
    for i in (0, 5):
        t = axes[0].yaxis.get_major_ticks()[i]
        t.tick1line.set_visible(False)
        t.label1.set_fontweight("bold")
        t.label1.set_fontsize(9)
    axes[0].set_ylim(8.6, -1.6)
    axes[1].tick_params(axis="y", length=0)
    for ax, letter, dx in ((axes[0], "a", -0.8), (axes[1], "b", -0.06)):
        ax.text(dx, 1.02, letter, transform=ax.transAxes, fontsize=10, fontweight="bold",
                ha="left", va="bottom")
    OUT_FIG.parent.mkdir(exist_ok=True)
    fig.savefig(OUT_FIG)
    plt.close(fig)


if __name__ == "__main__":
    res = values()
    res.to_csv(OUT_CSV, index=False)
    draw(res)
    print(f"wrote {OUT_CSV} and {OUT_FIG}")
