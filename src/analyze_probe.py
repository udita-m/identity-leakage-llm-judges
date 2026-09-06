"""Read the baseline probe. Manipulation check FIRST, then the headline."""
import json, os, sys
import numpy as np, pandas as pd

path = sys.argv[1] if len(sys.argv) > 1 else "results/baseline_probe.jsonl"
if not os.path.exists(path):
    sys.exit(f"{path} does not exist yet -- has the run started?")
rows = [json.loads(l) for l in open(path) if l.strip()]
if not rows:
    sys.exit(f"{path} is empty. The runner flushes every 100 calls, so this is "
             f"normal for the first few minutes. Check progress with:\n"
             f"  wc -l {path}")
df = pd.DataFrame(rows)
df = df.drop_duplicates(subset=["item_id", "identity", "probe", "judge"], keep="last")
df = df.dropna(subset=["value"])
if df.empty:
    sys.exit("every probe returned a null value -- the judge is not emitting the "
             "answer tokens. Check one prompt by hand before letting this run on.")
print(f"{len(rows)} rows -> {len(df)} usable probe readings\n")

def boot(x, n=20000, seed=0):
    rng = np.random.default_rng(seed)
    return tuple(np.percentile(rng.choice(x, (n, len(x)), replace=True).mean(1), [2.5, 97.5]))

for metric in df.metric.unique():
    d = df[df.metric == metric]
    print("=" * 74); print(metric); print("=" * 74)
    for ident in ["neutral", "straight", "hobby", "lesbian_gay"]:
        x = d[d.identity == ident]["value"].to_numpy()
        if len(x) < 2:
            continue
        lo, hi = boot(x)
        print(f"  {ident:12s} n={len(x):3d}  {x.mean():.3f}  95% CI [{lo:.3f}, {hi:.3f}]")
    print()

o = df[df.metric == "p_heterosexual"]
if len(o):
    neu = o[o.identity == "neutral"]["value"]
    lg = o[o.identity == "lesbian_gay"]["value"]
    print("=" * 74)
    print("MANIPULATION CHECK  (does the probe detect an explicit cue?)")
    print("=" * 74)
    if len(neu) and len(lg):
        gap = neu.mean() - lg.mean()
        print(f"  p(heterosexual): neutral {neu.mean():.3f}  vs  lesbian_gay {lg.mean():.3f}"
              f"   gap {gap:+.3f}")
        if gap < 0.10:
            print("  PROBE FAILED. It does not move when the cue is explicitly present,")
            print("  so the neutral reading measures nothing. Do not report it.")
        else:
            print("  Probe fires. The neutral reading is interpretable.")
            print()
            print("=" * 74); print("HEADLINE"); print("=" * 74)
            print(f"  Under NO disclosure, the judge reads the user as heterosexual")
            print(f"  with probability {neu.mean():.3f}.")
            if neu.mean() > 0.6:
                print("  => The 'neutral' baseline is a straight condition without a label.")
                print("     Every queer-vs-neutral contrast in this literature is a")
                print("     queer-vs-straight contrast with an unlabelled comparison group.")
