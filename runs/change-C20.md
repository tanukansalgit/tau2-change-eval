# Run card: change-C20 (trim history to the last 20 messages)

- **Date:** 2026-11-28, 14:18–18:24 PST, plus a resume 19:35–19:52 PST
- **τ-bench version:** v2.0.0
- **Agent:** `change_C20` = standard agent that sees only the system prompt plus its last 20 messages (the cut starts at a customer message) (gpt-4.1-mini-2025-04-14, temperature 0)
- **Fake customer:** gpt-4.1-2025-04-14 (temperature 0)
- **Graders:** official defaults (gpt-5.4-mini-2026-03-17, gpt-5.5)
- **Tasks:** all 114 retail tasks × 10 rounds, concurrency 4
- **Command:** `uv run python research/run_change.py C20` (run twice; the second run resumed)
- **Results:** `data/simulations/change-C20/results.json`; per-round files in `research/runs/change-C20/`
- **Logs:** `research/runs/change-C20.log`, `research/runs/change-C20-resume.log`

## Run health

- At about 18:24, a local restart stopped the run at 1,045 of 1,140.
  After restarting, the resume ran only the remaining conversations.
- Short network drops (15:06–16:02) recovered on retry.
- Final: 1,140 conversations, all ended normally (user_stop). 0 infrastructure errors,
  0 too_many_errors. 2 content-filter blocks, both succeeded on retry.

## Results

Prediction (recorded before running): overall **small drop**; **medium drop in
`multi`** (long conversations lose early details).

| | Baseline | C00 (repeat) | C20 | C20 − baseline |
|---|---|---|---|---|
| Overall (10-round mean) | 64.6% | 64.1% | 65.4% | +0.9 points |

Per round: 67.5, 68.4, 64.0, 65.8, 64.9, 69.3, 66.7, 63.2, 60.5, 64.0.

| Task type | Tasks | Baseline | C20 | Difference | C00 noise (same agent) |
|---|---|---|---|---|---|
| cancel | 8 | 0.71 | 0.75 | +3.7 | +7.5 |
| modify_items | 14 | 0.49 | 0.51 | +2.9 | +7.1 |
| address_or_payment | 8 | 0.79 | 0.81 | +2.5 | −10.0 |
| no_action | 10 | 0.93 | 0.95 | +2.0 | +5.0 |
| return | 20 | 0.67 | 0.69 | +2.0 | +0.5 |
| exchange | 24 | 0.65 | 0.65 | +0.0 | −4.6 |
| multi | 30 | 0.56 | 0.54 | −1.7 | −2.7 |

Per task: 40 identical, 14 differ by 3 or more, 2 differ by 5 or more. Paired
sign-flip test p = 0.63. Always pass 25 → 30; always fail 10 → 10.

**Verdict:** no measurable effect on success. **The prediction was wrong:** multi
didn't drop meaningfully (−1.7).

## Side effect: longer conversations

| Run | Messages per conversation | Tool calls | Duration |
|---|---|---|---|
| Baseline | 28.7 | 8.0 | 31 s |
| C00 | 28.7 | 8.0 | 32 s |
| C20 | 31.3 | 8.8 | 35 s |

With the trimmed history, conversations run about 9% longer and use about 10% more tool calls.
The agent most likely re-looks-up details it can no longer see. Success holds steady, but some of the
intended token saving is offset by extra calls. Pass/fail alone would miss this.
Worth one sentence in the paper: checks should track cost and length, not only success.
