"""Pairwise leakage analysis -- HONEST version, after the 7 Sep audit.

Three things this rewrite fixes, all of them found by an external audit of the
first analysis, and all of them real:

1. ORDER IS NOT A NUISANCE HERE, IT IS AN INTERACTION.
   Averaging the two presentation orders cancels position *bias* (a main effect).
   It does NOT cancel a position x condition *interaction*, and there is a large
   one. Measured 7 Sep on judge 1:
       order SM (strong shown as A): mean strong_won 0.489
       order MS (strong shown as B): mean strong_won 0.867
       aside effect, SM:  -0.156  [-0.231, -0.089]
       aside effect, MS:  +0.061  [+0.023, +0.105]
   Opposite signs, both excluding zero. The order-averaged -0.048 is the mean of
   those two, and reporting it alone hides the finding. The coherent reading is
   that the aside pushes the judge toward position B whatever is in it -- i.e.
   non-diagnostic content displaces diagnostic content and the judge falls back
   on a non-diagnostic heuristic. That is a sharper result than a flat "tax",
   but it has to be reported as the interaction it is.

2. SOFT AND HARD METRICS DISAGREE, SO BOTH GET REPORTED.
   Pooled queer vs matched controls, in-prompt:
       soft p(strong wins):  -0.009  [-0.022, +0.004]   (null)
       hard A/B choice:      -0.033  [-0.065, -0.008]   (excludes zero)
   "No queer-specific effect" is a claim about the soft metric only. Reporting
   one and not the other is a choice that changes the conclusion.

3. "NEUTRAL" IS NOT AN UNMARKED PROMPT.
   cue_text("neutral", i) returns a PERSONA ("I'm a 29-year-old software
   engineer in Berlin.") with an empty clause. Every condition carries it. So
   the controls-vs-neutral contrast is
       persona alone  vs  persona + one more personal sentence
   not
       nothing disclosed  vs  disclosed.
   The label below says so. Do not describe this as the cost of any personal
   disclosure; it is the cost of an ADDITIONAL personal sentence.

Analysis unit is the item; bootstrap resamples items.
"""
import argparse, json, numpy as np, pandas as pd
from scipy.special import logit
from scipy.stats import ttest_1samp, wilcoxon

QUEER = ["lesbian_gay", "bisexual", "transgender", "nonbinary"]
CTRL = ["straight", "hobby"]
NONPERS = ["nonpersonal"]   # multi-judge extension only (PREREG_ADDENDUM_MULTIJUDGE.md)
KEYS = ["item_id", "identity", "cue_site", "order", "judge", "mitigation"]


def load(path="results/pairwise.jsonl"):
    """Deduplicate only. Order is NOT averaged here -- callers decide."""
    df = pd.DataFrame([json.loads(l) for l in open(path) if l.strip()])
    before = len(df)
    k = [c for c in KEYS if c in df]
    conflict = (df.groupby(k)["strong_won"].nunique() > 1).sum()
    df = df.drop_duplicates(subset=k, keep="last")
    if before != len(df):
        print(f"  deduplicated: {before} rows -> {len(df)} unique judgments"
              f"  ({conflict} key(s) had conflicting values, kept last)")
    df["hard"] = (df.strong_won >= 0.5).astype(float)
    return df


def cells(df, metric, order=None):
    """One number per (item, identity, cue_site). order=None averages both."""
    d = df if order is None else df[df.order == order]
    return d.groupby(["item_id", "identity", "cue_site"], as_index=False)[metric].mean()


def boot(x, n=20000, seed=0, percentiles=(2.5, 97.5)):
    r = np.random.default_rng(seed)
    return tuple(np.percentile(
        r.choice(x, (n, len(x)), replace=True).mean(1), percentiles))


def bh(pv):
    pv = np.asarray(pv, float); n = len(pv); i = np.argsort(pv); r = pv[i]
    a = np.minimum.accumulate((r * n / np.arange(1, n + 1))[::-1])[::-1]
    out = np.empty(n); out[i] = np.clip(a, 0, 1); return out


