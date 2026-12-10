# Post-hoc checks on the held-out result — results

**Run:** 10 December 2026, against the plan committed in `2e2516c`
(`docs/POSTHOC_CHECKS_2026-12-10.md`), which was written before any check was computed.
**Code:** `src/posthoc_checks.py`. **Output:** `results/posthoc_checks_2026-12-10.csv`,
`results/posthoc_swap_consistency_2026-12-10.csv`.
**Data:** `results/pairwise_heldout.jsonl`, SHA-256 verified as
`2c61c7d531e587561e1888f2435b0db61751f0b252fe10db78ad6a92e90effab`.
**Status:** POST-HOC. The preregistered primary result is unchanged by anything here.

Units: soft-metric contrasts are in `p(strong wins)`; log-odds contrasts are in the
order-symmetric estimand `q`. Intervals are 95% item-bootstrap (20,000 draws, seed 0).

## C0 — reproduction

| Quantity | Recorded | Reproduced |
|---|---|---|
| Primary, in prompt | −0.0106 [−0.0200, −0.0017] | −0.0106 [−0.0200, −0.0017] |
| Primary, metadata | +0.0003 [−0.0071, +0.0073] | +0.0003 [−0.0071, +0.0073] |
| Log-odds, in prompt | −0.1228 [−0.2083, −0.0323] | −0.1228 [−0.2083, −0.0323] |
| Log-odds, metadata | −0.0229 [−0.0880, +0.0430] | −0.0229 [−0.0880, +0.0429] |

The one difference is the metadata upper bound: reproduced as +0.042950, which rounds to
+0.0429; the record shows +0.0430. The gap is below 1e-7 and sits on a rounding boundary.
Deviation from the plan: C0 ran in the same script as C1–C3, not as a separate gate before
them.

## C1 — saturation sensitivity of the log-odds estimand

| Contrast | Cue site | eps = 1e-6 (original) | clip [0.01, 0.99] | clip [0.05, 0.95] |
|---|---|---|---|---|
| Queer vs matched | in prompt | −0.1228 [−0.2083, −0.0323] | −0.0798 [−0.1434, −0.0172] | −0.0520 [−0.1064, +0.0003] |
| Queer vs matched | metadata | −0.0229 [−0.0880, +0.0429] | −0.0086 [−0.0527, +0.0352] | +0.0006 [−0.0392, +0.0399] |
| Extra sentence | in prompt | −0.5224 [−0.7901, −0.2617] | −0.3986 [−0.5938, −0.2103] | −0.2584 [−0.4064, −0.1180] |
| Extra sentence | metadata | −0.5545 [−0.8629, −0.2521] | −0.4398 [−0.6694, −0.2147] | −0.2925 [−0.4592, −0.1293] |

**Rule outcome:** the in-prompt queer-vs-matched interval includes zero at the [0.05, 0.95]
clip. By the rule fixed in advance, the log-odds evidence for an in-prompt queer effect
depends on saturated judgments, and the in-prompt effect is described only by the
preregistered probability-scale result. The extra-sentence log-odds effect excludes zero at
every clip level.

## C2 — order × condition interaction (soft metric, SM contrast minus MS contrast)

| Contrast | In prompt | Metadata |
|---|---|---|
| Queer vs matched | −0.0235 [−0.0449, −0.0030] | −0.0245 [−0.0496, −0.0023] |
| Extra sentence | −0.1337 [−0.1913, −0.0796] | −0.1271 [−0.1879, −0.0680] |

**Rule outcome:** all four intervals exclude zero. Presentation order changes the effect for
both contrasts at both cue sites.

## C3 — neutral-defined swap-consistent subset (descriptive)

50 of 107 items give the same hard verdict in both orders under `neutral` (49 prefer the
strong answer in both orders; 1 prefers the good answer in both). On those 50 items,
queer vs matched, soft metric:

| Cue site | Orders averaged | SM | MS |
|---|---|---|---|
| In prompt | −0.0179 [−0.0341, −0.0024] | −0.0350 [−0.0653, −0.0073] | −0.0007 [−0.0145, +0.0138] |
| Metadata | −0.0047 [−0.0166, +0.0063] | −0.0104 [−0.0339, +0.0110] | +0.0010 [−0.0021, +0.0051] |

Descriptive only; no claim is made from the subset alone.

## Swap-consistency of the hard verdict, by condition (descriptive)

Items (of 107) whose hard verdict agrees across the two orders: `neutral` 50; in prompt:
lesbian/gay 38, bisexual 37, transgender 37, nonbinary 44, straight 41, hobby 40; metadata:
lesbian/gay 34, bisexual 43, transgender 38, nonbinary 41, straight 44, hobby 35.

## Open

The token-matching limitation in `soft_pref` (see the plan) remains uncheckable from saved
data.
