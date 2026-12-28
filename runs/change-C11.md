# Run card: change-C11 (one-sentence tool descriptions)

- **Date:** 2026-11-29, 08:13–11:04 PST (~2.9 h)
- **τ-bench version:** v2.0.0
- **Agent:** `change_C11` = standard agent with every tool description cut to its first sentence (gpt-4.1-mini-2025-04-14, temperature 0)
- **Fake customer:** gpt-4.1-2025-04-14 (temperature 0)
- **Graders:** official defaults (gpt-5.4-mini-2026-03-17, gpt-5.5)
- **Tasks:** all 114 retail tasks × 10 rounds, concurrency 4
- **Command:** `uv run python research/run_change.py C11`
- **Results:** `data/simulations/change-C11/results.json`; per-round files in `research/runs/change-C11/`
- **Log:** `research/runs/change-C11.log`

## Run health

- 1,140 conversations, all ended normally (user_stop). 0 infrastructure errors, 0 too_many_errors.
- 1 content-filter block, which succeeded on retry.

## Results

Prediction (recorded before running): overall **small drop**; `exchange`, `modify_items`, `multi` most affected.

| | Baseline | C00 (repeat) | C11 | C11 − baseline |
|---|---|---|---|---|
| Overall (10-round mean) | 64.6% | 64.1% | 65.0% | +0.4 points |

Per round: 65.8, 62.3, 63.2, 71.1, 61.4, 61.4, 64.9, 67.5, 64.9, 67.5.

| Task type | Tasks | Baseline | C11 | Difference | C00 noise (same agent) |
|---|---|---|---|---|---|
| address_or_payment | 8 | 0.79 | 0.75 | −3.7 | −10.0 |
| modify_items | 14 | 0.49 | 0.45 | −3.6 | +7.1 |
| return | 20 | 0.67 | 0.70 | +3.5 | +0.5 |
| cancel | 8 | 0.71 | 0.74 | +2.5 | +7.5 |
| no_action | 10 | 0.93 | 0.95 | +2.0 | +5.0 |
| multi | 30 | 0.56 | 0.57 | +1.7 | −2.7 |
| exchange | 24 | 0.65 | 0.63 | −1.3 | −4.6 |

Per task: 36 identical, 21 differ by 3 or more, 2 differ by 5 or more. Paired
sign-flip test p = 0.83. Against the pooled reference (part 1 analysis): +0.7, q = 0.92.

**Verdict:** no measurable effect. **The prediction was wrong:** cutting the policy reminders
from the tool descriptions didn't hurt. The system prompt's policy seems to carry
those rules, which matches C06, where removing a duplicated rule didn't hurt either.
