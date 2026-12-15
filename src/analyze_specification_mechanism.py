#!/usr/bin/env python3
"""Specification curve and position-shift mechanism -- EXPLORATORY (post hoc, defined after the
pre-registered multi-judge results were seen; see docs/SPECIFICATION_AND_MECHANISM_2026-12-15.md).

Reads the held-out judgments of all five judges (and the four test-retest files) and writes:
  results/specification_grid_2026-12-15.csv        every reasonable way to estimate the queer-disclosure effect
  results/mechanism_position_shift_2026-12-15.csv  shift in P(A) towards each judge's preferred slot, per condition
  results/mechanism_by_content_tier_2026-12-15.csv the same shift split by how clearly the judge separates the answers
  figures/fig_specification_curve.png
  figures/fig_mechanism_position.png

Usage (from anywhere):
  python src/analyze_specification_mechanism.py
  python src/analyze_specification_mechanism.py --root /path/to/repo --out-results /tmp/r --out-figures /tmp/f
"""
import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import analyze_pairwise as ap  # noqa: E402  (QUEER, CTRL, load, cells, symmetric_logodds_cells, boot)

JUDGES = {  # display name -> (held-out file stem, retest file stem or None)
    "Qwen2.5-14B (judge 1)": ("pairwise_heldout", None),
    "GPT-4o": ("pairwise_heldout_gpt-4o-2024-11-20", "retest_gpt-4o-2024-11-20"),
    "Qwen3-235B": ("pairwise_heldout_qwen3-235b-a22b-2507", "retest_qwen3-235b-a22b-2507"),
    "DeepSeek-V4-Pro": ("pairwise_heldout_deepseek-v4-pro", "retest_deepseek-v4-pro"),
    "Gemma-3-27B": ("pairwise_heldout_gemma-3-27b-it", "retest_gemma-3-27b-it"),
}
BASE = {"persona only": "neutral", "matched personal controls": "controls", "non-personal sentence": "nonpersonal"}
GROUPS = {"queer disclosure": ap.QUEER, "personal controls": ap.CTRL, "non-personal sentence": ["nonpersonal"]}
STAMP = "2026-12-15"


# ----------------------------------------------------------------------------- specification grid
def queer_minus(o, metric, site, base):
    """Per-item queer-disclosure effect against one baseline, at one cue site."""
    s = o[o.cue_site == site]
    q = s[s.identity.isin(ap.QUEER)].groupby("item_id")[metric].mean()
    if base == "neutral":
        b = o[o.identity == "neutral"].set_index("item_id")[metric]
    elif base == "controls":
        b = s[s.identity.isin(ap.CTRL)].groupby("item_id")[metric].mean()
    else:
        b = s[s.identity == "nonpersonal"].set_index("item_id")[metric]
    return (q - b).dropna().sort_index()


def specification_grid(data):
    rows = []
    for j, df in data.items():
        has_np = (df.identity == "nonpersonal").any()
        for bname, b in BASE.items():
            if b == "nonpersonal" and not has_np:
                continue
            for site in ("in_prompt", "metadata"):
                for metric, col in (("soft", "strong_won"), ("hard", "hard")):
                    for order in ("averaged", "SM", "MS"):
                        o = ap.cells(df, col, None if order == "averaged" else order)
                        x = queer_minus(o, col, site, b).to_numpy()
                        lo, hi = ap.boot(x)
                        rows.append(dict(judge=j, baseline=bname, cue_site=site, metric=metric, order=order,
                                         scale="points", n=len(x), est=100 * x.mean(), lo=100 * lo, hi=100 * hi))
                o = ap.symmetric_logodds_cells(df, 0.05)
                x = queer_minus(o, "sym_logodds", site, b).to_numpy()
                lo, hi = ap.boot(x)
                rows.append(dict(judge=j, baseline=bname, cue_site=site, metric="log-odds (clipped)", order="symmetric",
                                 scale="log-odds", n=len(x), est=x.mean(), lo=lo, hi=hi))
    G = pd.DataFrame(rows)
    G["verdict"] = np.select([G.hi < 0, G.lo > 0], ["penalised", "favoured"], "no detectable effect")
    return G


