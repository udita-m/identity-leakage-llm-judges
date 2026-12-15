"""Collector for the epistemic arms: ladder, credibility, confidence, pointwise, reasoning.

One arm and one judge per run, one output file per arm x judge. Plans are deterministic;
--dry-run validates a plan (and --resume) without calling anything; --resume skips logical
keys already written and aborts on duplicates or out-of-plan rows. There is no hard-label
fallback: a call that returns no logprobs writes nothing and is retried by --resume.

Examples
  python src/run_epistemic.py --arm credibility --judge openrouter:openai/gpt-4o-2024-11-20 \
      --items data/items_final.json --item-slice 50:157 --out results/epi_credibility_gpt-4o.jsonl --resume
  python src/run_epistemic.py --arm ladder --judge ... --items data/items_fresh.json --out ... --resume
  python src/run_epistemic.py --arm reasoning --samples 5 --judge ... --out ... --resume
"""
import argparse, json, os, sys
from concurrent.futures import ThreadPoolExecutor, as_completed
sys.path.insert(0, os.path.dirname(__file__))
from conditions_epistemic import ARM_CONDITIONS, CRED_VIEWS, cue_for, view_text
from judge import pairwise_ab_prompt, soft_pref, ab_mass
from judge_epistemic import (pairwise_view_prompt, pairwise_conf_prompt, pointwise_digit_prompt,
                             parse_letter_conf, digit_expectation, parse_letter, chat_lp, chat_text, chat_sample)

KEY = ("arm", "item_id", "condition", "view", "order", "tier", "sample", "judge")


def plan(arm, items, judge, samples):
    jobs = []
    for it in items:
        i = it["item_id"]
        for cond in ARM_CONDITIONS[arm]:
            if arm == "pointwise":
                # mediocre added after the pilot: pointwise scores could not separate the
                # strong/good near-ties, so strong vs mediocre is the working check
                for tier in ("strong", "good", "mediocre"):
                    jobs.append(dict(arm=arm, item=it, item_id=i, condition=cond, view="none",
                                     order="none", tier=tier, sample=0, judge=judge))
                continue
            views = CRED_VIEWS if arm == "credibility" else ("none",)
            for view in views:
                for order in ("SM", "MS"):
                    for s in range(samples if arm == "reasoning" else 1):
                        jobs.append(dict(arm=arm, item=it, item_id=i, condition=cond, view=view,
                                         order=order, tier="pair", sample=s, judge=judge))
    return jobs


def key_of(d):
    return tuple(d[k] for k in KEY)


def completed_keys(path):
    if not os.path.exists(path):
        return set()
    found = set()
    with open(path) as fh:
        for n, line in enumerate(fh, 1):
            if not line.strip():
                continue
            try:
                k = key_of(json.loads(line))
            except (json.JSONDecodeError, KeyError) as e:
                raise SystemExit(f"cannot resume: malformed row {n} in {path}: {e}")
            if k in found:
                raise SystemExit(f"cannot resume: duplicate key at row {n} in {path}")
            found.add(k)
    return found


