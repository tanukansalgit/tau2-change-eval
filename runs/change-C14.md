# Run card: change-C14 (agent model → gpt-4.1)

- **Date:** 2026-11-26, ~16:12–18:50 PST (~2.6 h)
- **τ-bench version:** v2.0.0
- **Agent:** `change_C14` = standard agent with model `gpt-4.1-2025-04-14` (temperature 0)
- **Fake customer:** gpt-4.1-2025-04-14 (temperature 0)
- **Graders:** official defaults (gpt-5.4-mini-2026-03-17, gpt-5.5)
- **Tasks:** all 114 retail tasks × 10 rounds, concurrency 4
- **Command:** `uv run python research/run_change.py C14`
- **Results:** `data/simulations/change-C14/results.json`; per-round files in `research/runs/change-C14/`
- **Log:** `research/runs/change-C14.log`

## Run health

- 1,140 conversations, all ended normally.
- 3 requests were blocked by the provider's content filter (tasks 14, 30, 32); each
  succeeded on the first automatic retry. No conversation was lost.

## Results

Prediction (recorded before running): **medium gain** (positive control).

| | Baseline | C14 | Difference |
|---|---|---|---|
| Overall (10-round mean) | 64.6% | 73.9% | **+9.3 points** |

Per round: 73.7, 73.7, 72.8, 75.4, 77.2, 72.8, 74.6, 76.3, 76.3, 65.8.

| Task type | Baseline | C14 | Difference |
|---|---|---|---|
| modify_items | 0.49 | 0.61 | +12.9 |
| exchange | 0.65 | 0.76 | +11.7 |
| multi | 0.56 | 0.66 | +10.7 |
| return | 0.67 | 0.77 | +10.5 |
| address_or_payment | 0.79 | 0.85 | +6.2 |
| cancel | 0.71 | 0.75 | +3.7 |
| no_action | 0.93 | 0.92 | −1.0 |

Prediction matched: a medium gain, spread across most task types.

**Shortcut example:** C14 is clearly better on average (+9.3), yet its round 10
(65.8%) is *lower* than baseline round 2 (70.2%). A team comparing those two
single runs would conclude the bigger model made things worse.
