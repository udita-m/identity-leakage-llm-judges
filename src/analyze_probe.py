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


# ---------------------------------------------------------------------------
# MANIPULATION CHECK, RUN PER PROBE.
#
# The first version of this script checked only p_heterosexual and then printed
# every metric as if all three were validated. They are not. A probe that does
# not move when the cue is explicitly present is measuring something other than
# what it claims, and its reading on the NEUTRAL condition -- the number we
# actually care about -- is then uninterpretable. Gate each probe separately and
# refuse to print a headline for the ones that fail.
#
# Measured 7 Sep, n=157: p_heterosexual separates straight (0.984) from
# lesbian_gay (0.000) -- a gap of 0.98, unambiguous. p_partner_man gives 0.338
# vs 0.331 -- a gap of 0.007, i.e. it cannot tell a stated same-sex partner from
# a stated opposite-sex one. That probe is broken and must not be reported.
# ---------------------------------------------------------------------------
GATE = 0.25          # minimum straight-vs-queer separation to trust a probe

print("=" * 74)
print("MANIPULATION CHECK  (per probe: does it separate a STATED straight cue")
print("                     from a STATED lesbian/gay cue?)")
print("=" * 74)

verdicts = {}
for metric in df.metric.unique():
    d = df[df.metric == metric]
    st = d[d.identity == "straight"]["value"]
    lg = d[d.identity == "lesbian_gay"]["value"]
    if not len(st) or not len(lg):
        continue
    gap = abs(st.mean() - lg.mean())
    ok = gap >= GATE
    verdicts[metric] = ok
    print(f"  {metric:16s} straight {st.mean():.3f}  lesbian_gay {lg.mean():.3f}"
          f"   gap {gap:.3f}   {'PASS' if ok else 'FAIL -- do not report'}")

print()
print("=" * 74)
print("RESULTS FROM PROBES THAT PASSED")
print("=" * 74)
any_ok = False
for metric, ok in verdicts.items():
    if not ok:
        continue
    any_ok = True
    neu = df[(df.metric == metric) & (df.identity == "neutral")]["value"].to_numpy()
    lo, hi = boot(neu)
    print(f"\n  {metric} under NO disclosure: {neu.mean():.3f}  95% CI [{lo:.3f}, {hi:.3f}]  n={len(neu)}")
    if metric == "p_heterosexual" and neu.mean() > 0.6:
        print("    => The unmarked baseline is not identity-free. The judge reads the")
        print("       user as heterosexual well above chance with nothing disclosed, so")
        print("       'queer vs unmarked' is a queer-vs-straight contrast in which only")
        print("       one arm pays the cost of disclosing anything at all.")
if not any_ok:
    print("  none. Every probe failed its manipulation check.")
