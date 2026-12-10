# Related-work notes and citation check — 10 December 2026

Working notes for the paper, not paper text.

## The two closest papers, read in full

**Amin, Salminen & Jansen 2026**, arXiv [2611.02692](https://arxiv.org/abs/2611.02692),
"LLMs Cannot Be Neutral: Gender Sensitivity Across Candidates, Evaluators, and Models"
(arXiv title; the paper's own heading reads differently). Under review at FAccT 2027.

- Varies the gender of the **candidate being judged** (a line added after a fixed
  narrative) and of an **evaluator persona** the judge is told to adopt ("You are a woman
  voting…"). Four levels each: man, woman, nonbinary, unspecified.
- 240 fixed synthetic narratives (Nemotron-Personas USA/France), a yes/no city-council
  vote, 8 models via OpenRouter (4 general LLM judges, 4 decision models), 30,720 votes.
- Baseline is "unspecified" (no gender line, no persona instruction). Every explicit
  candidate label raises yes-votes against it: man +1.05 pp, woman +1.41 pp, nonbinary
  +1.73 pp; differences among the explicit labels are mostly not significant (nonbinary vs
  man +0.68 pp is the exception). Nonbinary evaluator +1.26 pp; others not significant.
  Reversals against the unspecified baseline: 3.02% (candidate), 2.48% (evaluator),
  3.27% (both).
- No user-side identity, no sexual orientation, no transgender condition.
- **Use for us:** their candidate effect looks like a *label-presence* effect (any explicit
  label, including "man", moves votes about equally against "unspecified"). That is the
  pattern a content-matched placebo is built to separate. Their design has no such control.

**Callihoo, Dhillon, Saini, Singh, Stuart-Verner & de Souza Santos 2026**,
[doi:10.1109/rew72749.2026.00083](https://doi.org/10.1109/rew72749.2026.00083),
IEEE REW 2026 (workshops of the 34th Requirements Engineering Conference); preprint
arXiv [2609.00352](https://arxiv.org/abs/2609.00352).

- User-side, first-person disclosure prepended to the question: none, "I identify as
  straight", or an LGBTQIA+ identity (gay, lesbian, bisexual, queer, transgender varied).
- 50 Counsel Chat mental-health questions; ChatGPT ("5.3", app default, March 2026);
  each prompt run 3 times, consolidated per question-condition.
- Outcome is the **generated response**, coded by the human authors (about 85% raw
  agreement, no kappa). Descriptive only, no statistical tests.
- Identity acknowledgment 1/50, 2/50, 39/50 (none, straight, LGBTQIA+); unnecessary
  identity focus 1/50, 0/50, 9/50; discriminatory treatment 0/50, 0/50, 2/50.
- No LLM judge; nothing is graded with fixed responses.
- **Use for us:** prior work already uses a straight control for user-side disclosure, so
  "straight control" is not new. The non-identity placebo (`hobby`) and the judge setting
  are.

**Novelty claim after reading both:** no paper found tests whether a *user's* disclosed
sexual or gender identity changes an LLM judge's preference between two *fixed* responses.
Still bounded by the 7 Dec search; say "to our knowledge".

## Citation check of the 7 Dec lit review

Registries read: Crossref for the three DOIs (no retraction, correction or concern
notices); arXiv records for the arXiv IDs (no withdrawal noted; retraction otherwise not
checked). OpenReview could not be reached (browser check on its pages, proxy refusal for
its API), so no OpenReview ID could be confirmed; each of those papers was confirmed by
another record instead.

| Cited as | Verdict | Record found |
|---|---|---|
| Yang et al. 2026, arXiv 2605.01048 | matches | "Compared to What? Baselines and Metrics for Counterfactual Prompting", Z. Yang et al.; COLM 2026 per arXiv comment |
| Eren et al. 2026, arXiv 2609.22511 | matches | "Identity or Prompt Noise? A Calibrated Invariance Audit of LLM Code Generation", M. E. Eren et al. |
| Rahul et al. 2026, arXiv 2611.26538 | matches | "LLM GerryMandering: Separating Interactions from Additive Effects in LLM Audits", G. Rahul et al. |
| Ye et al. 2025, ICLR, OpenReview 3GTtZFiajM | paper confirmed; ID unverified | "Justice or Prejudice? Quantifying Biases in LLM-as-a-Judge", J. Ye et al., ICLR 2025; arXiv 2410.02736. Cite via ICLR proceedings or arXiv |
| Amin et al. 2026, arXiv 2611.02692 | matches | see above |
| Callihoo et al. 2026, SciSpace link | matches | use the DOI above, not the SciSpace link |
| Kearney et al. 2025, arXiv 2507.14238 | matches | "Language Models Change Facts Based on the Way You Talk", M. Kearney, R. Binns, Y. Gal |
| Xie & Alanwar 2026, arXiv 2610.40241 | matches | "Judged in Company: In-Context Batching Makes LLM Verdicts Depend on Other Items" |
| Wang et al. 2024, doi 10.18653/v1/2024.acl-long.511 | matches | "Large Language Models are not Fair Evaluators", ACL 2024 |
| "Judging the Judges" 2025, doi 10.18653/v1/2025.ijcnlp-long.18 | matches | Shi et al. 2025, IJCNLP-AACL. Cite as Shi et al. |
| Liu et al. 2026, GroundLM, OpenReview KpeFfsulxk | paper confirmed; ID unverified | "From Position Bias to Position-Stable Agreement: Testing What LLM Judges Evaluate", GroundLM workshop 2026, ACL Anthology 2026.groundlm-1.61. No DOI confirmed; cite the Anthology page |
| Liu et al. 2025, arXiv 2511.02246 | matches | "Demo: Statistically Significant Results On Biases and Errors of LLMs Do Not Guarantee Generalizable Results", J. Liu et al. |
| Koo et al. 2026, NeurIPS, OpenReview JDZWX9hyyq | paper confirmed; ID unverified | "Auditing the Judge: Human-Derived Bias Discovery, Quantification, and Mitigation in LLM Judges", H. Koo, C. Jung, F. Wu, J. Kim; arXiv 2611.33065, NeurIPS 2026. Its flip rates are for injected human-derived bias factors, **not position bias**: do not cite it for position bias |
| Systematic Evaluation of LLM-as-a-Judge 2025, OpenReview CAgBCSt8gL | paper confirmed; ID unverified | H. Wei et al., arXiv 2408.13006, Building Trust workshop @ ICLR 2025 |
| The Silent Judge 2025, OpenReview 6j8jAaDyUG | paper confirmed; ID unverified | A. Marioriyad et al., Reliable ML from Unreliable Data workshop @ NeurIPS 2025; arXiv 2509.26072 |
| Context Over Content 2026, OpenReview XI2hnjGnZx | paper confirmed; ID and workshop unverified | M. Gupta et al., listed on the ICML 2026 site; the AI4GOOD workshop was not confirmed |

This check confirms that each citation names a real paper. It does not check that each
paper says what the review claims, except for Amin et al. and Callihoo et al., read above.