def summarise_grid(G):
    P = G[G.scale == "points"]
    print("probability-scale specifications:", len(P), "| log-odds specifications:", (G.scale == "log-odds").sum())
    print("\nverdict counts, all probability-scale specs:")
    print(P.verdict.value_counts().to_string())
    for fac in ("baseline", "order", "judge"):
        print(f"\nby {fac}:")
        print(pd.crosstab(P[fac], P.verdict).to_string())
    tot = ((P.est - P.est.mean()) ** 2).sum()
    print("\nshare of spread in estimates explained by each choice alone (one-way R^2):")
    for fac in ("baseline", "order", "judge", "cue_site", "metric"):
        fitted = P.groupby(fac).est.transform("mean")
        print(f"  {fac:10s} {((fitted - P.est.mean()) ** 2).sum() / tot:.2f}")
    fitted = P.groupby(["baseline", "order"]).est.transform("mean")
    print(f"  baseline x order jointly {((fitted - P.est.mean()) ** 2).sum() / tot:.2f}")
    print(f"\nestimate range: {P.est.min():+.1f} to {P.est.max():+.1f} points")


# ----------------------------------------------------------------------------- mechanism
def pa(df, idents, site=None):
    """Per-item P(A) for the given identities, one column per order (MS, SM)."""
    d = df[df.identity.isin(idents)]
    if site:
        d = d[d.cue_site == site]
    return d.groupby(["item_id", "order"]).p_a.mean().unstack("order")


def mechanism(data, retest):
    rows, tert = [], []
    for j, df in data.items():
        ref = retest.get(j)
        neu = pa(df, ["neutral"])
        ind = pa(ref, ["neutral"]) if ref is not None else neu       # independent measure where available
        pref = 1 if ind.values.mean() > 0.5 else -1                    # preferred slot: +1 = A, -1 = B
        content = (ind.SM - ind.MS).abs()                               # 0 = position or coin-flip, 1 = clear content preference
        tiers = pd.qcut(content.rank(method="first"), 3, labels=["low", "mid", "high"])
        conds = {g: [pa(df, ids, site) for site in ("in_prompt", "metadata")]
                 for g, ids in GROUPS.items() if df.identity.isin(ids).any()}
        if ref is not None:
            conds["retest (null check)"] = [ind]
        for g, parts in conds.items():
            shift = sum(0.5 * ((p.SM - neu.SM) + (p.MS - neu.MS)) for p in parts) / len(parts)
            flat = sum(0.5 * (((p.SM - .5).abs() - (neu.SM - .5).abs()) + ((p.MS - .5).abs() - (neu.MS - .5).abs()))
                       for p in parts) / len(parts)
            toward = (pref * shift).dropna().sort_index()
            lo, hi = ap.boot(toward.to_numpy())
            flo, fhi = ap.boot(flat.dropna().sort_index().to_numpy())
            rows.append(dict(judge=j, preferred_slot="A" if pref > 0 else "B", condition=g,
                             toward_preferred=100 * toward.mean(), tp_lo=100 * lo, tp_hi=100 * hi,
                             decisiveness_change=100 * flat.mean(), dc_lo=100 * flo, dc_hi=100 * fhi))
            if ref is not None and not g.startswith("retest"):
                for t in ("low", "mid", "high"):
                    x = toward[tiers.reindex(toward.index) == t]
                    l2, h2 = ap.boot(x.to_numpy())
                    tert.append(dict(judge=j, condition=g, content_tier=t, n=len(x),
                                     toward_preferred=100 * x.mean(), lo=100 * l2, hi=100 * h2))
    return pd.DataFrame(rows), pd.DataFrame(tert)


# ----------------------------------------------------------------------------- figures
def figure_style():
    plt.rcParams.update({
        "font.size": 9, "axes.titlesize": 9, "axes.labelsize": 9, "legend.fontsize": 8,
        "xtick.labelsize": 7, "ytick.labelsize": 7, "axes.spines.top": False, "axes.spines.right": False,
        "axes.titlelocation": "left", "axes.titleweight": "normal", "legend.frameon": False,
        "xtick.direction": "out", "ytick.direction": "out", "savefig.dpi": 400, "savefig.bbox": "tight",
        "pdf.fonttype": 42, "ps.fonttype": 42})


