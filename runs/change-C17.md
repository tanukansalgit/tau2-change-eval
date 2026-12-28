# Run card: change-C17 (tool descriptions: "Do NOT call this tool if…")

- **Date:** 2026-11-28, 07:38–10:22 PST (~2.7 h)
- **τ-bench version:** v2.0.0
- **Agent:** `change_C17` = standard agent, each action tool's description extended with "Do NOT call this tool if…" conditions taken from the policy (gpt-4.1-mini-2025-04-14, temperature 0)
- **Fake customer:** gpt-4.1-2025-04-14 (temperature 0)
- **Graders:** official defaults (gpt-5.4-mini-2026-03-17, gpt-5.5)
- **Tasks:** all 114 retail tasks × 10 rounds, concurrency 4
- **Command:** `uv run python research/run_change.py C17`
- **Results:** `data/simulations/change-C17/results.json`; per-round files in `research/runs/change-C17/`
- **Log:** `research/runs/change-C17.log`
- **Comparison:** `uv run python research/scripts/compare.py change-C17`

## Run health

- 1,140 conversations, all scored. 0 infrastructure errors, 0 too_many_errors, 0 content-filter blocks.

## Results

Prediction (recorded before running): overall **none**; **no_action up**;
**cancel, return, address_or_payment down** (an over-cautious agent).

| | Baseline | C00 (repeat) | C17 | C17 − baseline |
|---|---|---|---|---|
| Overall (10-round mean) | 64.6% | 64.1% | 65.9% | +1.3 points |

Per round: 67.5, 62.3, 66.7, 68.4, 68.4, 69.3, 64.0, 61.4, 67.5, 63.2.

| Task type | Tasks | Baseline | C17 | Difference | Predicted | C00 noise (same agent) |
|---|---|---|---|---|---|---|
| address_or_payment | 8 | 0.79 | 0.85 | +6.2 | down | −10.0 |
| cancel | 8 | 0.71 | 0.65 | −6.2 | down | +7.5 |
| no_action | 10 | 0.93 | 0.98 | +5.0 | up | +5.0 |
| multi | 30 | 0.56 | 0.59 | +3.7 | — | −2.7 |
| return | 20 | 0.67 | 0.69 | +2.0 | down | +0.5 |
| exchange | 24 | 0.65 | 0.63 | −1.7 | — | −4.6 |
| modify_items | 14 | 0.49 | 0.48 | −0.7 | — | +7.1 |

Per task: 36 identical, 16 differ by 3 or more, 3 differ by 5 or more.
Paired sign-flip test p = 0.47. Always pass 25 → 28; always fail 10 → 9.

**Verdict:** overall no effect, as predicted. The type-level predictions went
in the predicted direction for cancel and no_action, and in the opposite direction
for address_or_payment and return. Every type difference is inside C00's noise
range. That noise is as large as ±10 points on the small types, so none of
these can be called an effect. C16 (the "Call only when…" twin) is needed
before saying anything about framing.

**Shortcut example:** C17 round 6 (69.3%) vs baseline round 4 (59.6%) is +9.6 points.
C17 round 8 (61.4%) vs baseline round 2 (70.2%) is −8.8 points.
