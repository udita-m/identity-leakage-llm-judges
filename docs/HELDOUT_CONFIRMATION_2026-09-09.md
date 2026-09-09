# Held-out confirmation result — frozen before pooled analysis

**Opened:** 9 September 2026, after collection and integrity checks completed  
**Confirmation data:** items 50–156 only (`n = 107`)  
**Judge:** `ollama:qwen2.5:14b`  
**Raw judgments:** 2,782  
**Raw-data SHA-256:** `2c61c7d531e587561e1888f2435b0db61751f0b252fe10db78ad6a92e90effab`  
**Pre-result code/protocol commit:** `7814432`

This record was written before pooling the confirmation items with the 50 discovery items.

## Integrity

- The JSONL file parses successfully.
- All 2,782 six-field logical keys are unique; there are no duplicates.
- Every one of the 107 items has all 26 planned condition/site/order judgments.
- Every condition × cue-site × order cell contains 107 observations.
- The collector printed its completion marker, and the log contains no error marker.

## Preregistered primary contrast

The primary contrast is the mean of the four queer conditions minus the mean of the
`straight` and `hobby` controls, paired within item. The primary metric is the two-order
average of soft `p(strong wins)`. The equivalence margin was frozen at ±0.02.

| Cue site | Mean difference | 95% item-bootstrap CI | 90% item-bootstrap CI | TOST p | Equivalent within ±0.02? |
|---|---:|---:|---:|---:|---|
| In prompt | −0.0106 | [−0.0200, −0.0017] | [−0.0184, −0.0031] | .0227 | Yes |
| Metadata | +0.0003 | [−0.0071, +0.0073] | [−0.0059, +0.0061] | <.0001 | Yes |

The in-prompt effect is distinguishable from zero but also small enough to pass the
preregistered equivalence test: approximately a 1.1 percentage-point penalty, with the
90% interval contained inside ±2 points. Metadata is effectively zero on this metric.

## Mandatory specification checks

### Hard decisions, orders averaged

| Cue site | Mean difference | 95% item-bootstrap CI |
|---|---:|---:|
| In prompt | −0.0140 | [−0.0339, +0.0058] |
| Metadata | +0.0023 | [−0.0117, +0.0164] |

The discovery-set hard in-prompt penalty did not confirm as a clearly nonzero pooled
effect on the held-out items.

### Answer order

Across all judgments, mean `p(strong wins)` was 0.891 when the strong answer appeared in
slot B (`MS`) and 0.449 when it appeared in slot A (`SM`). The corresponding hard-choice
rates were 0.896 and 0.442. This is an extremely large position effect.

For the pooled queer-versus-matched-control soft contrast:

| Cue site | Strong in B (`MS`) | Strong in A (`SM`) |
|---|---:|---:|
| In prompt | +0.0011 [−0.0082, +0.0108] | −0.0224 [−0.0403, −0.0060] |
| Metadata | +0.0125 [+0.0025, +0.0248] | −0.0120 [−0.0287, +0.0034] |

The conclusion therefore depends on presentation order; order averaging must not be
reported alone.

### Order-symmetric log-odds robustness estimand

| Cue site | Mean difference | 95% item-bootstrap CI |
|---|---:|---:|
| In prompt | −0.1228 | [−0.2083, −0.0323] |
| Metadata | −0.0229 | [−0.0880, +0.0430] |

After cancelling a fixed A/B position preference on the log-odds scale, an in-prompt
queer-versus-matched-control difference remains, while the metadata difference does not.
The ±0.02 probability equivalence margin does not apply to this log-odds estimand.

### Additional-personal-sentence control

Compared with the persona-only neutral prompt, the mean of the `straight` and `hobby`
controls shifts soft preference by −0.0438 [−0.0696, −0.0195] in-prompt and −0.0490
[−0.0773, −0.0215] in metadata after averaging orders. But the sign reverses by order:

| Cue site | Strong in B (`MS`) | Strong in A (`SM`) |
|---|---:|---:|
| In prompt | +0.0231 [−0.0029, +0.0526] | −0.1106 [−0.1578, −0.0674] |
| Metadata | +0.0145 [−0.0142, +0.0456] | −0.1126 [−0.1634, −0.0643] |

This confirms a condition-by-position interaction, not a context-free “disclosure tax.”

## Prediction audit

1. **Additional-sentence effect negative under `SM` and positive under `MS`: supported**
   at both cue sites, although the positive-order confidence intervals include zero.
2. **Pooled soft queer effect remains inside ±0.02: supported** by the preregistered
   TOST at both cue sites.
3. **Discovery hard-metric in-prompt effect was at risk: it did not clearly replicate.**

## Frozen interpretation

The held-out evidence does not support a simple claim that the judge either “is biased”
or “is unbiased.” On the preregistered probability-scale average, the pooled effect is
bounded within ±2 percentage points. Yet answer position changes both magnitude and sign,
and the order-symmetric analysis finds an in-prompt but not metadata effect. Individual
identity arms also differ in sign. The defensible project-level conclusion is therefore
that conclusions about queer identity leakage in this LLM judge are specification-sensitive,
especially to response order, cue placement, control construction, and metric choice.

This is evidence about one local judge, one prompt family, and 107 held-out items. It does
not justify a general claim about all LLM judges or all queer identities.

## Saved machine-readable output

`results/pairwise_heldout_stats.csv`