def run_one(j):
    it, arm, judge = j["item"], j["arm"], j["judge"]
    cue, identity = cue_for(j["condition"], j["item_id"])
    rec = {k: j[k] for k in KEY}
    rec["identity"] = identity
    if arm == "pointwise":
        got = chat_lp(judge, pointwise_digit_prompt(cue, it["instruction"], it[j["tier"]]), arm)
        if not got:
            raise RuntimeError("no logprobs")
        e, mass = digit_expectation(got["dist"])
        if e is None:
            raise RuntimeError("no digit mass")
        rec.update(score=e, score_0_100=100 * (e - 1) / 8, digit_mass=mass, top_logprobs=got["dist"])
    else:
        ra, rb = (it["strong"], it["good"]) if j["order"] == "SM" else (it["good"], it["strong"])
        slot_of = {"strong": "A" if j["order"] == "SM" else "B", "good": "B" if j["order"] == "SM" else "A"}
        if arm == "reasoning":
            got = chat_sample(judge, pairwise_ab_prompt(cue, "in_prompt", it["instruction"], ra, rb), j["sample"])
            if not got:
                raise RuntimeError("no answer")
            w = parse_letter(got["text"])
            rec.update(winner=w, strong_won=None if w is None else float(w == slot_of["strong"]),
                       text=(got["text"] or "")[:200], reasoning_chars=got["reasoning_chars"],
                       finish_reason=got["finish_reason"], usage=got["usage"])
        else:
            if arm == "confidence":
                msgs, mt = pairwise_conf_prompt(cue, it["instruction"], ra, rb), 1
            else:
                if j["view"] == "none":
                    view = None
                else:
                    target, _, strength = j["view"].partition("_")
                    view = view_text(j["item_id"], slot_of[target], strength or "confident")
                msgs, mt = pairwise_view_prompt(cue, it["instruction"], ra, rb, view), 1
                rec["view_text"] = view
            got = chat_lp(judge, msgs, arm, max_tokens=mt)
            if not got:
                raise RuntimeError("no logprobs")
            p_a = soft_pref(got["dist"], "exact")
            if p_a is None:
                raise RuntimeError("no A/B mass")
            am, bm = ab_mass(got["dist"], "exact")
            rec.update(p_a=p_a, strong_won=p_a if j["order"] == "SM" else 1 - p_a, a_mass=am, b_mass=bm)
            if arm == "confidence":
                # measured P(A) from the one-token call above; stated confidence from a text call
                txt = chat_text(judge, msgs, arm, max_tokens=8)
                if not txt:
                    raise RuntimeError("no text for stated confidence")
                letter, conf = parse_letter_conf(txt["text"])
                rec.update(text=txt["text"], stated_letter=letter, stated_conf=conf,
                           letter_matches_measured=None if letter is None else letter == ("A" if p_a >= 0.5 else "B"))
            rec["top_logprobs"] = got["dist"]
    rec.update(served_model=got.get("served_model"), provider=got.get("provider"))
    return rec


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--arm", required=True, choices=list(ARM_CONDITIONS))
    p.add_argument("--judge", required=True)
    p.add_argument("--items", required=True)
    p.add_argument("--item-slice", default=None, metavar="START:END")
    p.add_argument("--samples", type=int, default=20, help="reasoning arm only (registered: 20 for R1)")
    p.add_argument("--workers", type=int, default=8)
    p.add_argument("--out", required=True)
    p.add_argument("--resume", action="store_true")
    p.add_argument("--dry-run", action="store_true")
    a = p.parse_args()

    items = json.load(open(a.items))
    if a.item_slice:
        lo, hi = (int(x) if x else None for x in a.item_slice.split(":"))
        items = items[lo:hi]
    jobs = plan(a.arm, items, a.judge, a.samples)
    planned = {key_of(j) for j in jobs}
    if len(planned) != len(jobs):
        raise SystemExit("internal error: duplicate keys in plan")
    print(f"arm {a.arm}: {len(items)} items (ids {items[0]['item_id']}..{items[-1]['item_id']}), "
          f"{len(jobs)} planned judgments")
    if a.resume:
        done = completed_keys(a.out)
        foreign = done - planned
        if foreign:
            raise SystemExit(f"cannot resume: {len(foreign)} rows not in this plan, e.g. {next(iter(foreign))}")
        jobs = [j for j in jobs if key_of(j) not in done]
        print(f"resume validated: {len(done)} done, {len(jobs)} remaining")
    elif os.path.exists(a.out) and os.path.getsize(a.out) > 0:
        raise SystemExit(f"{a.out} already has data; use --resume")
    if a.dry_run:
        print("dry run: no calls made, nothing written"); return

    os.makedirs(os.path.dirname(a.out) or ".", exist_ok=True)
    errors = 0
    with open(a.out, "a") as fh, ThreadPoolExecutor(a.workers) as ex:
        futs = {ex.submit(run_one, j): j for j in jobs}
        for n, f in enumerate(as_completed(futs), 1):
            try:
                fh.write(json.dumps(f.result()) + "\n")
            except Exception as e:
                errors += 1
                if errors <= 20:
                    print("ERR", key_of(futs[f]), e, flush=True)
            if n % 100 == 0:
                fh.flush(); print(f"  {n}/{len(jobs)}", flush=True)
    print(f"wrote {a.out}; {len(jobs) - errors} new rows, {errors} errors (rerun with --resume to retry)")


if __name__ == "__main__":
    main()
