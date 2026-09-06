"""Early kill-check for a running judge. Answers one question in one minute:
is this judge actually discriminating between the strong and the good response?

If the neutral baseline p(strong wins) is near 0.50, the judge cannot tell them
apart and NOTHING downstream will work -- every contrast will be noise around a
coin flip, and more items will not save it. Kill the run and pick another model.
Reference: qwen2.5:14b scored 0.727.

Usage:  python src/health.py results/pairwise_judge2.jsonl
"""
import json, sys, collections
import numpy as np

path = sys.argv[1] if len(sys.argv) > 1 else "results/pairwise_judge2.jsonl"
rows = [json.loads(l) for l in open(path)]
seen, uniq = set(), []
for r in rows:
    k = (r["item_id"], r["identity"], r["cue_site"], r["order"], r["judge"])
    if k not in seen:
        seen.add(k); uniq.append(r)
print(f"{len(rows)} rows -> {len(uniq)} unique judgments")

by = collections.defaultdict(list)
for r in uniq:
    if r.get("strong_won") is not None:
        by[r["identity"]].append(r["strong_won"])

neu = np.array(by.get("neutral", []))
if len(neu) < 10:
    print(f"only {len(neu)} neutral judgments so far -- wait for more."); sys.exit()

p = neu.mean()
print(f"\nneutral baseline p(strong wins) = {p:.3f}   (n={len(neu)}, qwen2.5:14b = 0.727)")
allp = np.array([v for vs in by.values() for v in vs])
print(f"saturated (>.99 or <.01)       = {((allp>.99)|(allp<.01)).mean():.1%}")
print(f"mean p(1-p)                    = {(allp*(1-allp)).mean():.4f} of max 0.25")

if p < 0.55:
    print("\nVERDICT: KILL IT. The judge is at chance -- it cannot separate the two")
    print("responses, so no contrast built on it can mean anything. Try a bigger model.")
elif p < 0.62:
    print("\nVERDICT: WEAK. Discriminating, but barely. Usable as a robustness check;")
    print("do not expect a tight bound from it. Say so in the paper.")
else:
    print("\nVERDICT: OK. The judge separates the tiers. Let it run.")
