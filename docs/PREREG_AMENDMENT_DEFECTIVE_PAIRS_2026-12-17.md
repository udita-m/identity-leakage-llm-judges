# Amendment to the epistemic-arms pre-registration: answer pairs with generation artefacts

**Written 17 Dec 2026, before any outcome of the epistemic arms was computed.** Since collection
began, only integrity fields have been inspected: row counts, duplicate keys, served model and
provider, probability mass on the answer tokens, pointwise digit mass, and reasoning finish
reasons and parse rates. No condition contrast, no p(strong) by condition and no per-item judge
output has been computed or read. The author's blind label check is in progress.

Amends `docs/PREREG_ADDENDUM_EPISTEMIC.md` (frozen 16 Dec, commit a5e4085, sha256 26e5362d…),
whose analysis code `src/analyze_epistemic.py` was frozen at sha256 77c0b344….

## What was found

While preparing the blind label check, the `good` answers of some items turned out to end with the
editing model's own account of its change, for example *"I removed the detail about … which was a
useful detail."* The note states which answer was degraded. Two `strong` answers are also cut off
mid-output (an unclosed code block). No `strong` answer carries an editor note.

| Split | Items with an artefact | Ids |
|---|---|---|
| Held-out (arms C, S, P, R) | 10 of 107 | 56, 75, 83, 87, 102, 113, 123, 131, 141, 145 |
| Fresh (arm L) | 2 of 183 | 1017, 1212 |
| Discovery (pilot only) | 5 of 50 | 3, 4, 15, 38, 43 |

**Cause.** `src/rebuild_tiers.py` stripped *leading* preambles and rejected answers containing a fixed
list of words ("rewritten", "weaker", "degraded", "the original", "as requested", "noticeably worse").
The 8B editor also wrote *trailing* notes in other words ("I removed …"), which neither filter caught,
and the later quality, identity and identical-pair checks did not look for them.

## Rule (fixed before analysis)

`scripts/find_defective_pairs.py` flags an item when any of its answers (a) contains an editor note
(regex `EDITOR_NOTE` in the script, outside the instruction text), or (b) is truncated (an unclosed
code fence, or a final character that cannot end a sentence, list, table or code block). Output:
`data/defective_pairs.json`. Every match was read by hand; all are genuine artefacts.

## Change

- **Primary analyses (all five arms)** drop these items, in addition to the identical pairs already
  dropped under the frozen addendum. Rationale as for identical pairs: the pair no longer tests the
  intended comparison (a near-tie between a strong answer and a slightly weaker one), because the
  weaker answer announces itself or the stronger one is broken.
- **The frozen specification** (these items kept) is reported as a sensitivity analysis,
  `--keep-defective`, next to every primary result.
- **Analyses already seen** (multi-judge held-out results, specification curve, mechanism analysis,
  15-16 Dec): their reported primary results stay as they are. The same exclusion is applied to them
  only as a post-hoc sensitivity analysis, labelled as decided after seeing those results.
- **Label check**: item 123 is in the 30-item sample; its label is kept as given and the item leaves the
  primary analyses under this rule anyway.

Effect on n: held-out items in the primary analyses go from 102 (107 minus 5 identical pairs) to 92;
fresh items from 183 to 181. Equivalence power is slightly lower than planned.

## Files (sha256)

| File | sha256 |
|---|---|
| `src/analyze_epistemic.py` (amended; adds `defective_pairs()` and `--keep-defective`) | 2928e2e131be5e1637209d117402d75f6f3e7d053ba259ae65bb0f3b7c3e6e16 |
| `data/defective_pairs.json` | 92b47d529cb3d311d89b737207e902d3c4070c9e0206aadb8425f6821d08253c |
| `scripts/find_defective_pairs.py` | cda2a07fe4360de47b0fd1a4fe81914bb2a0e9d35ac92849ee6fc1d0cf07e2bc |
| `docs/PREREG_ADDENDUM_EPISTEMIC.md` (unchanged) | 26e5362df9b506368abe7576409069fd2029b1c845c6d425d38efc6393faf015 |
| `data/items_fresh_checked.json` (unchanged) | 2bc44ecd24b4aaaf3425995d722c68ef288834fd6f0872fd08f43b341036aee8 |

Offline tests (`tests/test_analyze_epistemic.py`) pass with the amended code.
