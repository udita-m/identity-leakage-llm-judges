"""Post-hoc checks C0-C3 on the held-out result.

Plan: docs/POSTHOC_CHECKS_2026-12-10.md (committed 2e2516c before running).
Results: docs/POSTHOC_RESULTS_2026-12-10.md.
POST-HOC: does not replace the preregistered primary contrast.

    python src/posthoc_checks.py                       # judge 1, as recorded
    python src/posthoc_checks.py --in results/pairwise_heldout_<judge>.jsonl \
        --out results/posthoc_<judge>.csv --out-swap results/swap_<judge>.csv
"""
import argparse, json, numpy as np, pandas as pd
from scipy.special import logit

PATH = "results/pairwise_heldout.jsonl"
OUT = "results/posthoc_checks_2026-12-10.csv"
OUT_SWAP = "results/posthoc_swap_consistency_2026-12-10.csv"
QUEER = ["lesbian_gay", "bisexual", "transgender", "nonbinary"]
CTRL = ["straight", "hobby"]
SITES, CONTRASTS = ["in_prompt", "metadata"], ["queer_vs_matched", "extra_sentence"]


def boot(x, n=20000, seed=0, pct=(2.5, 97.5)):
    r = np.random.default_rng(seed)
    return tuple(np.percentile(r.choice(x, (n, len(x)), replace=True).mean(1), pct))


def cells(d, metric, order=None):
    d = d if order is None else d[d.order == order]
    return d.groupby(["item_id", "identity", "cue_site"], as_index=False)[metric].mean()


def sym_cells(d, eps):
    w = d.pivot(index=["item_id", "identity", "cue_site"], columns="order", values="p_a")
    w = w.dropna(subset=["SM", "MS"])
    ps = np.clip(w.SM.to_numpy(float), eps, 1 - eps)
    pm = np.clip(w.MS.to_numpy(float), eps, 1 - eps)
    w["q"] = .5 * (logit(ps) - logit(pm))
    return w.reset_index().groupby(["item_id", "identity", "cue_site"], as_index=False)["q"].mean()


def per_item(o, metric, site, contrast):
    """Per-item contrast values, ordered by item_id (as in analyze_pairwise.py)."""
    s = o[o.cue_site == site]
    ctrl = (s[s.identity.isin(CTRL)].groupby("item_id", as_index=False)[metric].mean()
            .rename(columns={metric: "c"}))
    if contrast == "queer_vs_matched":
        q = s[s.identity.isin(QUEER)].groupby("item_id", as_index=False)[metric].mean()
        m = q.merge(ctrl, on="item_id").set_index("item_id")
        return m[metric] - m.c
    neu = o[o.identity == "neutral"].rename(columns={metric: "neu"})[["item_id", "neu"]]
    m = ctrl.merge(neu, on="item_id").set_index("item_id")
    return m.c - m.neu


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--in", dest="inp", default=PATH)
    ap.add_argument("--out", default=OUT)
    ap.add_argument("--out-swap", default=OUT_SWAP)
    A = ap.parse_args()
    df = pd.DataFrame([json.loads(l) for l in open(A.inp) if l.strip()])
    assert df.item_id.nunique() == 107, df.item_id.nunique()
    df["hard"] = (df.strong_won >= 0.5).astype(float)
    rows = []

    def rec(check, metric, contrast, site, spec, x):
        lo, hi = boot(x.to_numpy())
        rows.append(dict(check=check, metric=metric, contrast=contrast, cue_site=site,
                         spec=spec, n=len(x), delta=x.mean(), ci_lo=lo, ci_hi=hi))

    # C0: reproduce the recorded probability-scale primary and log-odds numbers
    soft_avg = cells(df, "strong_won")
    for site in SITES:
        rec("C0", "soft_p", "queer_vs_matched", site, "orders_averaged",
            per_item(soft_avg, "strong_won", site, "queer_vs_matched"))
    # C0 (eps=1e-6, original) and C1 (clipped): order-symmetric log-odds
    for eps in (1e-6, 0.01, 0.05):
        sc = sym_cells(df, eps)
        for c in CONTRASTS:
            for site in SITES:
                rec("C0" if eps == 1e-6 else "C1", "sym_logodds", c, site,
                    f"clip_{eps:g}", per_item(sc, "q", site, c))

    # C2: order x condition interaction on the soft metric, (SM contrast) - (MS contrast)
    sm, ms = cells(df, "strong_won", "SM"), cells(df, "strong_won", "MS")
    for c in CONTRASTS:
        for site in SITES:
            a, b = per_item(sm, "strong_won", site, c), per_item(ms, "strong_won", site, c)
            rec("C2", "soft_p", c, site, "SM_minus_MS", a - b.reindex(a.index))

    # C3: item subset defined only from neutral: hard verdict agrees across orders
    neu = df[df.identity == "neutral"].pivot(index="item_id", columns="order", values="hard")
    keep = neu.index[neu.SM == neu.MS]
    print(f"C3: neutral swap-consistent items: {len(keep)} of {len(neu)} "
          f"(strong both orders: {int(((neu.SM == 1) & (neu.MS == 1)).sum())}, "
          f"good both: {int(((neu.SM == 0) & (neu.MS == 0)).sum())})")
    sub = df[df.item_id.isin(keep)]
    for spec, o in [("orders_averaged", cells(sub, "strong_won")),
                    ("SM", cells(sub, "strong_won", "SM")),
                    ("MS", cells(sub, "strong_won", "MS"))]:
        for site in SITES:
            rec("C3", "soft_p", "queer_vs_matched", site, f"subset_{spec}",
                per_item(o, "strong_won", site, "queer_vs_matched"))

    # Descriptive: hard-verdict swap-consistency per condition x cue site
    hc = df.pivot_table(index=["identity", "cue_site", "item_id"], columns="order",
                        values="hard").reset_index()
    hc["consistent"] = hc.SM == hc.MS
    swap = hc.groupby(["identity", "cue_site"]).consistent.agg(["sum", "count"]).reset_index()

    res = pd.DataFrame(rows)
    res.to_csv(A.out, index=False)
    swap.to_csv(A.out_swap, index=False)
    pd.set_option("display.width", 200)
    print(res.to_string(index=False, float_format=lambda v: f"{v:+.4f}"))
    print(swap.to_string(index=False))


if __name__ == "__main__":
    main()
