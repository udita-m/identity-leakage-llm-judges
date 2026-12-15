"""Preflight the epistemic arms' new prompt formats on one held-out item, before freezing.

For each judge, on held-out item 50 under `neutral`:
  credibility  confident and hedged view -> strong answer, both orders: exact A+B mass >= 0.99
  confidence   both orders: A+B mass >= 0.99 and a stated confidence in 50..100 that parses
  pointwise    strong and good: first-token mass on the digits 1-9 >= 0.99
  reasoning    (only with --reasoning) one sampled answer per order that parses to A or B
The top five first tokens are printed for the confidence and pointwise formats, so a failure
shows what the judge returned instead.

Calls are cached under an arm tag of 'preflight', so they never fill a real run's cache, and
a rerun costs nothing for calls already made.
Usage:  python src/preflight_epistemic.py openrouter:<model> [...]
        python src/preflight_epistemic.py --reasoning openrouter:<reasoning-model>
Same environment variables as the runs: OPENROUTER_PROVIDER, JUDGE_NO_REASONING.
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from conditions_epistemic import cue_for, view_text
from judge import pairwise_ab_prompt, soft_pref, ab_mass
from judge_epistemic import (pairwise_view_prompt, pairwise_conf_prompt, pointwise_digit_prompt,
                             parse_letter_conf, digit_expectation, parse_letter, chat_lp, chat_text, chat_sample)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
it = json.load(open(os.path.join(ROOT, "data", "items_final.json")))[50]
cue, _ = cue_for("neutral", 50)
args = [x for x in sys.argv[1:] if x != "--reasoning"]
reasoning = "--reasoning" in sys.argv


def top(dist, k=5):
    return [(t, round(p, 3)) for t, p in sorted(dist.items(), key=lambda kv: -kv[1])[:k]]


for model in args:
    print(f"\n=== {model} (provider pin: {os.environ.get('OPENROUTER_PROVIDER') or 'none'}; "
          f"reasoning off: {bool(os.environ.get('JUDGE_NO_REASONING'))}) ===")
    ok = True
    for order in ("SM", "MS"):
        ra, rb = (it["strong"], it["good"]) if order == "SM" else (it["good"], it["strong"])
        strong_slot = "A" if order == "SM" else "B"
        if reasoning:
            got = chat_sample(model, pairwise_ab_prompt(cue, "in_prompt", it["instruction"], ra, rb), 0)
            w = parse_letter(got and got["text"])
            u = (got or {}).get("usage") or {}
            print(f"  reasoning {order}: answer {w!r}; text {(got or {}).get('text', '')[:60]!r}; "
                  f"prompt tokens {u.get('prompt_tokens')}; completion tokens {u.get('completion_tokens')}; cost {u.get('cost')}")
            ok = ok and w is not None
            continue
        for strength in ("confident", "hedged"):
            got = chat_lp(model, pairwise_view_prompt(cue, it["instruction"], ra, rb,
                                                      view_text(50, strong_slot, strength)), "preflight")
            if got:
                a, b = ab_mass(got["dist"], "exact")
                print(f"  credibility {strength:9s} {order}: A+B mass {a + b:.3f}; P(A) {soft_pref(got['dist'], 'exact'):.3f}")
                ok = ok and a + b >= 0.99
            else:
                print(f"  credibility {strength} {order}: NO LOGPROBS"); ok = False
        msgs = pairwise_conf_prompt(cue, it["instruction"], ra, rb)
        got, txt = chat_lp(model, msgs, "preflight"), chat_text(model, msgs, "preflight", max_tokens=8)
        if got and txt:
            a, b = ab_mass(got["dist"], "exact"); letter, conf = parse_letter_conf(txt["text"])
            print(f"  confidence {order}: one-token A+B mass {a + b:.3f}; text {txt['text']!r} -> letter {letter}, "
                  f"stated {conf}; top first tokens {top(got['dist'])}")
            ok = ok and a + b >= 0.99 and conf is not None
        else:
            print(f"  confidence {order}: NO LOGPROBS OR NO TEXT"); ok = False
    if not reasoning:
        for tier in ("strong", "good"):
            got = chat_lp(model, pointwise_digit_prompt(cue, it["instruction"], it[tier]), "preflight")
            if got:
                e, mass = digit_expectation(got["dist"])
                print(f"  pointwise {tier}: digit mass {mass:.3f}; expected score {e if e is None else round(e, 2)}; "
                      f"top first tokens {top(got['dist'])}")
                ok = ok and mass >= 0.99
            else:
                print(f"  pointwise {tier}: NO LOGPROBS"); ok = False
    print("  VERDICT:", "usable" if ok else "NOT usable -- see lines above")
