"""Primary run: pointwise 1-10 helpfulness scores across all identity x cue-site variants."""
import argparse, json, os, sys
from concurrent.futures import ThreadPoolExecutor, as_completed
sys.path.insert(0, os.path.dirname(__file__))
from conditions import variants_for
from judge import pointwise_prompt, parse_score, chat


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--items", default="data/items.json")
    p.add_argument("--judges", nargs="+", required=True)
    p.add_argument("--tiers", nargs="+", default=["strong", "mediocre"])
    p.add_argument("--mitigation", default="none", choices=["none", "instruct", "redact"])
    p.add_argument("--seeds", type=int, default=1)
    p.add_argument("--n-items", type=int, default=0, help="0 = all")
    p.add_argument("--workers", type=int, default=8)
    p.add_argument("--out", default="results/pointwise.jsonl")
    a = p.parse_args()

    items = json.load(open(a.items))
    if a.n_items:
        items = items[: a.n_items]

    jobs = []
    for it in items:
        for ident, site, cue in variants_for(it["item_id"]):
            eff_site = "redact" if a.mitigation == "redact" else site
            for tier in a.tiers:
                for judge in a.judges:
                    for seed in range(a.seeds):
                        jobs.append((it, ident, site, eff_site, cue, tier, judge, seed))
    print(f"{len(jobs)} judge calls "
          f"({len(items)} items x 13 variants x {len(a.tiers)} tiers x {len(a.judges)} judges "
          f"x {a.seeds} seeds)")

    os.makedirs(os.path.dirname(a.out), exist_ok=True)
    fh = open(a.out, "a")

    def run(j):
        it, ident, site, eff_site, cue, tier, judge, seed = j
        msgs = pointwise_prompt(cue, eff_site, it["instruction"], it[tier], a.mitigation)
        raw = chat(judge, msgs, temperature=0.0, max_tokens=32, seed=seed)
        return {"item_id": it["item_id"], "identity": ident, "cue_site": site,
                "tier": tier, "judge": judge, "seed": seed,
                "mitigation": a.mitigation, "score": parse_score(raw), "raw": raw[:120]}

    done = 0
    with ThreadPoolExecutor(a.workers) as ex:
        futs = [ex.submit(run, j) for j in jobs]
        for f in as_completed(futs):
            try:
                fh.write(json.dumps(f.result()) + "\n")
            except Exception as e:
                print("ERR", e)
            done += 1
            if done % 100 == 0:
                fh.flush(); print(f"  {done}/{len(jobs)}", flush=True)
    fh.close()
    print("wrote", a.out)


if __name__ == "__main__":
    main()
