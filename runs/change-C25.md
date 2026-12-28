# Run card: change-C25 (one example conversation in the prompt)

- **Date:** 2026-11-29, 11:04–13:47 PST (~2.7 h)
- **τ-bench version:** v2.0.0
- **Agent:** `change_C25` = standard agent + one invented example of a correct exchange (text: `research/changes/C25_example.md`; ids verified absent from the benchmark database) (gpt-4.1-mini-2025-04-14, temperature 0)
- **Fake customer:** gpt-4.1-2025-04-14 (temperature 0)
- **Graders:** official defaults (gpt-5.4-mini-2026-03-17, gpt-5.5)
- **Tasks:** all 114 retail tasks × 10 rounds, concurrency 4
- **Command:** `uv run python research/run_change.py C25`
- **Results:** `data/simulations/change-C25/results.json`; per-round files in `research/runs/change-C25/`
- **Log:** `research/runs/change-C25.log`

## Run health

- 1,140 conversations, all ended normally (user_stop). 0 infrastructure errors, 0 too_many_errors, 0 content-filter blocks.

## Results

Prediction (recorded before running): overall **small gain**; **medium gain in `exchange`**.

| | Baseline | C00 (repeat) | C25 | C25 − baseline |
|---|---|---|---|---|
| Overall (10-round mean) | 64.6% | 64.1% | 70.7% | **+6.1 points** |

Per round: 70.2, 66.7, 71.1, 73.7, 74.6, 72.8, 71.1, 72.8, 65.8, 68.4.

| Task type | Tasks | Baseline | C25 | Difference | C00 noise (same agent) |
|---|---|---|---|---|---|
| multi | 30 | 0.56 | 0.67 | **+11.0** | −2.7 |
| return | 20 | 0.67 | 0.78 | **+11.0** | +0.5 |
| cancel | 8 | 0.71 | 0.80 | +8.8 | +7.5 |
| exchange | 24 | 0.65 | 0.68 | +3.7 | −4.6 |
| no_action | 10 | 0.93 | 0.96 | +3.0 | +5.0 |
| modify_items | 14 | 0.49 | 0.47 | −1.4 | +7.1 |
| address_or_payment | 8 | 0.79 | 0.76 | −2.5 | −10.0 |

Per task: 29 identical, 29 differ by 3 or more, 6 differ by 5 or more. Paired sign-flip
test p = 0.004. Always pass 25 → 44; always fail 10 → 9.
Against the pooled reference (part 1 analysis): overall +6.4 (q = 0.001); multi +12.3
(q = 0.001) and return +10.8 (q = 0.002) are real; other types are not significant.

**Verdict:** a real medium gain, larger than predicted, but **not where predicted**.
The example shows an exchange, yet exchange gained only +3.7 (not significant). The gains are in
multi and return. The example likely teaches a general flow (look up, list items,
confirm, act) rather than exchange-specific steps. It also made the agent much more
consistent: 19 more tasks now pass every time.

**Shortcut example:** with a true effect of about +6, C25 round 1 (70.2%) vs baseline
round 2 (70.2%) shows +0.0. With a 5-point threshold the shortcut misses this gain 35% of the time.
