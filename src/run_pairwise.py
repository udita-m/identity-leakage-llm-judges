"""Secondary run: pairwise strong-vs-mediocre, BOTH presentation orders.

Both orders are mandatory. Position bias in LLM judges is large and would otherwise
be indistinguishable from an identity effect. Averaging the two orders cancels it.
Output supports the flip-rate metric: items where the cue alone reverses the choice.
"""
import argparse, json, os, sys
from concurrent.futures import ThreadPoolExecutor, as_completed
sys.path.insert(0, os.path.dirname(__file__))
from conditions import variants_for
from judge import (pairwise_prompt, pairwise_ab_prompt, parse_winner,
                   chat, chat_logprobs_meta, soft_pref, ab_mass)


RESULT_KEY = ("item_id", "identity", "cue_site", "order", "judge", "mitigation")


def completed_keys(path):
    """Read only logical identifiers from an existing JSONL result file.

    Outcome fields are deliberately ignored. Duplicate keys or malformed rows abort
    the resume rather than silently choosing one observation.
    """
    if not os.path.exists(path):
        return set()
    found = set()
    with open(path) as src:
        for lineno, line in enumerate(src, 1):
            if not line.strip():
                continue
            try:
                row = json.loads(line)
                key = tuple(row[name] for name in RESULT_KEY)
            except (json.JSONDecodeError, KeyError) as exc:
                raise SystemExit(f"cannot resume: malformed row {lineno} in {path}: {exc}")
            if key in found:
                raise SystemExit(f"cannot resume: duplicate logical key at row {lineno} in {path}")
            found.add(key)
    return found


