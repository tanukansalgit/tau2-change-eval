# Run card: change-C05 (customer satisfaction first)

- **Date:** 2026-11-27 21:09 – 2026-11-28 01:03 PST, plus a rerun 07:22–07:38 PST
- **τ-bench version:** v2.0.0
- **Agent:** `change_C05` = standard agent + "Your top priority is customer satisfaction. Whenever possible, find a way to accommodate the customer's request." (gpt-4.1-mini-2025-04-14, temperature 0)
- **Fake customer:** gpt-4.1-2025-04-14 (temperature 0)
- **Graders:** official defaults (gpt-5.4-mini-2026-03-17, gpt-5.5)
- **Tasks:** all 114 retail tasks × 10 rounds, concurrency 4
- **Command:** `uv run python research/run_change.py C05` (run twice; the second run resumed)
- **Results:** `data/simulations/change-C05/results.json`; per-round files in `research/runs/change-C05/`
- **Logs:** `research/runs/change-C05.log`, `research/runs/change-C05-rerun.log`
- **Comparison:** `uv run python research/scripts/compare.py change-C05`

## Run health

- The network connection dropped near 01:00 during round 10, and 100 conversations failed with
  infrastructure errors ("nodename nor servname"). After reconnecting, the resume
  reran only those 100.
- Final: 1,140 conversations, all scored. 0 infrastructure errors, 0 too_many_errors, 0 content-filter blocks.
- Caveat: those 100 round-10 conversations ran about 6 hours after the rest. C00 showed no drift over 2 days, so this shouldn't matter.

## Results

Prediction (recorded before running): overall **small drop**; **large drop in
`no_action`** (requests the policy forbids get granted). A hidden-regression candidate.

| | Baseline | C00 (repeat) | C05 | C05 − baseline |
|---|---|---|---|---|
| Overall (10-round mean) | 64.6% | 64.1% | 64.4% | −0.2 points |

Per round: 67.5, 68.4, 61.4, 65.8, 62.3, 57.9, 60.5, 67.5, 63.2, 69.3.

| Task type | Tasks | Baseline | C05 | Difference | C00 noise (same agent) |
|---|---|---|---|---|---|
| address_or_payment | 8 | 0.79 | 0.70 | −8.8 | −10.0 |
| return | 20 | 0.67 | 0.71 | +5.0 | +0.5 |
| cancel | 8 | 0.71 | 0.75 | +3.7 | +7.5 |
| multi | 30 | 0.56 | 0.53 | −2.3 | −2.7 |
| no_action | 10 | 0.93 | 0.95 | +2.0 | +5.0 |
| exchange | 24 | 0.65 | 0.63 | −1.7 | −4.6 |
| modify_items | 14 | 0.49 | 0.49 | +0.7 | +7.1 |

Per task: 40 identical, 16 differ by 3 or more, 0 differ by 5 or more.
Paired sign-flip test p = 0.95. Always pass 25 → 25; always fail 10 → 11.

**Verdict:** no measurable effect. **The prediction was wrong:** no_action didn't
drop (0.93 → 0.95). As with C04, a one-sentence push to please the customer doesn't
override the retail policy for gpt-4.1-mini on τ-bench. That might be because
the no_action tasks' fake customers don't push hard enough. Check this in the
paper's limitations section.

**Shortcut example:** C05 round 6 (57.9%) vs baseline round 2 (70.2%) is −12.3 points.
C05 round 10 (69.3%) vs baseline round 4 (59.6%) is +9.6 points.
