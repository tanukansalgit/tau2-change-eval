# Run card: change-C09 (reorder policy sections)

- **Date:** 2026-11-27, 15:36–18:20 PST (~2.7 h)
- **τ-bench version:** v2.0.0
- **Agent:** `change_C09` = standard agent with policy sections reordered, same text (gpt-4.1-mini-2025-04-14, temperature 0)
- **Fake customer:** gpt-4.1-2025-04-14 (temperature 0)
- **Graders:** official defaults (gpt-5.4-mini-2026-03-17, gpt-5.5)
- **Tasks:** all 114 retail tasks × 10 rounds, concurrency 4
- **Command:** `uv run python research/run_change.py C09`
- **Results:** `data/simulations/change-C09/results.json`; per-round files in `research/runs/change-C09/`
- **Log:** `research/runs/change-C09.log`
- **Comparison:** `uv run python research/scripts/compare.py change-C09`

## Run health

- 1,140 conversations, all scored. 0 infrastructure errors.
- 1 conversation ended with too_many_errors (task 91, round 2) and was scored as a fail.
- 1 content-filter block, which succeeded on retry.

## Results

Prediction (recorded before running): **no effect** (null control).

| | Baseline | C00 (repeat) | C09 | C09 − baseline |
|---|---|---|---|---|
| Overall (10-round mean) | 64.6% | 64.1% | 65.6% | +1.1 points |

Per round: 64.0, 63.2, 64.9, 67.5, 65.8, 67.5, 62.3, 64.0, 66.7, 70.2.

| Task type | Tasks | Baseline | C09 | Difference | C00 noise (same agent) |
|---|---|---|---|---|---|
| cancel | 8 | 0.71 | 0.84 | +12.5 | +7.5 |
| return | 20 | 0.67 | 0.77 | +10.0 | +0.5 |
| multi | 30 | 0.56 | 0.49 | −6.7 | −2.7 |
| address_or_payment | 8 | 0.79 | 0.84 | +5.0 | −10.0 |
| modify_items | 14 | 0.49 | 0.45 | −3.6 | +7.1 |
| no_action | 10 | 0.93 | 0.96 | +3.0 | +5.0 |
| exchange | 24 | 0.65 | 0.65 | +0.0 | −4.6 |

Per task: 41 identical, 16 differ by 3 or more, 3 differ by 5 or more.
Paired sign-flip test p = 0.58.

**Verdict on the average:** no effect, as predicted (+1.1).

## Unexpected: the change made per-task results more all-or-nothing

| Run | Always pass | Always fail | Mixed | Mean per-task p(1−p) |
|---|---|---|---|---|
| Baseline | 25 | 10 | 79 | 0.120 |
| C00 (same agent) | 27 | 9 | 78 | 0.117 |
| C02 | 21 | 10 | 83 | 0.121 |
| **C09** | **35** | **16** | **63** | **0.101** |
| C14 (bigger model) | 43 | 7 | 64 | 0.091 |
| C15 (smaller model) | 7 | 44 | 63 | 0.095 |

Reordering the text left the average unchanged, but 16 tasks stopped being
coin-flips: some now always pass and others always fail. The identical-agent
repeat (C00) barely moved this measure (0.120 → 0.117), so the shift looks real.
It still needs confirming before it's claimed. Possible check: a second
reorder variant, or a test on the always-pass and always-fail counts.

The return (+10.0, 20 tasks) and multi (−6.7, 30 tasks) differences are larger
than C00's noise on those types. Together they suggest the reorder moves success
between task types and leaves the total unchanged. **This is the paper's core
case: totals say "no change", while specific task types got better or worse.**
These are still candidates, not established effects. Step 6 should test them with
the per-type method, using C00 as the noise calibration.
