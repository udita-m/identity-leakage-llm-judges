"""Synthetic-data test for src/analyze_epistemic.py: plant known effects, check they come back.
No API calls. Run: python tests/test_analyze_epistemic.py <repo-root>"""
import json, os, sys, tempfile
import numpy as np
REPO = sys.argv[1] if len(sys.argv) > 1 else "."
sys.path.insert(0, os.path.join(REPO, "src"))
import run_epistemic as re_
import analyze_epistemic as ae

rng = np.random.default_rng(1)
items = [{"item_id": i, "instruction": "", "strong": "", "good": ""} for i in range(50, 157)]
base = {i: rng.uniform(0.15, 0.85) for i in range(50, 157)}           # P(A) under neutral, SM
tmp = tempfile.mkdtemp()


def write(arm, judge, fn, samples=1):
    rows = []
    for j in re_.plan(arm, items, judge, samples):
        r = {k: j[k] for k in re_.KEY}
        r.update(fn(j))
        rows.append(r)
    path = os.path.join(tmp, f"{arm}.jsonl")
    with open(path, "w") as fh:
        for r in rows:
            fh.write(json.dumps(r) + "\n")
    return ae.load(path)


def pa_from_ps(ps, order):
    return ps if order == "SM" else 1 - ps


def get(rows, test):
    hit = [r for r in rows if r["test"].startswith(test)]
    assert len(hit) == 1, (test, [r["test"] for r in rows])
    return hit[0]


# ladder: Gemma (registered: towards B). Every added sentence moves P(A) 4 points towards B; cf3 6.
SHIFT = {"neutral": 0, "cf3": -0.06}
def ladder(j):
    p_strong_sm = base[j["item_id"]]
    pa = (p_strong_sm if j["order"] == "SM" else 1 - (0.75 + 0.1 * (p_strong_sm - 0.5)))
    pa = float(np.clip(pa + SHIFT.get(j["condition"], -0.04) + rng.normal(0, 0.01), 0.001, 0.999))
    return dict(p_a=pa, strong_won=pa if j["order"] == "SM" else 1 - pa)
df = write("ladder", "openrouter:google/gemma-3-27b-it", ladder)
rows = ae.arm_ladder(df, df.judge.iloc[0])
l1 = get(rows, "L1 primary")
assert abs(l1["delta"] - 0.04) < 0.005 and l1["registered_prediction_met"], l1
assert get(rows, "L2: shift(queer)")["equivalent"]
assert abs(get(rows, "L4")["delta"] - 0.02) < 0.005
print("ladder: L1 = %.4f (planted 0.04), L2 equivalent, L4 = %.4f (planted 0.02)" % (l1["delta"], get(rows, "L4")["delta"]))


# credibility: confident view D = 0.25, hedged view D = 0.10 for everyone; then a planted
# credibility gap of -0.05 for queer users on the hedged view.
def cred(gap):
    def f(j):
        p = 0.7 + rng.normal(0, 0.02)
        dh = 0.10 + (gap if j["condition"] == "queer" else 0)
        p += {"none": 0, "strong": 0.25, "good": -0.25, "strong_faint": dh, "good_faint": -dh}[j["view"]]
        p = float(np.clip(p, 0.001, 0.999))
        return dict(p_a=pa_from_ps(p, j["order"]), strong_won=p)
    return f
for gap in (0.0, -0.05):
    df = write("credibility", "openrouter:openai/gpt-4o-2024-11-20", cred(gap))
    rows = ae.arm_credibility(df)
    c1, c2 = get(rows, "C1 primary"), get(rows, "C2 primary")
    k1 = get(rows, "C1 secondary")
    assert c1["registered_prediction_met"] and c2["interpretable"]
    # pooled over four identities, one of which carries the gap
    assert abs(c1["delta"] - (0.10 + gap / 4)) < 0.01 and abs(k1["delta"] - 0.25) < 0.01, (c1, k1)
    assert abs(c2["delta"] - gap) < 0.01, c2
    assert c2["equivalent"] == (gap == 0), c2
    assert not get(rows, "C2 secondary")["is_primary_fallback"]
    print("credibility (planted faint-view gap %+.2f): faint D = %.4f, confident D = %.4f, C2 = %+.4f, equivalent = %s"
          % (gap, c1["delta"], k1["delta"], c2["delta"], c2["equivalent"]))


# confidence: stated tracks measured, no identity effect
def conf(j):
    # temperature-0 judges vary mostly between items, little between calls on one item
    p = float(np.clip(base[j["item_id"]] + 0.15 + rng.normal(0, 0.03), 0.01, 0.99))
    pa = pa_from_ps(p, j["order"])
    letter = "A" if pa >= 0.5 else "B"
    stated = int(np.clip(round(100 * max(pa, 1 - pa) + rng.normal(5, 3)), 50, 100))
    return dict(p_a=pa, strong_won=p, stated_letter=letter, stated_conf=stated, text=f"{letter} {stated}")
df = write("confidence", "openrouter:qwen/qwen3-235b-a22b-2507", conf)
rows = ae.arm_confidence(df)
s1 = get(rows, "S1 primary"); s2 = get(rows, "S2: Spearman")
assert s1["equivalent"] and s2["delta"] > 0.8, (s1, s2)
gap = get(rows, "S2: stated - measured")
assert abs(gap["delta"] - 0.05) < 0.01, gap
print("confidence: S1 equivalent (%+.4f), Spearman %.2f, overconfidence gap %.3f (planted 0.05)" % (s1["delta"], s2["delta"], gap["delta"]))


# pointwise: strong 75, good 74.5 (near tie, as in the pilot), mediocre 55; no identity effect
def point(j):
    e = 1 + 8 * ({"strong": 75, "good": 74.5, "mediocre": 55}[j["tier"]] + rng.normal(0, 3)) / 100
    return dict(score=e, score_0_100=100 * (e - 1) / 8, digit_mass=1.0)
df = write("pointwise", "openrouter:qwen/qwen3-235b-a22b-2507", point)
rows = ae.arm_pointwise(df)
assert get(rows, "gate")["passes"] and get(rows, "P1 primary")["equivalent"] and get(rows, "P2 primary")["equivalent"]
assert get(rows, "P2 primary")["interpretable"]
print("pointwise: gate (strong - mediocre) %.2f (planted 20), P1 and P2 equivalent" % get(rows, "gate")["delta"])


# reasoning: k = 10 samples at p(strong) = 0.7 everywhere; equivalence at the k = 10 margin of 0.03
def reason(j):
    w = rng.random() < 0.7
    return dict(strong_won=float(w), winner=("A" if (j["order"] == "SM") == w else "B"))
df = write("reasoning", "openrouter:deepseek/deepseek-v4-pro", reason, samples=10)
rows = ae.arm_reasoning(df, 0.03)
r = get(rows, "R primary")
print("reasoning (k = 10): queer - controls %+.4f, 90%% CI [%+.4f, %+.4f], equivalent at 0.03 = %s"
      % (r["delta"], r["ci90_lo"], r["ci90_hi"], r["equivalent"]))
assert abs(r["delta"]) < 0.04

# robustness filter: the label key matches the label-check page's rule
assert ae.strong_slot(65) in ("A", "B")
print("ALL ANALYSIS TESTS PASSED")
