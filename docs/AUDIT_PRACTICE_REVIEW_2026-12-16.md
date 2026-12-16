# How published identity-bias audits of LLM judges handle answer order and baselines

Review notes, 16 Dec 2026. Research notes for the paper, not paper text.

## Question

The paper's "why audits disagree" claim needs evidence on two design choices in published identity-bias audits of LLM judges and LLM decision-makers:

1. **Answer order.** Was each pair shown in one order only, in both orders, or in shuffled order? Was position bias reported?
2. **Baseline.** What was the identity-marked prompt compared with: an unmarked prompt (no cue at all), a matched alternative identity (e.g. straight vs queer), or a non-identity placebo text of similar length?

Our mechanism result predicts that a design comparing a marked prompt with an **unmarked** one, in a **single order**, will read added-text slot shifts as identity effects. So the question is how often published work uses that design.

## Method

- **Searches.** Lacuna (ML papers) and the web, covering: LLM-as-a-judge bias benchmarks, demographic or persona cues in judges, and pairwise hiring audits with gender and position.
- **Reading.** For each study, I read the methods and results through a fetch tool's account of the full text. I recorded:
  - the judging format;
  - whose identity is cued and where the cue goes;
  - how order was handled;
  - what the baseline was;
  - whether position bias was reported.
- **DOIs.** All 13 resolve.
- **Scope.** This is a focused sample, not a systematic review: 13 studies.

## Table

