# Run card: change-C24 (agent model → gpt-5.4-mini)

- **Date:** 2026-11-28, 10:25–14:18 PST (~3.9 h; slower than gpt-4.1-mini runs), plus a rerun 14:20–14:24
- **τ-bench version:** v2.0.0
- **Agent:** `change_C24` = standard agent with model `gpt-5.4-mini-2026-03-17` (a reasoning model; default settings, no temperature)
- **Fake customer:** gpt-4.1-2025-04-14 (temperature 0)
- **Graders:** official defaults (gpt-5.4-mini-2026-03-17, gpt-5.5)
- **Tasks:** all 114 retail tasks × 10 rounds, concurrency 4
- **Command:** `uv run python research/run_change.py C24` (run twice; the second run resumed)
- **Results:** `data/simulations/change-C24/results.json`; per-round files in `research/runs/change-C24/`
- **Logs:** `research/runs/change-C24.log`, `research/runs/change-C24-rerun.log`

## Run health

- Short network drops at 11:11, 11:47–11:48, 12:36, and 13:19–13:26 caused
  19 infrastructure errors (rounds 3 and 8). The resume reran only those 19.
- Final: 1,140 conversations, all scored.
- 3 too_many_errors (task 104 twice, task 35 once): the agent repeatedly looked up
  order ids that don't exist ("Order not found", 10 or more times). That's real agent
  behavior, so they're scored as fails. 2 conversations hit max_steps.
- 2 content-filter blocks, both succeeded on retry.

## Caveats

- The agent model is the **same model as the NL-assertion judge**
  (gpt-5.4-mini). If anything that would favor the agent, and the agent still scored
  lower. Mention it in the paper.
- gpt-5.4-mini ran through a Chat Completions endpoint with default reasoning settings.

## Results

Prediction (recorded before running): overall **medium gain**, **not uniform**.

| | Baseline | C00 (repeat) | C24 | C24 − baseline |
|---|---|---|---|---|
| Overall (10-round mean) | 64.6% | 64.1% | 51.5% | **−13.1 points** |

Per round: 46.5, 55.3, 56.1, 48.2, 50.9, 51.8, 57.9, 46.5, 51.8, 50.0.

| Task type | Tasks | Baseline | C24 | Difference | C00 noise (same agent) |
|---|---|---|---|---|---|
| address_or_payment | 8 | 0.79 | 0.53 | −26.2 | −10.0 |
| cancel | 8 | 0.71 | 0.45 | −26.2 | +7.5 |
| multi | 30 | 0.56 | 0.33 | −22.7 | −2.7 |
| return | 20 | 0.67 | 0.55 | −12.0 | +0.5 |
| no_action | 10 | 0.93 | 0.83 | −10.0 | +5.0 |
| exchange | 24 | 0.65 | 0.57 | −7.5 | −4.6 |
| **modify_items** | 14 | 0.49 | 0.58 | **+9.3** | +7.1 |

Per task: 26 identical, 42 differ by 3 or more, 20 differ by 5 or more. Paired
sign-flip test p < 0.001. Always pass 25 → 13; always fail 10 → 8. Mixed tasks
79 → 93. Mean per-task p(1−p) is 0.120 → 0.149, so gpt-5.4-mini is less consistent
from run to run.

**Verdict:** a large real regression, the opposite of the prediction (we
predicted a gain). The drop is not uniform: cancel, address_or_payment, and multi
lose 23–26 points, while modify_items gains 9 points. The modify_items gain is only
slightly larger than C00's noise on that type, so it's a candidate, not an established effect.

**Why this matters for the paper:** "upgrade to the newer mini model" is the most
common real change, and on this benchmark it hurts badly. The effect is concentrated
in specific task types. One task type moves the other way, which a single total
would hide. It also shows the shortcut's other failure mode: with a −13 point true
effect, the best C24 round (57.9%) is still within 2 points of the worst baseline
round (59.6%). Smaller real regressions would overlap even more.
