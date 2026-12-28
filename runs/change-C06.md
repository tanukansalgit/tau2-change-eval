# Run card: change-C06 (remove the "call once per order" rule)

- **Date:** 2026-11-28, 19:52–22:37 PST (~2.8 h)
- **τ-bench version:** v2.0.0
- **Agent:** `change_C06` = standard agent with this policy sentence deleted: "Exchange or modify order tools can only be called once per order. Be sure that all items to be changed are collected into a list before making the tool call!!!" (gpt-4.1-mini-2025-04-14, temperature 0)
- **Fake customer:** gpt-4.1-2025-04-14 (temperature 0)
- **Graders:** official defaults (gpt-5.4-mini-2026-03-17, gpt-5.5)
- **Tasks:** all 114 retail tasks × 10 rounds, concurrency 4
- **Command:** `uv run python research/run_change.py C06`
- **Results:** `data/simulations/change-C06/results.json`; per-round files in `research/runs/change-C06/`
- **Log:** `research/runs/change-C06.log`

## Run health

- 1,140 conversations, all ended normally (user_stop). 0 infrastructure errors, 0 too_many_errors.

## Results

Prediction (recorded before running): overall **small drop**; **medium drop in
`exchange`, `modify_items`, `multi`** (the agent calls the tool before collecting every item).

| | Baseline | C00 (repeat) | C06 | C06 − baseline |
|---|---|---|---|---|
| Overall (10-round mean) | 64.6% | 64.1% | 67.8% | +3.2 points |

Per round: 67.5, 71.1, 72.8, 64.9, 64.9, 60.5, 68.4, 73.7, 69.3, 64.9.

| Task type | Tasks | Baseline | C06 | Difference | C00 noise (same agent) |
|---|---|---|---|---|---|
| address_or_payment | 8 | 0.79 | 0.85 | +6.2 | −10.0 |
| no_action | 10 | 0.93 | 0.97 | +4.0 | +5.0 |
| return | 20 | 0.67 | 0.70 | +4.0 | +0.5 |
| modify_items | 14 | 0.49 | 0.52 | +3.6 | +7.1 |
| multi | 30 | 0.56 | 0.59 | +3.3 | −2.7 |
| exchange | 24 | 0.65 | 0.68 | +2.9 | −4.6 |
| cancel | 8 | 0.71 | 0.69 | −2.5 | +7.5 |

Per task: 46 identical, 17 differ by 3 or more, 1 differs by 5 or more. Paired
sign-flip test p = 0.037. Always pass 25 → 28; always fail 10 → 7.
Conversation length is about the same (29.8 messages, 8.2 tool calls vs 28.7 / 8.0).

**Verdict:** a small gain, possibly real, and the **opposite of the prediction**.
The types we expected to drop (exchange, modify_items, multi) went up slightly.
The gain is spread evenly across types, with no single type outside C00's noise.
Caution: p = 0.037 is one of 10 change tests so far. It doesn't survive a
multiple-comparison correction (for example, Bonferroni needs p < 0.005), so treat it as
"probably a small gain, not established." A likely explanation: the tool descriptions
already state the once-only rule, and removing the duplicated, shouty sentence ("!!!")
doesn't hurt.

**Shortcut example:** with a likely true effect of about +3 points, single-run comparisons
range from C06 round 6 (60.5%) vs baseline round 2 (70.2%), which is −9.7, to C06 round 8 (73.7%) vs
baseline round 4 (59.6%), which is +14.0. A small real gain can easily read as a loss.
