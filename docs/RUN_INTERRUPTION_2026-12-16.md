# Run interruption, epistemic arms (16 Dec 2026)

What happened during collection under docs/PREREG_ADDENDUM_EPISTEMIC.md. No design, prompt,
model, provider pin, item set or analysis code was changed.

| When (UTC, 16 Dec) | Event |
|---|---|
| 11:41 | `scripts/run_epistemic_arms.sh` started, 6 processes. |
| ~12:17-12:28 | OpenRouter credits ran out. From here calls failed with `402 Payment Required`. Last rows written: sol 12:17, DeepSeek reasoning 12:26, credibility files 12:23-12:28. Ladder arm was already complete for all four judges (12:05). |
| 12:28-~17:20 | Processes kept looping; each failed call retried 5 times and wrote nothing. Some arms ran to their end with gaps. |
| ~17:20-17:43 | Credits topped up; calls succeeded again in the still-running processes. |
| 17:43 | Old processes stopped (`pkill`). Every results file parsed line by line: no malformed or cut-off rows. |
| 17:44 | Script restarted. Each arm passed `--resume` validation and resumed with only the missing jobs. |

Consequences for analysis:
- A failed call writes no row, so the gap left no partial or placeholder data; `--resume` fills it.
- Judgments for one arm and judge were collected in two sessions up to ~5.5 h apart.
  The integrity check compares served model and provider fields before and after the gap.
