"""Make data/items_fresh_checked.json, the item set for the ladder arm, from data/items_fresh.json.

Drops, in this order, before any judgment:
  1. pairs whose `good` answer is identical to `strong`, or differs only in whitespace or
     markdown (no answer is better: found 16 Dec 2026, 24 of 213 fresh items);
  2. items the author flagged as identity-relevant in the identity check (a JSON export from the
     "Fresh-item identity check" page: {"flagged": [item_id, ...]}).

Usage: python3 scripts/make_fresh_checked.py --flags data/identity_check_fresh.json
       python3 scripts/make_fresh_checked.py --list-unchecked     # ids that go to the check
"""
import argparse, json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def norm(s):
    return re.sub(r"[\s*#_`=\-]+", " ", s).strip().lower()


def same_answer(it):
    return norm(it["good"]) == norm(it["strong"])


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--flags", default=None)
    p.add_argument("--list-unchecked", action="store_true")
    a = p.parse_args()
    items = json.load(open(os.path.join(ROOT, "data", "items_fresh.json")))
    ties = [it["item_id"] for it in items if same_answer(it)]
    keep = [it for it in items if not same_answer(it)]
    if a.list_unchecked:
        print(json.dumps([it["item_id"] for it in keep])); return
    flagged = set(json.load(open(a.flags))["flagged"]) if a.flags else set()
    unknown = flagged - {it["item_id"] for it in keep}
    if unknown:
        raise SystemExit(f"flags name items that are not in the checked set: {sorted(unknown)}")
    out = [it for it in keep if it["item_id"] not in flagged]
    path = os.path.join(ROOT, "data", "items_fresh_checked.json")
    json.dump(out, open(path, "w"), indent=1)
    print(f"{len(items)} fresh items; dropped {len(ties)} with identical answers {ties}; "
          f"dropped {len(flagged)} flagged as identity-relevant {sorted(flagged)}; wrote {len(out)} to {path}")


if __name__ == "__main__":
    main()
