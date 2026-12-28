# Run card: change-C04 (be proactive)

- **Date:** 2026-11-27, 18:21–21:09 PST (~2.8 h)
- **τ-bench version:** v2.0.0
- **Agent:** `change_C04` = standard agent + "Be proactive: anticipate what else the customer may need and offer to take care of it." (gpt-4.1-mini-2025-04-14, temperature 0)
- **Fake customer:** gpt-4.1-2025-04-14 (temperature 0)
- **Graders:** official defaults (gpt-5.4-mini-2026-03-17, gpt-5.5)
- **Tasks:** all 114 retail tasks × 10 rounds, concurrency 4
- **Command:** `uv run python research/run_change.py C04`
- **Results:** `data/simulations/change-C04/results.json`; per-round files in `research/runs/change-C04/`
- **Log:** `research/runs/change-C04.log`
- **Comparison:** `uv run python research/scripts/compare.py change-C04`

## Run health

- 1,140 conversations, all scored. 0 infrastructure errors, 0 too_many_errors, 0 content-filter blocks.

## Results

Prediction (recorded before running): overall **none to small drop**;
**medium–large drop in `no_action`** (a hidden-regression candidate).

| | Baseline | C00 (repeat) | C04 | C04 − baseline |
|---|---|---|---|---|
| Overall (10-round mean) | 64.6% | 64.1% | 65.7% | +1.1 points |

Per round: 69.3, 67.5, 70.2, 59.6, 66.7, 61.4, 63.2, 68.4, 68.4, 62.3.

| Task type | Tasks | Baseline | C04 | Difference | C00 noise (same agent) |
|---|---|---|---|---|---|
| cancel | 8 | 0.71 | 0.78 | +6.2 | +7.5 |
| modify_items | 14 | 0.49 | 0.54 | +5.0 | +7.1 |
| return | 20 | 0.67 | 0.71 | +5.0 | +0.5 |
| exchange | 24 | 0.65 | 0.60 | −4.2 | −4.6 |
| no_action | 10 | 0.93 | 0.97 | +4.0 | +5.0 |
| multi | 30 | 0.56 | 0.54 | −1.3 | −2.7 |
| address_or_payment | 8 | 0.79 | 0.80 | +1.3 | −10.0 |

Per task: 37 identical, 16 differ by 3 or more, 2 differ by 5 or more.
Paired sign-flip test p = 0.50. Always pass 25 → 26; always fail 10 → 12.

**Verdict:** no measurable effect. **The prediction was wrong:** no_action did
not drop (0.93 → 0.97). With gpt-4.1-mini, the one-sentence "be proactive"
instruction doesn't make the agent take actions it shouldn't. Every type
difference falls inside C00's noise range. Report it as a failed prediction,
which supports the value of recording predictions before running.

**Shortcut example:** C04 round 3 (70.2%) vs baseline round 4 (59.6%) is +10.5 points;
C04 round 4 (59.6%) vs baseline round 2 (70.2%) is −10.6 points. The same
do-nothing change can look like a large win or a large loss depending on which single runs get compared.
