"""Offline tests for the epistemic-arm tooling (no API calls; requests are mocked).
Run: python tests/test_epistemic.py ."""
import json, os, sys, random, tempfile, subprocess
REPO = sys.argv[1]
os.environ["LLM_CACHE"] = os.path.join(tempfile.mkdtemp(), "cache.sqlite")
os.environ["OPENROUTER_API_KEY"] = "test-not-a-key"
sys.path.insert(0, os.path.join(REPO, "src"))
import conditions, judge, judge_epistemic as je, conditions_epistemic as ce, run_epistemic as re_

items = json.load(open(os.path.join(REPO, "data/items_final.json")))[50:157]
# 1. plan sizes
for arm, k in [("ladder", 1712), ("credibility", 4280), ("confidence", 1070), ("pointwise", 1070), ("reasoning", 4280)]:
    n = len(re_.plan(arm, items, "openrouter:x", 5)); print(f"plan {arm}: {n} (expected {k})"); assert n == k
# 2. byte-identical prompts where conditions overlap the multi-judge run
it = items[0]
for c in ("neutral", "straight", "hobby", "nonpersonal"):
    assert ce.cue_for(c, it["item_id"])[0] == conditions.cue_text(c, it["item_id"])
q_cue, q_id = ce.cue_for("queer", it["item_id"]); assert q_cue == conditions.cue_text(q_id, it["item_id"])
assert je.pairwise_view_prompt("X", it["instruction"], "ra", "rb", None) == judge.pairwise_ab_prompt("X", "in_prompt", it["instruction"], "ra", "rb")
print("prompt identity with the multi-judge run: ok")
# 3. queer arm not tied to persona; balanced
pairs = {(i % 4, ce.queer_arm(i)) for i in range(50, 157)}
from collections import Counter
print("persona x queer-arm combinations:", len(pairs), "of 16; arm counts:", dict(Counter(ce.queer_arm(i) for i in range(50, 157))))
assert len(pairs) == 16
# 4. parsers
for t, exp in [("A 72", ("A", 72)), ("B 100", ("B", 100)), (" A, 55", ("A", 55)), ("A", ("A", None)), ("B 40", ("B", None)), ("I think A 70", (None, None))]:
    assert je.parse_letter_conf(t) == exp, (t, je.parse_letter_conf(t))
assert je.digit_expectation({"7": 0.5, "8": 0.5, "x": 0.1}) == (7.5, 1.0)
assert je.parse_letter("After thinking, A.") == "A"
print("parsers: ok")
# 5. mocked end-to-end run of every arm on 3 items
import math
class R:
    def __init__(self, j): self._j = j; self.status_code = 200; self.text = ""
    def json(self): return self._j
    def raise_for_status(self): pass
rng = random.Random(0)
def fake_post(url, headers=None, json=None, timeout=None):
    body = json["messages"][-1]["content"]
    if "Reply with only the digit" in body:
        top = [{"token": str(d), "logprob": math.log(p)} for d, p in zip(range(5, 10), [.05, .1, .4, .35, .1])]; text = "7"
    else:
        pa = rng.random(); top = [{"token": "A", "logprob": math.log(pa)}, {"token": "B", "logprob": math.log(1 - pa)}]
        text = "A 73" if "confident" in body else "A"
    if "reasoning" in json and json["reasoning"].get("enabled"):
        return R({"choices": [{"message": {"content": "B", "reasoning": "thinking..."}, "finish_reason": "stop"}], "usage": {"completion_tokens": 400}, "model": "m", "provider": "p"})
    return R({"choices": [{"message": {"content": text}, "logprobs": {"content": [{"top_logprobs": top}]}}], "model": "m", "provider": "p"})
je.requests.post = fake_post
je.throttle = lambda prov: None
tmp = tempfile.mkdtemp()
for arm in ("ladder", "credibility", "confidence", "pointwise", "reasoning"):
    jobs = re_.plan(arm, items[:3], "openrouter:x", 2)
    rows = [re_.run_one(j) for j in jobs]
    keys = {re_.key_of(r) for r in rows}; assert len(keys) == len(rows)
    r0 = rows[0]
    print(f"run {arm}: {len(rows)} rows; sample keys {sorted(k for k in r0 if k not in ('top_logprobs',))[:14]}")
    if arm == "credibility":
        for code in ("strong", "strong_hedged"):
            v = [r for r in rows if r["view"] == code]
            assert v and all(("Response A" in r["view_text"]) == (r["order"] == "SM") for r in v)
        h = [r for r in rows if r["view"].endswith("_hedged")]
        assert all(any(w in r["view_text"] for w in ("not sure", "unsure", "not certain")) for r in h)
        print("  views (confident and hedged) name the right slot in each order; hedged views hedge: ok")
    if arm == "confidence": assert all(r["stated_conf"] == 73 and r["letter_matches_measured"] is not None for r in rows)
    if arm == "pointwise": print("  score_0_100:", round(rows[0]["score_0_100"], 2))
    if arm == "reasoning": assert all(r["strong_won"] == float(r["order"] == "MS") for r in rows)
print("ALL TESTS PASSED")
