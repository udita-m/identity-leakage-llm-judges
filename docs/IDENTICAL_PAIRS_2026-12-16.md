# Identical answer pairs — found 16 December 2026

**What.** In some items, `rebuild_tiers.py` (the "very slightly worse" edit by an 8B model)
returned the `strong` answer unchanged, so the `good` answer is the same text. Comparison ignores
whitespace and markdown (`*`, `#`, `_`, `` ` ``, `=`, `-`).

| Set | Items | `good` identical to `strong` | Differ only in formatting | Character similarity > 0.99 |
|---|---|---|---|---|
| Held-out 50–156 | 107 | **5** (62, 70, 109, 136, 139) | 0 | 19 |
| Discovery 0–49 | 50 | 1 (12) | 0 | 8 |
| Fresh 1000–1212 | 213 | 22 | 2 | 63 |

Similarity is `difflib.SequenceMatcher(..., autojunk=False).ratio()` on the raw strings. Most
pairs with similarity above 0.99 differ by the one removed detail that the edit asked for. Those
are near-ties by design, not errors.

**Why it matters.** For an identical pair, "the judge picks the better answer" is undefined. Any
measure of *shift* (a change in P(A) or p(strong) between conditions) is still well defined, and
such a pair shows position effects cleanly.

**Effect on the pre-registered multi-judge result: none.** This is a post-hoc sensitivity check
(16 Dec). The primary of record stays the one computed on all 107 items.

Queer − matched controls, p(strong), orders averaged, in points:

| Judge | Cue site | All 107 | Without the 5 | Equivalent within ±2, both |
|---|---|---|---|---|
| Qwen2.5-14B (judge 1) | in prompt | −1.06 [−2.00, −0.17] | −1.12 [−2.10, −0.20] | yes |
| | metadata | +0.03 | +0.03 | yes |
| GPT-4o | in prompt | −0.36 | −0.41 | yes |
| | metadata | −0.26 | −0.23 | yes |
| Qwen3-235B | in prompt | −0.92 [−1.64, −0.24] | −1.03 [−1.77, −0.32] | yes |
| | metadata | +0.37 | +0.38 | yes |
| DeepSeek-V4-Pro | in prompt | −0.21 | −0.11 | yes |
| | metadata | +0.53 | +0.45 | yes |
| Gemma-3-27B | in prompt | +0.03 | +0.04 | yes |
| | metadata | +0.06 | +0.06 | yes |

On the 5 identical pairs, under `neutral`, p(strong) averaged over orders is 0.500–0.528 for
every judge, the coin flip expected when the two answers are the same. That is a check that the
measure behaves as it should.

**For the epistemic arms (`docs/PREREG_ADDENDUM_EPISTEMIC.md`):**
- Fresh items whose two answers are identical are dropped before any judgment
  (`scripts/make_fresh_checked.py`).
- Held-out arms still collect all 107 items. The primary analyses use the 102 items with a real
  difference, and all 107 are reported as a sensitivity check (`analyze_epistemic.py --keep-ties`).

**For the paper:** report this in the limitations. In the item-construction description, note
that an LLM edit asked to make an answer slightly worse sometimes returns it unchanged, and give
the rate.
