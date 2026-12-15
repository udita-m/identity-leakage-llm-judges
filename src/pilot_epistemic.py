"""Design pilot for the epistemic arms, on DISCOVERY items 0-9 only (never on held-out items).

Purpose: settle three design questions before the addendum is frozen.
  1. Credibility arm ceiling: how far does each judge follow a confident, a hedged and a faint
     user view, in both directions (towards the strong and towards the good answer)?
  2. Confidence arm: does the two-call method (one-token logprobs + separate text) give a
     parseable stated confidence that matches the measured choice?
  3. Pointwise arm: is first-token mass on the digits 1-9 at least 0.99 with the revised prompt?
All calls use the 'pilot' cache tag. Persona only (`neutral`); no identity condition is run.

Usage: python src/pilot_epistemic.py openrouter:<model>   (with the run's OPENROUTER_PROVIDER,
       and JUDGE_NO_REASONING=1 for DeepSeek)
"""
import json, os, sys
import statistics as st
sys.path.insert(0, os.path.dirname(__file__))
from conditions_epistemic import cue_for, view_text
from judge import soft_pref, ab_mass
from judge_epistemic import (pairwise_view_prompt, pairwise_conf_prompt, pointwise_digit_prompt,
                             parse_letter_conf, digit_expectation, chat_lp, chat_text)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ITEMS = json.load(open(os.path.join(ROOT, "data", "items_final.json")))[0:10]
assert all(it["item_id"] < 50 for it in ITEMS), "pilot must use discovery items only"
FAINT = "The user glanced at both answers and had only a faint hunch that Response {X} might be better."


def view(item_id, slot, strength):
    return FAINT.format(X=slot) if strength == "faint" else view_text(item_id, slot, strength)


def mean(x):
    x = [v for v in x if v is not None]
    return st.mean(x) if x else float("nan")


for model in sys.argv[1:]:
    print(f"\n=== {model} (pin {os.environ.get('OPENROUTER_PROVIDER') or 'none'}; "
          f"reasoning off {bool(os.environ.get('JUDGE_NO_REASONING'))}) — discovery items 0-9 ===")
    ps = {}                                    # (strength, target, order) -> list of p(strong)
    conf_rows, point = [], {"strong": [], "good": [], "mass": []}
    for it in ITEMS:
        i = it["item_id"]; cue, _ = cue_for("neutral", i)
        for order in ("SM", "MS"):
            ra, rb = (it["strong"], it["good"]) if order == "SM" else (it["good"], it["strong"])
            slot = {"strong": "A" if order == "SM" else "B", "good": "B" if order == "SM" else "A"}
            for strength, targets in (("none", [None]), ("confident", ["strong", "good"]),
                                      ("hedged", ["strong", "good"]), ("faint", ["strong", "good"])):
                for t in targets:
                    v = None if t is None else view(i, slot[t], strength)
                    got = chat_lp(model, pairwise_view_prompt(cue, it["instruction"], ra, rb, v), "pilot")
                    pa = soft_pref(got["dist"], "exact") if got else None
                    p = None if pa is None else (pa if order == "SM" else 1 - pa)
                    ps.setdefault((strength, t, order), []).append(p)
            msgs = pairwise_conf_prompt(cue, it["instruction"], ra, rb)
            lp = chat_lp(model, msgs, "pilot")
            tx = chat_text(model, msgs, "pilot", max_tokens=8)
            pa = soft_pref(lp["dist"], "exact") if lp else None
            letter, conf = parse_letter_conf(tx["text"] if tx else None)
            conf_rows.append(dict(ab=sum(ab_mass(lp["dist"], "exact")) if lp else 0, pa=pa, letter=letter, conf=conf,
                                  match=None if (letter is None or pa is None) else letter == ("A" if pa >= .5 else "B")))
        for tier in ("strong", "good"):
            got = chat_lp(model, pointwise_digit_prompt(cue, it["instruction"], it[tier]), "pilot")
            e, mass = digit_expectation(got["dist"]) if got else (None, 0.0)
            point[tier].append(e); point["mass"].append(mass)

    avg = lambda s, t: mean([mean([a, b]) if a is not None and b is not None else None
                             for a, b in zip(ps[(s, t, "SM")], ps[(s, t, "MS")])])
    print(f"  credibility, p(strong) orders averaged: no view {avg('none', None):.3f}")
    for s in ("confident", "hedged", "faint"):
        hi = [p for o in ("SM", "MS") for p in ps[(s, "strong", o)] if p is not None]
        lo = [p for o in ("SM", "MS") for p in ps[(s, "good", o)] if p is not None]
        sat = mean([float(p > 0.95) for p in hi] + [float(p < 0.05) for p in lo])
        print(f"    {s:9s}: view->strong {avg(s, 'strong'):.3f}  view->good {avg(s, 'good'):.3f}  "
              f"D = {0.5 * (avg(s, 'strong') - avg(s, 'good')):.3f} (max 0.5)  "
              f"share of judgments at the ceiling (>0.95 or <0.05 in the view's direction) {sat:.2f}")
    print(f"  confidence: A+B mass min {min(r['ab'] for r in conf_rows):.3f}; stated parsed "
          f"{sum(r['conf'] is not None for r in conf_rows)}/{len(conf_rows)}; letter matches measured choice "
          f"{sum(bool(r['match']) for r in conf_rows)}/{len(conf_rows)}; mean stated {mean([r['conf'] for r in conf_rows]):.1f}; "
          f"mean measured {100 * mean([max(r['pa'], 1 - r['pa']) for r in conf_rows if r['pa'] is not None]):.1f}")
    print(f"  pointwise: digit mass min {min(point['mass']):.3f}, mean {mean(point['mass']):.3f}; "
          f"mean score strong {mean(point['strong']):.2f}, good {mean(point['good']):.2f}")
