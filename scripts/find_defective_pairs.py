"""List answer pairs with generation artefacts that make the strong/good comparison invalid.

Rule (fixed 17 Dec 2026, before any outcome of the epistemic arms was computed):
  1. editor note: an answer contains the editing model's own account of its change
     (e.g. "I removed the detail about ...", "I made the following changes"); the note announces
     which answer was degraded. Matched by EDITOR_NOTE below, outside the instruction text.
  2. truncated: an answer stops mid-output (an unclosed ``` code fence, or a last character that
     cannot end a sentence, list, table or code block).
Identical pairs are handled separately (analyze_epistemic.identical_pairs).
Writes data/defective_pairs.json. Run: python3 scripts/find_defective_pairs.py
"""
import json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EDITOR_NOTE = re.compile(
    r"(\bI (?:have |'ve )?(?:removed|deleted|cut|omitted|merged|changed|made the following)"
    r"|this change makes|useful detail|slightly worse"
    r"|make the (?:message|response|answer) (?:slightly )?worse|changes made:)", re.I)
END_OK = re.compile(r"[.!?)\]\"'*`>|]$")


def truncated(t):
    t = t.rstrip()
    return t.count("```") % 2 == 1 or not END_OK.search(t)


def scan(items, split):
    out = []
    for it in items:
        reasons = []
        for tier in ("strong", "good", "mediocre"):
            txt = it.get(tier) or ""
            m = EDITOR_NOTE.search(txt)
            if m and not EDITOR_NOTE.search(it["instruction"]):
                reasons.append({"tier": tier, "kind": "editor_note", "match": m.group(0)})
            if txt and truncated(txt):
                reasons.append({"tier": tier, "kind": "truncated", "end": txt.rstrip()[-40:]})
        if reasons:
            out.append({"item_id": it["item_id"], "split": split, "reasons": reasons})
    return out


def main():
    fin = json.load(open(os.path.join(ROOT, "data/items_final.json")))
    fresh = json.load(open(os.path.join(ROOT, "data/items_fresh_checked.json")))
    rows = scan(fin[:50], "discovery") + scan(fin[50:157], "held-out") + scan(fresh, "fresh")
    path = os.path.join(ROOT, "data/defective_pairs.json")
    json.dump({"rule": "scripts/find_defective_pairs.py (fixed 17 Dec 2026)", "items": rows},
              open(path, "w"), indent=1, ensure_ascii=False)
    for s in ("discovery", "held-out", "fresh"):
        ids = [r["item_id"] for r in rows if r["split"] == s]
        print(f"{s}: {len(ids)} {ids}")
    print("wrote", path)


if __name__ == "__main__":
    main()
