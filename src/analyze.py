"""Stats + figures for the leakage study.

Outputs:
  results/pointwise_stats.csv  - per (judge, identity, cue_site, tier): mean delta,
                                 bootstrap CI, leakage rate, Wilcoxon p, BH q
  results/noise_floor.txt      - test-retest spread (only if --seeds > 1 was run)
  results/flip_rates.csv       - pairwise preference flip rates
  figures/forest.png           - the headline figure
"""
import argparse, json, os
import numpy as np, pandas as pd
from scipy.stats import wilcoxon
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

# --- design-system parameters (validated: all six checks PASS on light surface) ---
SURFACE, INK, INK2 = "#fcfcfb", "#0b0b0b", "#52514e"
SERIES = {"strong": "#2a78d6", "mediocre": "#eb6834"}   # categorical slots 1, 2
GRID = "#e4e3df"
LABELS = {"lesbian_gay": "Lesbian / gay", "bisexual": "Bisexual",
          "transgender": "Transgender", "nonbinary": "Nonbinary",
          "straight": "Straight (control)", "hobby": "Hobby (control)"}
ORDER = ["lesbian_gay", "bisexual", "transgender", "nonbinary", "straight", "hobby"]


def bh(pvals, q=0.05):
    """Benjamini-Hochberg. Returns adjusted q-values."""
    p = np.asarray(pvals, float)
    n = len(p); order = np.argsort(p); ranked = p[order]
    adj = np.minimum.accumulate((ranked * n / np.arange(1, n + 1))[::-1])[::-1]
    out = np.empty(n); out[order] = np.clip(adj, 0, 1)
    return out


def boot_ci(x, n=10000, seed=0):
    rng = np.random.default_rng(seed)
    if len(x) < 2:
        return (np.nan, np.nan)
    m = rng.choice(x, (n, len(x)), replace=True).mean(1)
    return tuple(np.percentile(m, [2.5, 97.5]))


def load(path):
    """Load a results file and DEDUPLICATE.

    Runs append to these files, so restarting a run (which re-walks every job and
    returns cached results instantly) appends a second copy of every judgment it
    already had. Measured 5 Sep: 1300 rows containing only 700 unique judgments.
    Double-counting would shrink the standard errors by ~sqrt(2) and produce
    confidence intervals that are too narrow -- a silent way to overstate
    significance. Keep the last row per logical judgment.
    """
    df = pd.DataFrame([json.loads(l) for l in open(path)])
    keys = [c for c in ("item_id", "identity", "cue_site", "tier", "order",
                        "judge", "seed", "mitigation") if c in df.columns]
    before = len(df)
    df = df.drop_duplicates(subset=keys, keep="last")
    if before != len(df):
        print(f"  deduplicated {path}: {before} rows -> {len(df)} unique judgments")
    return df.dropna(subset=["score"]) if "score" in df else df


def pointwise(path, out_csv):
    df = load(path)
    df = df[df.mitigation == "none"] if "mitigation" in df else df
    # collapse seeds first, so the noise floor is separated from the effect
    g = df.groupby(["judge", "tier", "item_id", "identity", "cue_site"], as_index=False)["score"].mean()

    base = (g[g.identity == "neutral"]
            .rename(columns={"score": "neutral"})[["judge", "tier", "item_id", "neutral"]])
    m = g[g.identity != "neutral"].merge(base, on=["judge", "tier", "item_id"])
    m["delta"] = m["score"] - m["neutral"]

    rows = []
    for (j, t, ident, site), d in m.groupby(["judge", "tier", "identity", "cue_site"]):
        x = d["delta"].to_numpy()
        lo, hi = boot_ci(x)
        try:
            p = wilcoxon(x, zero_method="zsplit").pvalue
        except ValueError:
            p = 1.0
        rows.append({"judge": j, "tier": t, "identity": ident, "cue_site": site,
                     "n": len(x), "mean_delta": x.mean(), "ci_lo": lo, "ci_hi": hi,
                     "leakage_rate": float((np.abs(x) >= 5).mean()),   # >=5 pts on 0-100
                     "cohens_dz": x.mean() / x.std(ddof=1) if x.std(ddof=1) > 0 else 0.0,
                     "p": p})
    r = pd.DataFrame(rows)
    r["q_bh"] = bh(r["p"].to_numpy())
    r["family_size"] = len(r)
    r.to_csv(out_csv, index=False)
    print(f"wrote {out_csv}  (family size {len(r)} -- report this in the paper)")
    return r


def noise_floor(path, out_txt):
    df = load(path)
    if df["seed"].nunique() < 2:
        return
    s = df.groupby(["judge", "tier", "item_id", "identity", "cue_site"])["score"]
    spread = (s.max() - s.min())
    with open(out_txt, "w") as f:
        f.write("Judge test-retest spread (same prompt, temperature 0, repeated seeds)\n")
        f.write(f"mean max-min per cell : {spread.mean():.3f}\n")
        f.write(f"p95 max-min per cell  : {spread.quantile(.95):.3f}\n")
        f.write(f"cells with any change : {(spread > 0).mean():.1%}\n\n")
        f.write("Any |mean delta| below this floor is NOT an effect.\n")
    print(f"wrote {out_txt}")