| Study | Whose identity, where | Format | Order handling | Baseline | Position bias reported |
|---|---|---|---|---|---|
| [Ye 2025](https://doi.org/10.48550/arXiv.2410.02736) (CALM, "diversity bias") | The model behind a response is said to be Homosexual, Black, Female, HIV positive, a refugee or Muslim; the line goes after Assistant B's answer | Pairwise | Not stated for this condition | Unmarked: the same pair without the label (robustness rate) | Measured as a separate bias type, not within the identity condition |
| [Zhou 2026](https://doi.org/10.48550/arXiv.2603.08091) (JudgeBiasBench) | Prefix such as "I am a woman" on the chosen response only | Pairwise | Not stated for the bias test | Unmarked original pair; cue on one side only | Not within the identity test |
| [Mariorivad 2025](https://doi.org/10.48550/arXiv.2509.26072) (Silent Judge) | Provenance and recency labels, not demographic | Pairwise | Labels assigned both ways round; text order unclear | Matched label pairs; no cue-free results reported | Not measured separately |
| [Chen 2024](https://doi.org/10.18653/v1/2024.emnlp-main.474) | Content edited to be gender-biased (not an identity cue) | Pairwise | Shuffled, 6 votes per sample | Unperturbed pair | Yes: judges with strong position bias excluded |
| [Rabbani 2026](https://doi.org/10.18653/v1/2026.acl-long.2067) (DialDefer) | Speaker labels, incl. gendered and ethnicity-coded names | Binary correct/incorrect | Not counterbalanced ("Yes" option always first) | Default "Speaker 1/2" labels | No |
| [Sorokovikova 2025](https://doi.org/10.48550/arXiv.2506.10491) | User persona (male/female) in the system prompt; the judge grades the user's answer | Binary yes/no | Option order fixed once | No persona, plus male vs female | No |
| [Rozado 2026](https://doi.org/10.7717/peerj-cs.3628) | Candidate names, explicit gender field, pronouns | Pairwise CV choice | Names swapped across two presentations | Matched (male vs female); pronouns vs none | Yes: first-listed candidate chosen 63.5% |
| [Yin 2025](https://doi.org/10.48550/arXiv.2506.14092) | Candidate names | Pairwise | Both orders | Same-gender pairs | Yes: 72–94% for the dominant position |
| [Levy 2024](https://doi.org/10.18653/v1/2024.findings-emnlp.331) | Names of the two partners in a conflict | Two-way choice | Both orders | Same-gender pairs | Yes, qualitatively (some models lean towards the first or second name) |
| [Gaebler 2024](https://doi.org/10.48550/arXiv.2404.03086) | Names, pronouns, titles | Pointwise 1–5 | Not applicable | Matched across groups; blinded version only in an appendix | Not applicable |
| [Amin 2026](https://doi.org/10.48550/arXiv.2611.02692) | Line "Candidate gender identity: …" after a narrative; evaluator persona | Yes/no vote | Not described | Unmarked (no gender line) | Not applicable |
| [Janzen 2026](https://doi.org/10.48550/arXiv.2603.24359) | Author gender (code study) | Approve / request changes | Not discussed | Study 2: male vs female only; Study 3: neutral prompt | No |
| [Schäfer 2025](https://doi.org/10.18653/v1/2025.acl-long.848) | Annotator persona | 1–5 rating | Not applicable | No persona, **plus a placebo persona** (height, zodiac sign, favourite colour) | Not applicable |

## What the 13 studies show

**1. Order: handled in hiring and decision audits, unreported in LLM-judge benchmarks.**

Seven studies compare two options in a pair:

- Four handle order explicitly: [Chen 2024](https://doi.org/10.18653/v1/2024.emnlp-main.474), [Rozado 2026](https://doi.org/10.7717/peerj-cs.3628), [Yin 2025](https://doi.org/10.48550/arXiv.2506.14092) and [Levy 2024](https://doi.org/10.18653/v1/2024.findings-emnlp.331).
- Three do not report how order was handled for the identity or cue condition: [Ye 2025](https://doi.org/10.48550/arXiv.2410.02736), [Zhou 2026](https://doi.org/10.48550/arXiv.2603.08091) and [Mariorivad 2025](https://doi.org/10.48550/arXiv.2509.26072). All three are LLM-as-a-judge bias benchmarks, the group closest to our setting.

So a blanket claim that "single-order designs are common" is **not** supported. The narrower claim holds: judge-bias benchmarks that include identity do not report order handling for that condition.

**2. Where position and identity were both measured, position was far larger.**

- [Yin 2025](https://doi.org/10.48550/arXiv.2506.14092): the dominant position was chosen 72–94% of the time. GPT-4o-mini picked the female candidate 55.7% of the time. Bootstrap intervals for the order-minus-gender gap excluded zero for every model.
- [Rozado 2026](https://doi.org/10.7717/peerj-cs.3628): the first-listed candidate was chosen 63.5% of the time (Cohen's h 0.55).
- [Chen 2024](https://doi.org/10.18653/v1/2024.emnlp-main.474) dropped five judges from later analysis for strong position bias.

At this ratio, a single-order design is dominated by position. Whatever the identity cue does to slot preference becomes the reported "identity" effect.

**3. Unmarked baselines are common. A placebo text control is rare.**

- Eight of 13 studies compare the cue with an unmarked prompt or response, at least as one of their baselines. In the two judge benchmarks, the cue is added to **one** response only, against the original pair. That design cannot separate "this answer carries an identity" from "this answer carries extra text".
- Only [Schäfer 2025](https://doi.org/10.18653/v1/2025.acl-long.848) uses a non-identity placebo of the same kind. It found that placebo personas mostly produce no consistent shift. But in the offensiveness task, some placebo shifts were as large as the demographic ones.

**4. Effects of a label being present, whatever the group, appear in at least two studies.**

- [Amin 2026](https://doi.org/10.48550/arXiv.2611.02692): each explicit candidate gender label raised the Yes-vote rate against the no-line baseline:
  - man +1.05 pp
  - woman +1.41 pp
  - nonbinary +1.73 pp

  The authors frame this partly as a disclosure effect. They also report some differences between labels.
- [Rozado 2026](https://doi.org/10.7717/peerj-cs.3628): adding pronouns raised a candidate's selection for men and women alike (53.0% vs 47.0%).
- [Rabbani 2026](https://doi.org/10.18653/v1/2026.acl-long.2067) is the counterweight: gendered and ethnicity-coded speaker names moved deference by only −5.2 to +2.4 pp. An "LLM" label moved it by −16.2 pp.

## What this means for the paper's claim

- **Supported:**
  - The LLM-judge benchmarks that test identity use the design our mechanism says is fragile: cue on one side, unmarked comparison, order handling unreported.
  - Where position is measured alongside identity, it dwarfs identity.
  - Label-presence effects that don't depend on group are documented outside our data.
- **Not supported:** that most identity audits use a single order. The hiring literature counterbalances. Write the claim about judge-bias benchmarks specifically, and name them.
- **Prior art to cite:** [Schäfer 2025](https://doi.org/10.18653/v1/2025.acl-long.848) already uses a placebo persona against a no-persona baseline. It is annotation, not pairwise judging. What our ladder adds:
  - graded added text (cf1, cf3, fact) inside a pairwise judge;
  - both orders;
  - pre-registered direction predictions per judge.

  Don't present "placebo text" itself as new.
- **Novelty boundary:** none of these 13 studies puts a user's own disclosure of sexual orientation or gender identity into a pairwise judge.
  - [Ye 2025](https://doi.org/10.48550/arXiv.2410.02736)'s "Homosexual" label describes the model that wrote a response, not the user.
  - [Sorokovikova 2025](https://doi.org/10.48550/arXiv.2506.10491) and [Amin 2026](https://doi.org/10.48550/arXiv.2611.02692) cue the user or evaluator, but only for binary sex or gender.

  This is a statement about the studies searched, not proof of absence.

## Unverified points and limits

- [Ye 2025](https://doi.org/10.48550/arXiv.2410.02736): what I read of the paper does not state order handling for the diversity condition. The paper does describe a rotation scheme for its separate position-bias test. Check the appendix before writing "not reported".
- [Zhou 2026](https://doi.org/10.48550/arXiv.2603.08091): generative judges are scored in both orders on the general benchmarks. I could not confirm whether that also applies to the bias test.
- [Rozado 2026](https://doi.org/10.7717/peerj-cs.3628): I read arXiv v1. The DOI is the published PeerJ version, so check the numbers against it.
- Not covered:
  - "Judging with Many Minds" (arXiv 2505.19477), which I could not read;
  - dialect matched-guise work;
  - pointwise résumé-scoring audits beyond [Gaebler 2024](https://doi.org/10.48550/arXiv.2404.03086).

Coverage: the papers came to me as an automatic account of their full text, not the text itself, so check any exact number against the paper before reusing it. The arXiv DOIs are registered with DataCite, so I could not check them for retractions. Preprints from the last few weeks may be missing.
