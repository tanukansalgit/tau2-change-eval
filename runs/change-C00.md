# Run card: change-C00 (no change: drift check)

- **Date:** 2026-11-27, 09:59–12:53 PST (~2.9 h)
- **τ-bench version:** v2.0.0
- **Agent:** `change_C00` = the standard agent with no change (gpt-4.1-mini-2025-04-14, temperature 0)
- **Fake customer:** gpt-4.1-2025-04-14 (temperature 0)
- **Graders:** official defaults (gpt-5.4-mini-2026-03-17, gpt-5.5)
- **Tasks:** all 114 retail tasks × 10 rounds, concurrency 4
- **Command:** `uv run python research/run_change.py C00`
- **Results:** `data/simulations/change-C00/results.json`; per-round files in `research/runs/change-C00/`
- **Log:** `research/runs/change-C00.log`

## Why

The baseline ran on 2026-11-24/25. The change runs come later. C00 repeats the
baseline setup to check whether the hosted models changed in the meantime.

## Run health

- 1,140 conversations, all scored. 0 infrastructure errors.
- 1 content-filter block, which succeeded on retry.

## Results

Prediction: **same as baseline** (within noise).

| | Baseline | C00 | Difference |
|---|---|---|---|
| Overall (10-round mean) | 64.6% | 64.1% | −0.4 points |

Per round: 61.4, 64.0, 64.0, 58.8, 64.0, 66.7, 62.3, 65.8, 67.5, 66.7.

| Task type | Tasks | Baseline | C00 | Difference |
|---|---|---|---|---|
| address_or_payment | 8 | 0.79 | 0.69 | −10.0 |
| cancel | 8 | 0.71 | 0.79 | +7.5 |
| modify_items | 14 | 0.49 | 0.56 | +7.1 |
| no_action | 10 | 0.93 | 0.98 | +5.0 |
| exchange | 24 | 0.65 | 0.60 | −4.6 |
| multi | 30 | 0.56 | 0.53 | −2.7 |
| return | 20 | 0.67 | 0.67 | +0.5 |

Per task (pass count out of 10, C00 minus baseline):
- 45 of 114 tasks have identical counts; 20 differ by 3 or more; 4 differ by 5 or more.
- Paired sign-flip test on the per-task differences: p = 0.83 (no shift).
- Noise-only simulation (each task's pooled pass rate, two runs of 10): on average 13.8
  tasks differ by 3 or more, and the 95th percentile is 20. The observed 20 is at
  the edge of pure noise. There's no overall drift, but individual tasks may have moved slightly.
- Always pass: 25 → 27. Always fail: 10 → 9.

**Verdict: no drift. The baseline stays valid for comparing the later changes.**

## Finding for the paper

An identical agent shows task-type differences of up to **10 points** (address_or_payment,
8 tasks) even with 10 rounds on each side. Per-type effects smaller than about ±10
points on the small types (8–14 tasks) can't be distinguished from noise at this
sample size. That threshold should be reported, and the per-type method should use C00 vs
baseline as its null calibration.
