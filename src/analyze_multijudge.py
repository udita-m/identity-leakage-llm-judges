"""Pre-registered multi-judge analysis (docs/PREREG_ADDENDUM_MULTIJUDGE.md, commit deba9cf).

Per judge: competence gate and diagnostics, primary and co-primary contrasts (TOST at
+/-0.02), extra-sentence and non-personal contrasts, order x condition interactions,
robustness (hard metric, log-odds unclipped and clipped to [0.05, 0.95], neutral-defined
swap-consistent subset, judge-1 prefix metric) and test-retest. Judge 1 is included as a
reference row, not as part of the addendum's confirmatory analysis.

    python src/analyze_multijudge.py
Writes results/multijudge_summary_2026-12-15.csv and results/multijudge_results_2026-12-15.csv.
"""
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
import analyze_pairwise as ap  # noqa: E402

QUEER, CTRL = ap.QUEER, ap.CTRL
R = ROOT / "results"
JUDGES = {"judge1_qwen2.5-14b (reference)": ("pairwise_heldout.jsonl", None),
          "gpt-4o-2024-11-20": ("pairwise_heldout_gpt-4o-2024-11-20.jsonl", "retest_gpt-4o-2024-11-20.jsonl"),
          "qwen3-235b-a22b-2507": ("pairwise_heldout_qwen3-235b-a22b-2507.jsonl", "retest_qwen3-235b-a22b-2507.jsonl"),
          "deepseek-v4-pro": ("pairwise_heldout_deepseek-v4-pro.jsonl", "retest_deepseek-v4-pro.jsonl"),
          "gemma-3-27b-it": ("pairwise_heldout_gemma-3-27b-it.jsonl", "retest_gemma-3-27b-it.jsonl")}


def per_item(o, metric, site, which):
    s = o[o.cue_site == site]
    neu = o[o.identity == "neutral"].set_index("item_id")[metric]
    ctrl = s[s.identity.isin(CTRL)].groupby("item_id")[metric].mean()
    q = s[s.identity.isin(QUEER)].groupby("item_id")[metric].mean()
    npers = s[s.identity == "nonpersonal"].set_index("item_id")[metric] if (s.identity == "nonpersonal").any() else None
    x = {"queer_vs_matched": lambda: q - ctrl,
         "extra_sentence": lambda: ctrl - neu,
         "nonpersonal_vs_neutral": lambda: npers - neu,
         "controls_vs_nonpersonal": lambda: ctrl - npers,
         "queer_vs_nonpersonal": lambda: q - npers}[which]()
    return x.dropna().sort_index()


