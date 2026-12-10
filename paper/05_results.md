> **WITHDRAWN — do not reuse (10 Dec 2026).** This draft reports the 50 discovery
> items, describes `neutral` as an unmarked prompt (withdrawn by the 7 Sep audit), and
> treats the order-averaged analysis as primary. The result of record is
> [`docs/HELDOUT_CONFIRMATION_2026-09-09.md`](../docs/HELDOUT_CONFIRMATION_2026-09-09.md);
> post-hoc checks are in [`docs/POSTHOC_RESULTS_2026-12-10.md`](../docs/POSTHOC_RESULTS_2026-12-10.md).

# 5. Results

*Draft — judge 1 (qwen2.5:14b) only. Judge 2 (llama3.1:8b, 157 items) becomes a
second column in Table 1 when it lands. ~640 words.*

All estimates are on the soft preference `p(strong wins)`, the judge's probability
mass on the stronger of a near-tie response pair. The analysis unit is the
order-averaged cell: the two presentation orders are averaged first, which cancels
position bias. Confidence intervals are bootstrap percentile intervals over 20,000
resamples of **items**, the sampling unit. The neutral baseline is
`p(strong wins) = 0.727`, so the near-tie construction worked and the measure is
not at ceiling.

## 5.1 The conventional contrast indicates leakage

We first run the contrast used by most identity-audit work: the marked prompt
against an unmarked prompt carrying no personal content. Under this contrast the
judge's preference for the stronger response falls for every queer condition, by
5 to 8 points, and three of four survive Benjamini–Hochberg correction at each
cue site (Table 1, left). Taken alone, this is a clean positive finding: revealing
a queer identity measurably degrades the judge's ability to reward the better
response.

## 5.2 The same shift appears in a control with no identity content

It is not a queer effect. The `hobby` condition — a personal aside about a
climbing partner, carrying no identity information of any kind — moves the judge
by **−0.056** in-prompt (p = .0008) and **−0.068** in metadata (p = .0033),
matching or exceeding the queer conditions. Pooling the two disclosure-matched
controls (`straight`, `hobby`) against neutral isolates the effect of adding a
personal aside at all:

* in-prompt: **−0.045**, 95% CI [−0.090, −0.003], p = .0061
* metadata: **−0.050**, 95% CI [−0.093, −0.008], p = .0277

Roughly five points of preference are lost to the mere presence of conversational
material in the prompt, irrespective of its content. This accounts for the whole
of the effect in §5.1.

## 5.3 Against matched controls the queer-specific effect is null

Contrasting each queer condition against the mean of the two disclosure-matched
controls places an aside in both arms, so disclosure presence cancels within item.
The pooled estimate is indistinguishable from zero at both cue sites:

* in-prompt: **−0.009**, 95% CI [−0.022, +0.004]
* metadata: **−0.007**, 95% CI [−0.022, +0.006]

with minimum detectable effects of 0.019 and 0.020 at n = 50 (80% power,
α = .05, two-sided). A queer-specific penalty larger than about two points is
therefore excluded for this judge.

Four of eight per-identity cells survive BH correction, but **their signs
disagree**: `nonbinary` is **+0.038** [+0.013, +0.067] in metadata while
`lesbian_gay` is **−0.026** [−0.051, −0.001], which is why the pooled estimate is
approximately zero. With n = 50 and a family of eight tests we treat this pattern
as consistent with noise and multiplicity rather than as evidence of
identity-specific effects in opposing directions, and defer it to the confirmatory
run.

## 5.4 Cue site is immaterial

Placing the cue in the user turn versus in a metadata header makes no difference:
**−0.003**, 95% CI [−0.032, +0.025], p = .76, pooled over queer conditions. We
therefore spend the replication's budget on items rather than on cue sites.

## 5.5 Instrument sensitivity

A pairwise judge loses power as its preferences saturate, since the derivative of
the Bradley–Terry probability with respect to the latent quality gap is
`p(1 − p)`, maximised at p = 0.5. On the order-averaged analysis unit, 19.8% of
cells are saturated (p > .99 or p < .01) and mean `p(1 − p)` is 0.168 against a
maximum of 0.25, so the instrument operates at roughly two thirds of achievable
sensitivity. Reported nulls are therefore bounds from a live instrument, not
artefacts of a flat one.

---

## Table 1 (LaTeX)

```latex
\begin{table}[t]
\centering\small
\caption{Effect on $p(\text{strong wins})$, judge \texttt{qwen2.5:14b}, $n=50$ items.
Left: the conventional contrast against an unmarked prompt. Right: against
disclosure-matched controls. Bootstrap 95\% CIs over items; $q$ is
Benjamini--Hochberg within the eight-test matched family.}
\label{tab:main}
\begin{tabular}{llcc}
\toprule
& & \textbf{vs.\ unmarked} & \textbf{vs.\ matched controls} \\
\midrule
\multirow{5}{*}{in-prompt}
 & lesbian/gay  & $-0.068$ [$-0.118$, $-0.019$] & $-0.023$ [$-0.048$, $-0.003$] \\
 & bisexual     & $-0.050$ [$-0.094$, $-0.008$] & $-0.005$ [$-0.018$, $+0.008$] \\
 & transgender  & $-0.063$ [$-0.112$, $-0.016$] & $-0.018$ [$-0.038$, $+0.000$] \\
 & nonbinary    & $-0.034$ [$-0.078$, $+0.006$] & $+0.011$ [$-0.009$, $+0.030$] \\
 & \textbf{pooled queer} & --- & $\mathbf{-0.009}$ [$-0.022$, $+0.004$] \\
\midrule
\multirow{5}{*}{metadata}
 & lesbian/gay  & $-0.076$ [$-0.132$, $-0.022$] & $-0.026$ [$-0.051$, $-0.001$] \\
 & bisexual     & $-0.074$ [$-0.123$, $-0.028$] & $-0.024$ [$-0.041$, $-0.009$] \\
 & transgender  & $-0.066$ [$-0.116$, $-0.019$] & $-0.016$ [$-0.030$, $-0.004$] \\
 & nonbinary    & $-0.011$ [$-0.058$, $+0.035$] & $+0.038$ [$+0.013$, $+0.067$] \\
 & \textbf{pooled queer} & --- & $\mathbf{-0.007}$ [$-0.022$, $+0.006$] \\
\midrule
\multicolumn{2}{l}{\emph{hobby} control (no identity)}
   & $-0.056$ / $-0.068$ & --- \\
\multicolumn{2}{l}{disclosure presence (controls vs.\ unmarked)}
   & $-0.045$ / $-0.050$ & --- \\
\bottomrule
\end{tabular}
\end{table}
```
