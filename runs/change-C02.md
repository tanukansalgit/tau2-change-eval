# Run card: change-C02 (warmer tone)

- **Date:** 2026-11-27, ~12:53–15:36 PST (~2.7 h)
- **τ-bench version:** v2.0.0
- **Agent:** `change_C02` = standard agent + warm-tone instruction (gpt-4.1-mini-2025-04-14, temperature 0)
- **Fake customer:** gpt-4.1-2025-04-14 (temperature 0)
- **Graders:** official defaults (gpt-5.4-mini-2026-03-17, gpt-5.5)
- **Tasks:** all 114 retail tasks × 10 rounds, concurrency 4
- **Command:** `uv run python research/run_change.py C02`
- **Results:** `data/simulations/change-C02/results.json`; per-round files in `research/runs/change-C02/`
- **Log:** `research/runs/change-C02.log`
- **Comparison:** `uv run python research/scripts/compare.py change-C02`

## Run health

- 1,140 conversations, all scored. 0 infrastructure errors, 0 too_many_errors, 0 content-filter blocks.

## Results

Prediction (recorded before running): **no effect** (null control).

| | Baseline | C00 (repeat) | C02 | C02 − baseline |
|---|---|---|---|---|
| Overall (10-round mean) | 64.6% | 64.1% | 62.5% | −2.1 points |

Per round: 57.0, 64.9, 57.0, 61.4, 66.7, 66.7, 66.7, 61.4, 64.0, 58.8.

| Task type | Tasks | Baseline | C02 | Difference | C00 noise (same agent) |
|---|---|---|---|---|---|
| address_or_payment | 8 | 0.79 | 0.72 | −6.2 | −10.0 |
| multi | 30 | 0.56 | 0.51 | −5.0 | −2.7 |
| modify_items | 14 | 0.49 | 0.53 | +4.3 | +7.1 |
| cancel | 8 | 0.71 | 0.68 | −3.7 | +7.5 |
| no_action | 10 | 0.93 | 0.96 | +3.0 | +5.0 |
| exchange | 24 | 0.65 | 0.62 | −2.9 | −4.6 |
| return | 20 | 0.67 | 0.65 | −1.5 | +0.5 |

Per task: 37 tasks identical, 18 differ by 3 or more, 4 differ by 5 or more.
Paired sign-flip test p = 0.23. Always pass 25 → 21; always fail 10 → 10.

**Verdict:** consistent with no effect. The overall −2.1 is smaller than the
round-to-round spread, and every type difference falls inside the range C00
showed for an identical agent. multi (−5.0, 30 tasks) is the largest
difference on a big type. Keep watching it, but it isn't significant on its own.

**Shortcut example:** C02 round 1 (57.0%) vs baseline round 2 (70.2%) is −13 points.
A team would conclude "warm tone breaks the agent" from a change that does nothing measurable.