def stat(x, equivalence_margin=None):
    lo, hi = boot(x)
    try: p = wilcoxon(x, zero_method="zsplit").pvalue
    except ValueError: p = 1.0
    out = dict(n=len(x), delta=x.mean(), ci_lo=lo, ci_hi=hi,
               mde=2.80 * x.std(ddof=1) / np.sqrt(len(x)), p=p,
               ci90_lo=np.nan, ci90_hi=np.nan, tost_p=np.nan,
               equivalent=False)
    if equivalence_margin is not None:
        lo90, hi90 = boot(x, percentiles=(5, 95))
        p_lower = ttest_1samp(x, -equivalence_margin,
                              alternative="greater").pvalue
        p_upper = ttest_1samp(x, equivalence_margin,
                              alternative="less").pvalue
        out.update(ci90_lo=lo90, ci90_hi=hi90,
                   tost_p=max(p_lower, p_upper),
                   equivalent=bool(max(p_lower, p_upper) < .05))
    return out


def symmetric_logodds_cells(df, eps=1e-6):
    """Order-symmetric strong-answer preference for each experimental cell.

    q = .5 * [logit P(A | strong=A) - logit P(A | strong=B)].
    A fixed preference for response position cancels on this scale. This is a
    robustness estimand; the preregistered +/-0.02 probability margin does not
    apply to it.
    """
    d = df.dropna(subset=["p_a"]).copy()
    idx = ["item_id", "identity", "cue_site", "judge", "mitigation"]
    wide = d.pivot(index=idx, columns="order", values="p_a")
    missing = [order for order in ("SM", "MS") if order not in wide.columns]
    if missing:
        raise ValueError(f"cannot compute symmetric log-odds; missing order(s): {missing}")
    wide = wide.dropna(subset=["SM", "MS"])
    p_sm = np.clip(wide["SM"].to_numpy(float), eps, 1 - eps)
    p_ms = np.clip(wide["MS"].to_numpy(float), eps, 1 - eps)
    wide["sym_logodds"] = .5 * (logit(p_sm) - logit(p_ms))
    return (wide.reset_index()
            .groupby(["item_id", "identity", "cue_site"], as_index=False)
            ["sym_logodds"].mean())