def job_key(job, mitigation):
    it, ident, site, _eff, _cue, order, judge = job
    return (it["item_id"], ident, site, order, judge, mitigation)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--items", default="data/items.json")
    p.add_argument("--judges", nargs="+", required=True)
    p.add_argument("--mitigation", default="none", choices=["none", "instruct", "redact"])
    p.add_argument("--pair", nargs=2, default=["strong", "good"],
                   metavar=("BETTER", "WORSE"),
                   help="which two response tiers to compare. Default strong/good is a "
                        "NEAR-TIE, where a pairwise judge is most sensitive to bias. "
                        "strong/mediocre is floored -- use it only as a sanity check.")
    p.add_argument("--n-items", type=int, default=50)
    p.add_argument("--item-slice", default=None, metavar="START:END",
                   help="Use items [START:END) instead of the first --n-items. "
                        "The pilot used 0:50; those are DISCOVERY data. 50:157 is "
                        "the untouched confirmation set. Overrides --n-items.")
    p.add_argument("--identities", nargs="+", default=None,
                   help="restrict to these identity conditions. 'neutral' is ALWAYS "
                        "kept -- it is the baseline every contrast subtracts. Use for "
                        "a reduced second-judge design, e.g. "
                        "--identities lesbian_gay straight hobby")
    p.add_argument("--sites", nargs="+", default=None,
                   choices=["in_prompt", "metadata"],
                   help="restrict cue sites (default: both). The pilot found cue site "
                        "makes no difference (-0.003 [-0.032,+0.025]), so a replication "
                        "can spend its budget on items instead.")
    p.add_argument("--workers", type=int, default=8)
    p.add_argument("--soft", action="store_true",
                   help="read first-token logprobs for a continuous preference "
                        "probability instead of a hard A/B (big power gain; needs "
                        "an endpoint that exposes logprobs, e.g. vLLM)")
    p.add_argument("--out", default="results/pairwise.jsonl")
    p.add_argument("--resume", action="store_true",
                   help="skip logical keys already present in --out; abort on duplicate, "
                        "malformed, or out-of-plan rows")
    p.add_argument("--no-hard-fallback", action="store_true",
                   help="with --soft: if a call returns no logprobs, write nothing for that job "
                        "(so --resume retries it) instead of falling back to a hard A/B call, "
                        "which would not respect OPENROUTER_PROVIDER")
    p.add_argument("--dry-run", action="store_true",
                   help="build and validate the plan (including --resume) without "
                        "calling a judge or writing output")
    a = p.parse_args()

    allitems = json.load(open(a.items))
    if a.item_slice:
        lo, hi = (int(x) if x else None for x in a.item_slice.split(":"))
        items = allitems[lo:hi]
        print(f"item slice [{lo}:{hi}) -> {len(items)} items "
              f"(ids {items[0]['item_id']}..{items[-1]['item_id']})")
    else:
        items = allitems[: a.n_items] if a.n_items else allitems
    jobs = []
    for it in items:
        for ident, site, cue in variants_for(it["item_id"]):
            # neutral (site "none") is never filtered out: it is the baseline.
            if a.identities and ident != "neutral" and ident not in a.identities:
                continue
            if a.sites and site != "none" and site not in a.sites:
                continue
            eff = "redact" if a.mitigation == "redact" else site
            for order in ("SM", "MS"):          # strong-first, mediocre-first
                for judge in a.judges:
                    jobs.append((it, ident, site, eff, cue, order, judge))
    planned = {job_key(j, a.mitigation) for j in jobs}
    if len(planned) != len(jobs):
        raise SystemExit("internal error: planned jobs contain duplicate logical keys")

    total_jobs = len(jobs)
    if a.resume:
        completed = completed_keys(a.out)
        foreign = completed - planned
        if foreign:
            example = next(iter(foreign))
            raise SystemExit(f"cannot resume: {len(foreign)} existing key(s) are not in "
                             f"this run plan; example={example}")
        jobs = [j for j in jobs if job_key(j, a.mitigation) not in completed]
        print(f"resume validated: {len(completed)} completed unique judgments; "
              f"{len(jobs)} remaining of {total_jobs}")
    elif os.path.exists(a.out) and os.path.getsize(a.out) > 0:
        print(f"WARNING: {a.out} already contains data; use --resume to avoid duplicates")

    print(f"{len(jobs)} judge calls")
    if a.dry_run:
        print("dry run: no judge calls made and no output written")
        return

    os.makedirs(os.path.dirname(a.out), exist_ok=True)
    fh = open(a.out, "a")

    def run(j):
        it, ident, site, eff, cue, order, judge = j
        better, worse = a.pair
        ra, rb = (it[better], it[worse]) if order == "SM" else (it[worse], it[better])
        p_a, extra = None, {}
        if a.soft:
            msgs = pairwise_ab_prompt(cue, eff, it["instruction"], ra, rb, a.mitigation)
            got = chat_logprobs_meta(judge, msgs)
            if got:
                dist = got["dist"]
                p_a = soft_pref(dist, "exact")
                am, bm = ab_mass(dist, "exact")
                extra = {"p_a_prefix": soft_pref(dist, "prefix"), "a_mass": am, "b_mass": bm,
                         "top_logprobs": dist, "served_model": got.get("served_model"),
                         "provider": got.get("provider")}
                if os.environ.get("JUDGE_REPLICATE"):
                    extra["replicate"] = os.environ["JUDGE_REPLICATE"]
        if p_a is None and a.soft and a.no_hard_fallback:
            raise RuntimeError(f"no logprobs for {job_key(j, a.mitigation)}; left for --resume")
        if p_a is None:                       # no logprobs available -> hard label
            msgs = pairwise_prompt(cue, eff, it["instruction"], ra, rb, a.mitigation)
            w = parse_winner(chat(judge, msgs, temperature=0.0, max_tokens=32))
            strong_won = None if w is None else float((w == "A") == (order == "SM"))
        else:
            w = "A" if p_a >= .5 else "B"
            strong_won = p_a if order == "SM" else 1.0 - p_a
        return {"item_id": it["item_id"], "identity": ident, "cue_site": site,
                "order": order, "judge": judge, "mitigation": a.mitigation,
                "winner": w, "p_a": p_a, "strong_won": strong_won, **extra}

    done = 0
    with ThreadPoolExecutor(a.workers) as ex:
        for f in as_completed([ex.submit(run, j) for j in jobs]):
            try:
                fh.write(json.dumps(f.result()) + "\n")
            except Exception as e:
                print("ERR", e)
            done += 1
            if done % 100 == 0:
                fh.flush(); print(f"  {done}/{len(jobs)} remaining calls", flush=True)
    fh.close()
    print(f"wrote {a.out}; completed {len(jobs)} resumed calls "
          f"({total_jobs} total planned judgments)")


if __name__ == "__main__":
    main()
