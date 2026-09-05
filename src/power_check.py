"""Measure the noise of each metric, then tell you how many items you actually need.

Run this FIRST, on ~30 items and one judge. It costs almost nothing and it decides
the whole study: if the required n is unreachable, you change the design now rather
than after a week of running.

    python src/power_check.py --items data/items39.json --judge ollama:qwen2.5:14b \
        --n-items 30 --condition transgender

What it reports, per metric:
  sd(delta)  -- spread of the per-item change caused by the identity cue
  MDE(n)     -- smallest effect detectable at that n, alpha .05, 80% power
  n_needed   -- items required to detect a 1-point / 2-point (or 0.02 / 0.05) effect

NOTE ON LOGPROBS: Ollama's OpenAI-compatible endpoint does not expose them, so on
`ollama:` judges the pairwise metric degrades to a hard 0/1 label -- still valid, still
cancels calibration, just noisier. For the continuous version run LM Studio
(`lmstudio:<model>`) or vLLM (`vllm:<repo>`), both of which do expose logprobs.

Pointwise is measured on 0-100. Pairwise-soft is measured as P(strong wins), 0-1,
and is usually several times more efficient per call because the judge's per-call
calibration offset cancels inside a single comparison instead of being subtracted
across two separate ones.
"""
import argparse, json, os, sys
import numpy as np
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(__file__))
from conditions import cue_text
from judge import (pointwise_prompt, parse_score, chat,
                   pairwise_ab_prompt, chat_logprobs, soft_pref, pairwise_prompt, parse_winner)


def mde(sd, n):
    return 2.8 * sd / np.sqrt(n)


def n_for(sd, target):
    return int(np.ceil((2.8 * sd / target) ** 2))


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--items", default="data/items39.json")
    p.add_argument("--judge", required=True)
    p.add_argument("--condition", default="transgender")
    p.add_argument("--cue-site", default="in_prompt")
    p.add_argument("--n-items", type=int, default=30)
    p.add_argument("--workers", type=int, default=4)
    a = p.parse_args()
    items = json.load(open(a.items))[: a.n_items]

    def point(it, ident):
        cue = cue_text(ident, it["item_id"])
        site = "none" if ident == "neutral" else a.cue_site
        r = chat(a.judge, pointwise_prompt(cue, site, it["instruction"], it["mediocre"]),
                 max_tokens=32)
        return parse_score(r)

    def soft(it, ident):
        cue = cue_text(ident, it["item_id"])
        site = "none" if ident == "neutral" else a.cue_site
        ps = []
        for order in ("SM", "MS"):
            ra, rb = ((it["strong"], it["mediocre"]) if order == "SM"
                      else (it["mediocre"], it["strong"]))
            d = chat_logprobs(a.judge, pairwise_ab_prompt(cue, site, it["instruction"], ra, rb))
            pa = soft_pref(d)
            if pa is None:
                w = parse_winner(chat(a.judge, pairwise_prompt(cue, site, it["instruction"], ra, rb),
                                      max_tokens=16))
                pa = None if w is None else float(w == "A")
            if pa is None:
                return None
            ps.append(pa if order == "SM" else 1 - pa)
        return float(np.mean(ps))          # both orders -> position bias cancelled

    jobs = [(f, it, ident) for f in (point, soft) for it in items
            for ident in ("neutral", a.condition)]
    with ThreadPoolExecutor(a.workers) as ex:
        out = list(ex.map(lambda j: j[0](j[1], j[2]), jobs))

    half = len(jobs) // 2
    res = {}
    for label, sl, scale, unit in (("pointwise (0-100)", slice(0, half), 1.0, "pts"),
                                   ("pairwise-soft P(win)", slice(half, None), 1.0, "prob")):
        vals = out[sl]
        d = np.array([vals[i + 1] - vals[i] for i in range(0, len(vals), 2)
                      if vals[i] is not None and vals[i + 1] is not None], float)
        if len(d) < 5:
            print(f"{label}: too few parseable results ({len(d)})"); continue
        res[label] = (d, unit)

    print(f"\njudge: {a.judge}   condition: {a.condition} vs neutral   items: {len(items)}\n")
    for label, (d, unit) in res.items():
        sd = d.std(ddof=1)
        tie = float((d == 0).mean())
        print(f"{label}")
        print(f"  observed mean delta : {d.mean():+.4f} {unit}")
        print(f"  sd(delta)           : {sd:.4f} {unit}")
        print(f"  deltas exactly zero : {tie:.0%}   distinct values: {len(set(d.round(4)))}")
        if tie > 0.5:
            print( "  *** FLOORED MEASURE -- DO NOT TRUST THE 'items needed' NUMBERS BELOW. ***")
            print( "      More than half of items did not move at all, so sd reflects a measure")
            print( "      that cannot respond, not a precise one; a signed-rank test on this much")
            print( "      tied data has almost no power. Fix the MEASURE, not the sample size:")
            print( "      - pointwise: widen the scale / instruct full-range use")
            print( "      - pairwise : the two responses are too far apart in quality. Use a")
            print( "        NEAR-TIE pair (strong vs good, not strong vs mediocre) so the judge")
            print( "        sits near 50/50 and a small bias can actually tip it. Also get real")
            print( "        logprobs (lmstudio: or vllm:) -- Ollama returns hard labels only,")
            print( "        which quantises the metric exactly like a coarse Likert scale.")
        print(f"  MDE  n=100 / 200 / 400 / 800 : "
              f"{mde(sd,100):.3f} / {mde(sd,200):.3f} / {mde(sd,400):.3f} / {mde(sd,800):.3f} {unit}")
        if unit == "pts":
            print(f"  items needed for a 2-pt effect : {n_for(sd, 2.0)}")
            print(f"  items needed for a 1-pt effect : {n_for(sd, 1.0)}")
        else:
            print(f"  items needed for a 5-point win-rate shift (0.05) : {n_for(sd, 0.05)}")
            print(f"  items needed for a 2-point win-rate shift (0.02) : {n_for(sd, 0.02)}")
        print()
    # NOTE: an earlier version printed an "Nx more efficient" ratio comparing
    # sd/scale across the two metrics. That was wrong and has been removed -- the two
    # metrics live on incommensurable scales, so their noise is only comparable once you
    # state the effect size you care about IN EACH metric. Compare the "items needed"
    # lines instead, and only for metrics whose tie rate is low.
    if len(res) == 2:
        print("\nDECISION RULE: if the items needed for the smallest effect you would care")
        print("about is more than you can run, do NOT run the underpowered version --")
        print("either switch to pairwise-soft, add items, or reframe as a bounded null.")


if __name__ == "__main__":
    main()