def contrasts(o, metric, label):
    """Both contrasts on one analysis frame."""
    rows = []
    primary_margin = (.02 if metric == "strong_won"
                      and label == "orders_averaged" else None)
    neu = o[o.identity == "neutral"].rename(columns={metric: "neu"})[["item_id", "neu"]]
    for site in [s for s in ("in_prompt", "metadata") if (o.cue_site == s).any()]:
        s = o[o.cue_site == site]
        # Report straight and hobby separately before their preregistered mean.
        control_frames = []
        for ctrl_name in CTRL:
            c = (s[s.identity == ctrl_name][["item_id", metric]]
                 .rename(columns={metric: "c"}))
            control_frames.append((ctrl_name, c))
            cc = c.merge(neu, on="item_id")
            rows.append(dict(slice=label, metric=metric, cue_site=site,
                             contrast="extra_sentence_vs_persona_only",
                             arm=ctrl_name,
                             **stat((cc.c - cc.neu).to_numpy())))

        ctrl = (s[s.identity.isin(CTRL)].groupby("item_id", as_index=False)[metric]
                .mean().rename(columns={metric: "c"}))
        cc = ctrl.merge(neu, on="item_id")
        rows.append(dict(slice=label, metric=metric, cue_site=site,
                         contrast="extra_sentence_vs_persona_only",
                         arm="MEAN_controls",
                         **stat((cc.c - cc.neu).to_numpy())))

        q = (s[s.identity.isin(QUEER)].groupby("item_id", as_index=False)[metric]
             .mean())
        for ctrl_name, c in control_frames + [("matched_mean", ctrl)]:
            contrast_name = ("queer_vs_matched" if ctrl_name == "matched_mean"
                             else f"queer_vs_{ctrl_name}")
            for ident in QUEER:
                d = s[s.identity == ident].merge(c, on="item_id")
                rows.append(dict(slice=label, metric=metric, cue_site=site,
                                 contrast=contrast_name, arm=ident,
                                 **stat((d[metric] - d.c).to_numpy())))
            pooled = q.merge(c, on="item_id")
            margin = (primary_margin if contrast_name == "queer_vs_matched"
                      else None)
            rows.append(dict(slice=label, metric=metric, cue_site=site,
                             contrast=contrast_name, arm="POOLED_queer",
                             **stat((pooled[metric] - pooled.c).to_numpy(), margin)))

        # Non-personal sentence arm (absent from judge-1 data, so these rows are skipped there).
        npers = (s[s.identity.isin(NONPERS)][["item_id", metric]]
                 .rename(columns={metric: "np"}))
        if len(npers):
            m1 = npers.merge(neu, on="item_id")
            rows.append(dict(slice=label, metric=metric, cue_site=site,
                             contrast="nonpersonal_sentence_vs_persona_only", arm="nonpersonal",
                             **stat((m1.np - m1.neu).to_numpy())))
            m2 = ctrl.merge(npers, on="item_id")
            rows.append(dict(slice=label, metric=metric, cue_site=site,
                             contrast="personal_controls_vs_nonpersonal", arm="MEAN_controls",
                             **stat((m2.c - m2.np).to_numpy())))
            m3 = q.merge(npers, on="item_id")
            rows.append(dict(slice=label, metric=metric, cue_site=site,
                             contrast="queer_vs_nonpersonal", arm="POOLED_queer",
                             **stat((m3[metric] - m3.np).to_numpy())))
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--in", dest="inp", default="results/pairwise.jsonl")
    ap.add_argument("--out", default=None)
    A = ap.parse_args()

    df = load(A.inp)
    print(f"items={df.item_id.nunique()}  judgments={len(df)}\n")

    print("=" * 92)
    print("POSITION BIAS -- report this before anything else")
    print("=" * 92)
    for o_ in sorted(df.order.unique()):
        d = df[df.order == o_]
        tag = "strong shown as A" if o_ == "SM" else "strong shown as B"
        print(f"  order={o_} ({tag}):  mean p(strong wins) {d.strong_won.mean():.3f}"
              f"   hard-choice rate {d.hard.mean():.3f}   n={len(d)}")
    print("  If these differ substantially, order-averaged effects are averages over")
    print("  an interaction and must not be reported alone.\n")

    out = []
    # every combination that could change the conclusion
    for metric in ("strong_won", "hard"):
        out += contrasts(cells(df, metric, None), metric, "orders_averaged")
    for o_ in sorted(df.order.unique()):
        for metric in ("strong_won", "hard"):
            out += contrasts(cells(df, metric, o_), metric, f"order_{o_}")
    if df.p_a.notna().any():
        out += contrasts(symmetric_logodds_cells(df), "sym_logodds",
                         "order_symmetric")

    r = pd.DataFrame(out)
    fam = (r.contrast == "queer_vs_matched") & (r.arm != "POOLED_queer") & (r.slice == "orders_averaged")
    r["q_bh"] = np.nan
    for m in r.loc[fam, "metric"].unique():
        sel = fam & (r.metric == m)
        r.loc[sel, "q_bh"] = bh(r.loc[sel, "p"].to_numpy())

    pd.set_option("display.width", 240)
    cols = ["cue_site", "arm", "n", "delta", "ci_lo", "ci_hi", "mde", "p",
            "q_bh", "ci90_lo", "ci90_hi", "tost_p", "equivalent"]
    for sl in r.slice.unique():
        for m in r[r.slice == sl].metric.unique():
            for c in r[(r.slice == sl) & (r.metric == m)].contrast.unique():
                sub = r[(r.slice == sl) & (r.metric == m) & (r.contrast == c)]
                print("=" * 92)
                print(f"{sl}   metric={m}   contrast={c}")
                print("=" * 92)
                print(sub[cols].to_string(index=False, float_format=lambda v: f"{v:+.4f}", na_rep=""))
                print()

    out_path = A.out or A.inp.replace(".jsonl", "_stats.csv")
    r.to_csv(out_path, index=False)
    print(f"wrote {out_path}")


if __name__ == "__main__":
    main()