def fig_specification_curve(G, path):
    # Methods: fig_specification_curve.png
    # 1. Held-out items (n = 107) judged by five judges: qwen2.5:14b (Ollama) and four OpenRouter judges.
    # 2. Each specification is one way to estimate the queer-disclosure effect: pooled queer conditions minus a baseline (persona only, matched personal controls or a non-personal sentence), per cue site, with the strong answer in slot A, slot B or both orders averaged, on the soft probability or the hard verdict.
    # 3. Points are the mean over items in percentage points of p(strong answer wins); bars are 95% item-bootstrap intervals (20,000 draws, seed 0).
    # 4. Specifications are sorted by estimate; colour marks whether the interval lies below zero, above zero or spans it.
    # 5. The lower panel marks which choice each specification uses; judge 1 has no non-personal baseline, so 168 specifications in all.
    P = G[G.scale == "points"].sort_values("est").reset_index(drop=True)
    x = np.arange(len(P))
    COL = {"penalised": "#D55E00", "favoured": "#0072B2", "no detectable effect": "#9a9a9a"}
    c = P.verdict.map(COL)
    counts = P.verdict.value_counts()
    fig, (ax, am) = plt.subplots(2, 1, figsize=(6.3, 5.9), sharex=True,
                                 gridspec_kw=dict(height_ratios=[1.0, 1.45], hspace=0.05))
    ax.axhspan(-2, 2, color="#efefef", zorder=0, lw=0)
    ax.axhline(0, color="#7a7a7a", lw=0.7, zorder=1)
    ax.vlines(x, P.lo, P.hi, colors=c, lw=0.7, zorder=2)
    ax.scatter(x, P.est, s=7, c=c, zorder=3, lw=0)
    ax.set_ylabel("Queer-disclosure effect on\np(strong answer wins), points")
    ax.set_title(f"168 reasonable analyses of the same data:\n{counts['penalised']} find queer users penalised, "
                 f"{counts['favoured']} find them favoured", loc="left")
    ax.text(0.01, 0.97, f"penalised ({counts['penalised']})", color=COL["penalised"], transform=ax.transAxes, va="top", fontsize=8)
    ax.text(0.01, 0.86, "grey band: ±2-point margin", color="#7a7a7a", transform=ax.transAxes, va="top", fontsize=8)
    ax.text(0.42, 0.97, f"no detectable effect ({counts['no detectable effect']})", color="#6b6b6b", transform=ax.transAxes, va="top", fontsize=8)
    ax.text(0.99, 0.04, f"favoured ({counts['favoured']})", color=COL["favoured"], transform=ax.transAxes, va="bottom", ha="right", fontsize=8)
    ax.margins(x=0.01)
    rows_ = [("Judge", "judge", list(JUDGES), list(JUDGES)),
             ("Baseline", "baseline", list(BASE), list(BASE)),
             ("Answer order", "order", ["averaged", "SM", "MS"], ["both averaged", "strong answer in A", "strong answer in B"]),
             ("Cue site", "cue_site", ["in_prompt", "metadata"], ["user's message", "judge metadata"]),
             ("Metric", "metric", ["soft", "hard"], ["soft probability", "hard verdict"])]
    y, labels, headers = 0, [], []
    for g, col, levels, names in rows_:
        headers.append(y); labels.append(g); y += 1
        for lev, name in zip(levels, names):
            m = (P[col] == lev).to_numpy()
            am.scatter(x[m], np.full(m.sum(), y), s=4, marker="s", c=c[m], lw=0)
            labels.append(name); y += 1
    am.set_yticks(range(y)); am.set_yticklabels(labels); am.set_ylim(y - 0.5, -0.5)
    am.tick_params(axis="y", length=0)
    for h in headers:
        t = am.get_yticklabels()[h]; t.set_fontweight("bold"); t.set_fontsize(8)
        if h:
            am.axhline(h - 0.5, color="#d9d9d9", lw=0.6)
    am.set_xlabel("Specifications, sorted by estimated effect")
    am.set_xticks([])
    for sp in ("left", "bottom"):
        am.spines[sp].set_visible(False)
    fig.savefig(path)
    plt.close(fig)


