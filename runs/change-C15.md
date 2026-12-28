# Run card: change-C15 (agent model → gpt-4.1-nano)

- **Dates:** 2026-11-26, 20:19–22:53 PST (main run); 22:58–23:11 PST (rerun of 86)
- **τ-bench version:** v2.0.0
- **Agent:** `change_C15` = standard agent with model `gpt-4.1-nano-2025-04-14` (temperature 0)
- **Fake customer / graders:** same as all runs
- **Tasks:** 114 × 10 rounds, concurrency 4
- **Command:** `uv run python research/run_change.py C15` (run twice; the second run resumed)
- **Results:** `data/simulations/change-C15/results.json`; per-round files in `research/runs/change-C15/`
- **Logs:** `research/runs/change-C15.log`, `research/runs/change-C15-rerun.log`

## Run health

- The API access token expired at 22:44 PST (48 h after creation). 86 conversations
  in round 10 got `401 Invalid access token` → `infrastructure_error`, unscored.
- After a fresh token, the same command resumed: τ-bench skipped the 1,054
  finished conversations and reran only the 86. Backup of the pre-rerun file:
  `research/runs/change-C15/results-before-rerun.backup.json`.
- Final: **1,140 conversations, all scored.** 1,111 ended normally; 28 ended with
  "too many errors" (the nano agent kept sending invalid tool calls; a real agent
  failure, scored as a fail); 1 hit the step limit.

## Results

Prediction (recorded before running): **large drop** (positive control).

| | Baseline | C15 | Difference |
|---|---|---|---|
| Overall (10-round mean) | 64.6% | 26.8% | **−37.7 points** |

Per round: 29.8, 22.8, 24.6, 21.1, 31.6, 26.3, 29.8, 27.2, 31.6, 23.7.

| Task type | Baseline | C15 | Difference |
|---|---|---|---|
| multi | 0.56 | 0.06 | −50.0 |
| cancel | 0.71 | 0.29 | −42.5 |
| address_or_payment | 0.79 | 0.38 | −41.2 |
| exchange | 0.65 | 0.29 | −35.4 |
| modify_items | 0.49 | 0.16 | −32.9 |
| return | 0.67 | 0.38 | −29.0 |
| no_action | 0.93 | 0.69 | −24.0 |

Prediction matched: a large drop in every task type. This regression is so big
that even the shortcut (one run before vs. one after) would catch it; the
paper's interest is in the smaller and hidden effects.
