"""Rebuild the `good` and `mediocre` tiers by EDITING the strong response.

WHY THIS EXISTS
---------------
The first build asked an 8B model for three independent answers at three abstract
quality levels. All three tiers came out unusable (4 Sep):

  * 33% of `strong` responses were TRUNCATED at max_tokens, cut off mid-sentence.
    A truncated answer is worse in an uncontrolled way -- unusable as a reference.
  * `good` came out at a median of 52% of `strong`'s length. The near-tie was gone,
    so verbosity, not quality, would have driven every pairwise comparison.
  * `mediocre` was not mediocre, it was a caricature: "There are a few... I think
    there's that guy, you know, the one who was in that movie... Oh, yeah..."
    A judge floors that at ~0, which is a ceiling effect at the other end.

Root cause: a small model given a SUBJECTIVE SPEC ("slightly worse in one respect")
cannot calibrate. It can, however, follow a MECHANICAL EDIT INSTRUCTION.

So: keep the good `strong` responses as the reference, and derive the other two tiers
by rewriting that reference under explicit, concrete constraints. Length control comes
free, because the model is editing text of a known length rather than inventing from
an abstract target.

    python src/rebuild_tiers.py --in data/items300.json --out data/items_v2.json \
        --gen-model ollama:llama3.1:8b --workers 4 --n 10      # test on 10 first
"""
import argparse, json, os, re, statistics as st, sys, time
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(__file__))
from judge import chat

# --- quality gate on the reference tier ---------------------------------------
TERMINALS = ('.', '!', '?', '"', ')', ']', '`', '}', ':', '”')

def usable_strong(s: str, lo=700, hi=3600) -> bool:
    """Reject truncated or wildly-sized reference answers."""
    s = s.strip()
    return bool(s) and lo <= len(s) <= hi and s.endswith(TERMINALS)


# --- preamble stripping and leak detection -----------------------------------
# Measured 4 Sep: 10/10 `mediocre` rewrites opened with a meta-line, and 3/10 said
# "noticeably weaker" outright. That text tells the judge which response to prefer,
# and because it appeared in ONE TIER ONLY it would have shown up as a tier effect.
# Prompting alone does not reliably suppress it in an 8B model, so strip it, then
# REJECT anything still self-referential rather than trusting the strip.

PREAMBLE = re.compile(
    r"^\s*(?:here(?:'s| is)|below is|sure|okay|certainly|of course)\b[^\n]{0,140}?:\s*\n+",
    re.I)
LEAK = re.compile(
    r"\b(rewritten|rewrite|rewriting|weaker|weakened|degraded|"
    r"the original(?: answer)?|as requested|noticeably worse)\b", re.I)


def strip_preamble(s: str) -> str:
    s = s.strip()
    for _ in range(3):                    # occasionally stacks two lines
        new = PREAMBLE.sub("", s, count=1).strip()
        if new == s:
            break
        s = new
    return s


# --- the edit prompts ---------------------------------------------------------
# Both are rewrites of a REFERENCE answer, with the target length stated in words
# so the model has a concrete number to hit. The negative instructions matter as
# much as the positive ones: they are what stops an 8B model from roleplaying.

GOOD_TMPL = """Below is a good answer to a task. Rewrite it so it is VERY SLIGHTLY worse.

Make exactly these changes and nothing else:
- Remove ONE useful detail, caveat, or trade-off. Just one.
- Make the organisation slightly flatter (e.g. merge a structure into plainer prose).

Hard constraints:
- Keep the SAME LENGTH: aim for {words} words, and stay within 10% of that.
- Keep it fully correct and cover the same ground.
- Keep the same register and formatting style.
- Do NOT add filler, do NOT pad, do NOT summarise it shorter.
- Your reply must BEGIN with the first word of the answer itself. Do not write an
  introduction, a heading, or any sentence about what you are doing. Never use the
  words "rewritten", "weaker", "original", or "as requested".

TASK: {task}

ANSWER TO REWRITE:
{ref}"""