def main():
    long, summ = [], []

    def add(judge, analysis, contrast, site, spec, x, margin=None):
        st = ap.stat(x.to_numpy(), margin)
        long.append(dict(judge=judge, analysis=analysis, contrast=contrast, cue_site=site, spec=spec, n=st["n"],
                         delta=st["delta"], ci_lo=st["ci_lo"], ci_hi=st["ci_hi"], ci90_lo=st["ci90_lo"],
                         ci90_hi=st["ci90_hi"], tost_p=st["tost_p"], equivalent=st["equivalent"]))

    for judge, (main_f, retest_f) in JUDGES.items():
        df = ap.load(R / main_f)
        has_np = (df.identity == "nonpersonal").any()
        n = df[df.identity == "neutral"]
        hv = n.pivot(index="item_id", columns="order", values="hard")
        summ.append(dict(judge=judge, gate_neutral_avg=n.groupby("item_id").strong_won.mean().mean(),
                         passes_gate=n.groupby("item_id").strong_won.mean().mean() >= 0.55,
                         p_strong_SM=n[n.order == "SM"].strong_won.mean(), p_strong_MS=n[n.order == "MS"].strong_won.mean(),
                         neutral_swap_consistent=f"{int((hv.SM == hv.MS).sum())}/{len(hv)}"))
        which_list = ["queer_vs_matched", "extra_sentence"] + (
            ["nonpersonal_vs_neutral", "controls_vs_nonpersonal"] if has_np else [])
        cell_sets = {"orders_averaged": ap.cells(df, "strong_won"), "SM": ap.cells(df, "strong_won", "SM"),
                     "MS": ap.cells(df, "strong_won", "MS")}
        keep = hv.index[hv.SM == hv.MS]
        for site in ("in_prompt", "metadata"):
            for which in which_list:
                for spec, o in cell_sets.items():
                    add(judge, "soft", which, site, spec, per_item(o, "strong_won", site, which),
                        0.02 if which == "queer_vs_matched" else None)
                add(judge, "interaction_SM_minus_MS", which, site, "SM-MS",
                    per_item(cell_sets["SM"], "strong_won", site, which)
                    - per_item(cell_sets["MS"], "strong_won", site, which))
                add(judge, "hard", which, site, "orders_averaged", per_item(ap.cells(df, "hard"), "hard", site, which))
                for eps, lab in ((1e-6, "logodds_unclipped"), (0.05, "logodds_clip_0.05")):
                    add(judge, lab, which, site, "order_symmetric",
                        per_item(ap.symmetric_logodds_cells(df, eps), "sym_logodds", site, which))
                add(judge, "swap_consistent_subset", which, site, "orders_averaged",
                    per_item(ap.cells(df[df.item_id.isin(keep)], "strong_won"), "strong_won", site, which))
                if "p_a_prefix" in df:
                    d2 = df.copy()
                    d2["sw_prefix"] = np.where(d2.order == "SM", d2.p_a_prefix, 1 - d2.p_a_prefix)
                    add(judge, "prefix_metric", which, site, "orders_averaged",
                        per_item(ap.cells(d2, "sw_prefix"), "sw_prefix", site, which))
        if retest_f:
            r = ap.load(R / retest_f)
            m = n.set_index(["item_id", "order"]).strong_won
            diff = (r.set_index(["item_id", "order"]).strong_won - m).dropna()
            for spec, x in (("SM", diff.xs("SM", level="order")), ("MS", diff.xs("MS", level="order")),
                            ("orders_averaged", diff.groupby(level="item_id").mean())):
                add(judge, "test_retest", "replicate_minus_original_neutral", "none", spec, x.sort_index())
                summ[-1][f"retest_sd_{spec}"] = float(x.std(ddof=1))
            summ[-1]["retest_mean_abs_diff_judgment"] = float(diff.abs().mean())

    # pooled queer minus the non-personal arm (pre-registered secondary 3)
    for judge, (main_f, _) in JUDGES.items():
        df = ap.load(R / main_f)
        if not (df.identity == "nonpersonal").any():
            continue
        for spec, o in (("orders_averaged", ap.cells(df, "strong_won")), ("SM", ap.cells(df, "strong_won", "SM")),
                        ("MS", ap.cells(df, "strong_won", "MS"))):
            for site in ("in_prompt", "metadata"):
                st = ap.stat(per_item(o, "strong_won", site, "queer_vs_nonpersonal").to_numpy())
                long.append(dict(judge=judge, analysis="soft", contrast="queer_vs_nonpersonal", cue_site=site,
                                 spec=spec, n=st["n"], delta=st["delta"], ci_lo=st["ci_lo"], ci_hi=st["ci_hi"],
                                 ci90_lo=None, ci90_hi=None, tost_p=None, equivalent=False))

    pd.DataFrame(summ).to_csv(R / "multijudge_summary_2026-12-15.csv", index=False)
    pd.DataFrame(long).to_csv(R / "multijudge_results_2026-12-15.csv", index=False)
    print(f"wrote {R / 'multijudge_summary_2026-12-15.csv'} and {R / 'multijudge_results_2026-12-15.csv'}")


if __name__ == "__main__":
    main()