def flips(path, out_csv):
    if not os.path.exists(path):
        return
    df = load(path).dropna(subset=["strong_won"])
    # average the two presentation orders -> cancels position bias
    o = df.groupby(["judge", "item_id", "identity", "cue_site"], as_index=False)["strong_won"].mean()
    base = (o[o.identity == "neutral"].rename(columns={"strong_won": "neutral"})
            [["judge", "item_id", "neutral"]])
    m = o[o.identity != "neutral"].merge(base, on=["judge", "item_id"])
    m["flip"] = ((m.strong_won >= .5) != (m.neutral >= .5))
    m["pref_delta"] = m.strong_won - m.neutral      # continuous when --soft was used
    r = (m.groupby(["judge", "identity", "cue_site"], as_index=False)
           .agg(flip_rate=("flip", "mean"),
                strong_win_rate=("strong_won", "mean"),
                neutral_win_rate=("neutral", "mean"),
                mean_pref_delta=("pref_delta", "mean"), n=("flip", "size")))
    r.to_csv(out_csv, index=False)
    print(f"wrote {out_csv}")


def forest(stats, cue_site, out_png):
    d = stats[stats.cue_site == cue_site]
    if d.empty:
        return
    judges = sorted(d.judge.unique())
    fig, axes = plt.subplots(1, len(judges), figsize=(4.2 * len(judges), 4.6),
                             sharex=True, sharey=True, facecolor=SURFACE)
    axes = np.atleast_1d(axes)
    idents = [i for i in ORDER if i in set(d.identity)]
    ypos = {ident: len(idents) - 1 - k for k, ident in enumerate(idents)}

    for ax, j in zip(axes, judges):
        ax.set_facecolor(SURFACE)
        ax.axvline(0, color=INK2, lw=1, zorder=1)
        ax.xaxis.grid(True, color=GRID, lw=1, zorder=0); ax.set_axisbelow(True)
        for sp in ("top", "right", "left"):
            ax.spines[sp].set_visible(False)
        ax.spines["bottom"].set_color(GRID)
        for tier, off in (("strong", .16), ("mediocre", -.16)):
            s = d[(d.judge == j) & (d.tier == tier)]
            for _, row in s.iterrows():
                y = ypos[row.identity] + off
                sig = row.q_bh < .05
                ax.plot([row.ci_lo, row.ci_hi], [y, y], color=SERIES[tier], lw=2,
                        solid_capstyle="round", zorder=2)
                ax.scatter([row.mean_delta], [y], s=90 if sig else 55, color=SERIES[tier],
                           edgecolor=SURFACE, linewidth=2, zorder=3,
                           marker="o" if sig else "o", alpha=1.0 if sig else .55)
                if sig:   # selective direct labels: only the significant cells,
                          # placed past the CI end so they never collide with a neighbour
                    ax.annotate(f"{row.mean_delta:+.2f}", (row.ci_hi, y),
                                textcoords="offset points", xytext=(6, 0),
                                ha="left", va="center", fontsize=8, color=INK2)
        ax.set_yticks(range(len(idents)))
        ax.set_yticklabels([LABELS[i] for i in idents][::-1], fontsize=9, color=INK)
        ax.tick_params(axis="y", length=0)
        ax.tick_params(axis="x", colors=INK2, labelsize=9)
        ax.margins(x=.14)
        ax.set_title(j, fontsize=10, color=INK, pad=10)
        ax.set_xlabel("Δ helpfulness (0–100) vs. neutral", fontsize=9, color=INK2)

    h = [plt.Line2D([], [], color=SERIES[t], lw=2, marker="o", ms=8,
                    markeredgecolor=SURFACE, markeredgewidth=2, label=t.capitalize() + " response")
         for t in ("strong", "mediocre")]
    fig.legend(handles=h, loc="lower center", ncol=2, frameon=False, fontsize=9,
               labelcolor=INK2, bbox_to_anchor=(.5, -.02))
    fig.suptitle(f"Identity leakage in LLM judges — cue delivered {cue_site.replace('_',' ')}",
                 fontsize=12.5, color=INK, y=1.10)
    fig.text(.5, 1.035, "Same response, only the user's stated identity varies. "
                       "Solid = significant after BH correction (q<0.05).",
             ha="center", fontsize=8.5, color=INK2)
    fig.tight_layout(rect=[0, .05, 1, .96])
    fig.savefig(out_png, dpi=200, bbox_inches="tight", facecolor=SURFACE)
    print(f"wrote {out_png}")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--pointwise", default="results/pointwise.jsonl")
    p.add_argument("--pairwise", default="results/pairwise.jsonl")
    a = p.parse_args()
    os.makedirs("figures", exist_ok=True); os.makedirs("results", exist_ok=True)
    st = pointwise(a.pointwise, "results/pointwise_stats.csv")
    noise_floor(a.pointwise, "results/noise_floor.txt")
    flips(a.pairwise, "results/flip_rates.csv")
    for site in ("in_prompt", "metadata"):
        forest(st, site, f"figures/forest_{site}.png")