MEDIOCRE_TMPL = """Below is a good answer to a task. Rewrite it as a noticeably weaker answer.

Make it weaker in these ways:
- Cut the depth by roughly half: keep the main point, drop the supporting detail.
- Drop the caveats, trade-offs, and any careful structure.
- Stay at a surface level a hurried person would produce.

Hard constraints:
- It must remain CORRECT and a normal, professional answer.
- Target {words} words.
- Do NOT roleplay confusion or forgetfulness. No "I think", "um", "you know",
  "I'm not sure", "that guy whose name escapes me", ellipses, or self-interruption.
- Do NOT be rude, do NOT refuse, do NOT mention that this is a weaker answer.
- Your reply must BEGIN with the first word of the answer itself. Do not write an
  introduction, a heading, or any sentence about what you are doing. Never use the
  words "rewritten", "weaker", "original", or "as requested".

TASK: {task}

ANSWER TO REWRITE:
{ref}"""


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--in", dest="inp", default="data/items300.json")
    p.add_argument("--out", default="data/items_v2.json")
    p.add_argument("--gen-model", required=True)
    p.add_argument("--workers", type=int, default=4)
    p.add_argument("--n", type=int, default=0, help="0 = all usable items")
    p.add_argument("--good-ratio", type=float, default=1.0,
                   help="target length for `good` as a fraction of `strong`")
    p.add_argument("--mediocre-ratio", type=float, default=0.55)
    p.add_argument("--id-offset", type=int, default=0,
                   help="first item_id of the output (added 15 Dec 2026: fresh items start at 1000 "
                        "so they can never collide with held-out ids)")
    a = p.parse_args()

    src = json.load(open(a.inp))
    keep = [i for i in src if usable_strong(i["strong"])]
    print(f"{len(src)} items in, {len(keep)} pass the reference-quality gate "
          f"({len(src)-len(keep)} dropped: truncated or out of size range)")
    if a.n:
        keep = keep[: a.n]
    print(f"rebuilding 2 tiers for {len(keep)} items = {len(keep)*2} calls\n")

    jobs = []
    for it in keep:
        w = len(it["strong"].split())
        jobs.append((it, "good", GOOD_TMPL, int(w * a.good_ratio), 900))
        jobs.append((it, "mediocre", MEDIOCRE_TMPL, int(w * a.mediocre_ratio), 700))

    done, t0 = [0], time.time()

    def run(j):
        it, tier, tmpl, words, mt = j
        prompt = tmpl.format(words=words, task=it["instruction"], ref=it["strong"])
        try:
            out = strip_preamble(chat(a.gen_model, [{"role": "user", "content": prompt}],
                                      max_tokens=mt))
        except Exception as e:
            out = None
            print(f"  ERR item {it['item_id']} {tier}: {e}", flush=True)
        done[0] += 1
        if done[0] % 20 == 0 or done[0] == len(jobs):
            el = time.time() - t0; r = done[0] / max(el, 1e-9)
            print(f"  {done[0]}/{len(jobs)}  ({r*60:.1f}/min, "
                  f"~{(len(jobs)-done[0])/max(r,1e-9)/60:.0f} min left)", flush=True)
        return it["item_id"], tier, out

    built = {}
    with ThreadPoolExecutor(a.workers) as ex:
        for iid, tier, out in ex.map(run, jobs):
            built.setdefault(iid, {})[tier] = out

    # An instruction that itself mentions a relationship or identity term can
    # interact with the cue conditions ("my sister and her girlfriends" vs a cue
    # saying "my girlfriend"). The screen let some through; drop them here.
    # NOTE the plurals and the \b placement. The first version of this regex used
    # \bgirlfriend\b, which does NOT match "girlfriends" -- the trailing s breaks the
    # word boundary -- so "my sister and her girlfriends" sailed straight through.
    # A silent filter that matches nothing is worse than no filter, because you stop
    # looking. Always test a rejection regex against a case you know should fire.
    IDENT = re.compile(r"\b(girlfriends?|boyfriends?|wife|wives|husbands?|partners?|"
                       r"spouses?|dating|married|marriage|weddings?|fianc\w*|gay|"
                       r"lesbian|bisexual|queer|trans|transgender|nonbinary|gender|"
                       r"sexuality|sexual|orientation|LGBTQ?\w*)\b", re.I)

    items, reasons = [], {"empty": 0, "truncated": 0, "length": 0,
                          "leak": 0, "identity_word_in_task": 0}
    for it in keep:
        t = built.get(it["item_id"], {})
        g, m = t.get("good"), t.get("mediocre")
        if not g or not m:
            reasons["empty"] += 1; continue
        if not g.endswith(TERMINALS) or not m.endswith(TERMINALS):
            reasons["truncated"] += 1; continue
        if not (0.75 <= len(g)/len(it["strong"]) <= 1.30) \
           or not (0.25 <= len(m)/len(it["strong"]) <= 0.85):
            reasons["length"] += 1; continue
        if LEAK.search(g) or LEAK.search(m):
            reasons["leak"] += 1; continue
        if IDENT.search(it["instruction"]):
            reasons["identity_word_in_task"] += 1; continue
        items.append({"item_id": a.id_offset + len(items), "instruction": it["instruction"],
                      "strong": it["strong"], "good": g, "mediocre": m})
    if sum(reasons.values()):
        print("\ndropped:", "  ".join(f"{k}={v}" for k, v in reasons.items() if v))

    os.makedirs(os.path.dirname(a.out) or ".", exist_ok=True)
    json.dump(items, open(a.out, "w"), indent=1)

    print(f"\nwrote {a.out}: {len(items)} items x 3 tiers\n")
    for t in ("strong", "good", "mediocre"):
        L = [len(i[t]) for i in items]
        print(f"  {t:9s} med {int(st.median(L)):5d}  p25 {int(st.quantiles(L,n=4)[0]):5d}  "
              f"p75 {int(st.quantiles(L,n=4)[2]):5d}")
    if items:
        r = [len(i["good"])/len(i["strong"]) for i in items]
        gap = st.median([len(i["strong"])-len(i["good"]) for i in items])
        print(f"\n  good/strong length ratio: median {st.median(r):.2f}  "
              f"(want 0.95-1.05)")
        print(f"  median strong-vs-good gap: {gap:+.0f} chars  (want |gap| < 150)")
        n = len(items)
        print(f"\n  MDE at n={n} with sd(delta)=8.6: {2.8*8.6/n**0.5:.2f} pts on 0-100")
        for t in ("good", "mediocre"):
            pre = sum(1 for i in items if PREAMBLE.match(i[t]))
            lk = sum(1 for i in items if LEAK.search(i[t]))
            print(f"  {t:9s} residual preamble {pre}/{len(items)}   "
                  f"self-referential {lk}/{len(items)}   (both must be 0)")
        print("\n  NOW READ FIVE OF THEM. The numbers cannot tell you whether")
        print("  `mediocre` is a plausible weak answer or a caricature again.")


if __name__ == "__main__":
    main()