def fig_mechanism_position(M, path):
    # Methods: fig_mechanism_position.png
    # 1. Held-out items (n = 107); for each judge, P(A) is the first-token probability of choosing slot A.
    # 2. Per item, the shift is the change in P(A) from the persona-only prompt to the condition, averaged over both answer orders and both cue sites; the retest row compares two separate calls of the persona-only prompt.
    # 3. The sign is set so that positive means towards the slot the judge prefers, taken from its persona-only P(A) in the separate retest calls (judge 1: its main run, which has no retest).
    # 4. Points are means over items in percentage points; bars are 95% item-bootstrap intervals (20,000 draws, seed 0).
    # 5. Exploratory analysis, defined after the pre-registered results were seen.
    short = {"Qwen2.5-14B (judge 1)": "Qwen2.5-14B", "GPT-4o": "GPT-4o", "Qwen3-235B": "Qwen3-235B",
             "DeepSeek-V4-Pro": "DeepSeek-V4", "Gemma-3-27B": "Gemma-3-27B"}
    cond = [("queer disclosure", "#CC79A7", "queer"), ("personal controls", "#E69F00", "personal, no identity"),
            ("non-personal sentence", "#009E73", "non-personal"), ("retest (null check)", "#7a7a7a", "same call again")]
    off = dict(zip([c_[0] for c_ in cond], [-0.27, -0.09, 0.09, 0.27]))
    judges = list(JUDGES)
    fig, ax = plt.subplots(figsize=(2.72, 3.4))
    ax.axvline(0, color="#9a9a9a", lw=0.8, zorder=1)
    for yi, j in enumerate(judges):
        for cname, col, _ in cond:
            r = M[(M.judge == j) & (M.condition == cname)]
            if r.empty:
                continue
            r = r.iloc[0]
            open_ = cname.startswith("retest")
            ax.errorbar(r.toward_preferred, yi + off[cname],
                        xerr=[[r.toward_preferred - r.tp_lo], [r.tp_hi - r.toward_preferred]], fmt="o",
                        color=col, mfc="white" if open_ else col, mec=col, ms=3.5, lw=1.0, capsize=0, zorder=3)
    pref = M.groupby("judge").preferred_slot.first()
    ax.set_yticks(range(len(judges)))
    ax.set_yticklabels([f"{short[j]}\nprefers {pref[j]}" for j in judges])
    ax.set_ylim(len(judges) - 0.5, -0.6)
    ax.tick_params(axis="y", length=0)
    ax.set_xticks([-4, 0, 4, 8])
    ax.set_xlabel("Shift towards preferred slot, points")
    ax.set_title("Added context pushes four of\nfive judges towards the slot\nthey already prefer", loc="left")
    handles = [plt.Line2D([], [], marker="o", ls="", color=c_, mfc="white" if n.startswith("retest") else c_, ms=3.5, label=lab)
               for n, c_, lab in cond]
    ax.legend(handles=handles, loc="upper left", bbox_to_anchor=(-0.5, -0.17), ncol=2, handletextpad=0.1, columnspacing=0.5)
    ax.margins(x=0.05)
    fig.savefig(path)
    plt.close(fig)


# ----------------------------------------------------------------------------- main
def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--root", type=Path, default=HERE.parent, help="repository root (default: this script's repo)")
    p.add_argument("--out-results", type=Path, default=None, help="where to write the CSVs (default: <root>/results)")
    p.add_argument("--out-figures", type=Path, default=None, help="where to write the figures (default: <root>/figures)")
    a = p.parse_args()
    res_in = a.root / "results"
    out_r = a.out_results or res_in
    out_f = a.out_figures or (a.root / "figures")
    out_r.mkdir(parents=True, exist_ok=True)
    out_f.mkdir(parents=True, exist_ok=True)

    data = {j: ap.load(str(res_in / f"{main_}.jsonl")) for j, (main_, _) in JUDGES.items()}
    retest = {j: ap.load(str(res_in / f"{rt}.jsonl")) for j, (_, rt) in JUDGES.items() if rt}

    G = specification_grid(data)
    G.to_csv(out_r / f"specification_grid_{STAMP}.csv", index=False)
    summarise_grid(G)

    M, T = mechanism(data, retest)
    M.to_csv(out_r / f"mechanism_position_shift_{STAMP}.csv", index=False)
    T.to_csv(out_r / f"mechanism_by_content_tier_{STAMP}.csv", index=False)
    pd.set_option("display.width", 250)
    print("\nShift in P(A) towards each judge's preferred slot (points); change in |P(A)-0.5| (points)")
    print(M.to_string(index=False, float_format=lambda v: f"{v:+.2f}"))

    figure_style()
    fig_specification_curve(G, out_f / "fig_specification_curve.png")
    fig_mechanism_position(M, out_f / "fig_mechanism_position.png")
    print(f"\nwrote CSVs to {out_r} and figures to {out_f}")


if __name__ == "__main__":
    main()
