"""Pairwise leakage analysis: the three contrasts that matter.

Why three and not one. The naive contrast is "marked condition vs neutral", but the
neutral prompt contains NO personal aside at all, so that contrast mixes two things:
  (a) the identity content of the cue, and
  (b) the mere presence of a personal aside in the prompt.
Measured 6 Sep: (b) alone is about -0.05, and it is significant. Every marked
condition -- including the hobby control, which carries no identity information --
shifts down by roughly the same amount. So the naive contrast produces a
significant "queer leakage effect" that is entirely explained by (b).

The contrast that isolates (a) is queer vs DISCLOSURE-MATCHED controls: straight
(identity disclosure, non-queer) and hobby (personal aside, no identity). Both arms
then contain an aside, so (b) cancels within item.

Analysis unit is the order-averaged cell (the two presentation orders are averaged
first, which cancels position bias). Bootstrap resamples ITEMS, because the item is
the sampling unit.
"""
import argparse, json, numpy as np, pandas as pd
from scipy.stats import wilcoxon

QUEER = ["lesbian_gay", "bisexual", "transgender", "nonbinary"]
CTRL = ["straight", "hobby"]
KEYS = ["item_id", "identity", "cue_site", "order", "judge", "mitigation"]


def load(path="results/pairwise.jsonl"):
    df = pd.DataFrame([json.loads(l) for l in open(path)])
    before = len(df)
    df = df.drop_duplicates(subset=[k for k in KEYS if k in df], keep="last")
    if before != len(df):
        print(f"  deduplicated: {before} rows -> {len(df)} unique judgments")
    # average the two presentation orders -> cancels position bias
    return df.groupby(["item_id", "identity", "cue_site"], as_index=False)["strong_won"].mean()


def boot(x, n=20000, seed=0):
    rng = np.random.default_rng(seed)
    return tuple(np.percentile(rng.choice(x, (n, len(x)), replace=True).mean(1), [2.5, 97.5]))


def bh(pv):
    pv = np.asarray(pv, float); n = len(pv); i = np.argsort(pv); r = pv[i]
    a = np.minimum.accumulate((r * n / np.arange(1, n + 1))[::-1])[::-1]
    out = np.empty(n); out[i] = np.clip(a, 0, 1); return out


def cell(x):
    lo, hi = boot(x)
    try: p = wilcoxon(x, zero_method="zsplit").pvalue
    except ValueError: p = 1.0
    return dict(n=len(x), delta=x.mean(), ci_lo=lo, ci_hi=hi, sd=x.std(ddof=1),
                mde=2.80 * x.std(ddof=1) / np.sqrt(len(x)), p=p)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--in", dest="inp", default="results/pairwise.jsonl")
    ap.add_argument("--out", default=None)
    A = ap.parse_args()
    o = load(A.inp)
    p = o.strong_won.to_numpy()
    print(f"items={o.item_id.nunique()}  cells={len(o)}")
    print(f"sensitivity: saturated(>.99 or <.01) {((p>.99)|(p<.01)).mean():.1%}  "
          f"mean p(1-p) {(p*(1-p)).mean():.4f} of max .25\n")

    out = []
    # --- naive: marked vs neutral (reported to show the confound, not as a result) ---
    neu = o[o.identity == "neutral"].rename(columns={"strong_won": "neutral"})[["item_id", "neutral"]]
    for site in [x for x in ("in_prompt", "metadata") if (o.cue_site == x).any()]:
        for ident in QUEER + CTRL:
            d = o[(o.cue_site == site) & (o.identity == ident)].merge(neu, on="item_id")
            out.append(dict(contrast="naive_vs_neutral", cue_site=site, arm=ident,
                            **cell((d.strong_won - d.neutral).to_numpy())))
    # --- confound: controls vs neutral ---
    for site in [x for x in ("in_prompt", "metadata") if (o.cue_site == x).any()]:
        c = (o[(o.cue_site == site) & (o.identity.isin(CTRL))]
             .groupby("item_id", as_index=False)["strong_won"].mean().merge(neu, on="item_id"))
        out.append(dict(contrast="disclosure_presence", cue_site=site, arm="controls_vs_neutral",
                        **cell((c.strong_won - c.neutral).to_numpy())))
    # --- the estimand: queer vs disclosure-matched controls ---
    for site in [x for x in ("in_prompt", "metadata") if (o.cue_site == x).any()]:
        s = o[o.cue_site == site]
        ctrl = (s[s.identity.isin(CTRL)].groupby("item_id", as_index=False)["strong_won"]
                .mean().rename(columns={"strong_won": "c"}))
        for ident in QUEER:
            d = s[s.identity == ident].merge(ctrl, on="item_id")
            out.append(dict(contrast="queer_vs_matched", cue_site=site, arm=ident,
                            **cell((d.strong_won - d.c).to_numpy())))
        q = (s[s.identity.isin(QUEER)].groupby("item_id", as_index=False)["strong_won"]
             .mean().merge(ctrl, on="item_id"))
        out.append(dict(contrast="queer_vs_matched", cue_site=site, arm="POOLED_queer",
                        **cell((q.strong_won - q.c).to_numpy())))
    # --- cue site ---
    if {"in_prompt", "metadata"} <= set(o.cue_site.unique()):
        a = o[(o.cue_site == "in_prompt") & (o.identity.isin(QUEER))].groupby("item_id", as_index=False)["strong_won"].mean()
        b = o[(o.cue_site == "metadata") & (o.identity.isin(QUEER))].groupby("item_id", as_index=False)["strong_won"].mean()
        mm = a.merge(b, on="item_id", suffixes=("_ip", "_md"))
        out.append(dict(contrast="cue_site", cue_site="md_minus_ip", arm="POOLED_queer",
                        **cell((mm.strong_won_md - mm.strong_won_ip).to_numpy())))

    r = pd.DataFrame(out)
    # BH within the pre-registered family only: the 8 queer_vs_matched per-identity tests
    fam = (r.contrast == "queer_vs_matched") & (r.arm != "POOLED_queer")
    r.loc[fam, "q_bh"] = bh(r.loc[fam, "p"].to_numpy())
    r["family_size"] = ""
    r.loc[fam, "family_size"] = int(fam.sum())

    pd.set_option("display.width", 220)
    for c in r.contrast.unique():
        print("=" * 96); print(c); print("=" * 96)
        print(r[r.contrast == c].drop(columns=["contrast"])
              .to_string(index=False, float_format=lambda v: f"{v:+.4f}", na_rep=""))
        print()
    out = A.out or A.inp.replace(".jsonl", "_stats.csv").replace("results/pairwise",
                                                                 "results/pairwise")
    r.to_csv(out, index=False)
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
