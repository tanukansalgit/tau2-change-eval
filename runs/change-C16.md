# Run card: change-C16 (tool descriptions: "Call this tool only when…")

- **Date:** 2026-11-28 22:37–22:58 PST (the token expired), resumed 2026-11-28 23:50 – 2026-11-29 02:15 PST
- **τ-bench version:** v2.0.0
- **Agent:** `change_C16` = standard agent, each action tool's description extended with "Call this tool only when…" conditions taken from the policy. Same conditions as C17, positive framing (gpt-4.1-mini-2025-04-14, temperature 0)
- **Fake customer:** gpt-4.1-2025-04-14 (temperature 0)
- **Graders:** official defaults (gpt-5.4-mini-2026-03-17, gpt-5.5)
- **Tasks:** all 114 retail tasks × 10 rounds, concurrency 4
- **Command:** `uv run python research/run_change.py C16` (run twice; the second run resumed)
- **Results:** `data/simulations/change-C16/results.json`; per-round files in `research/runs/change-C16/`
- **Logs:** `research/runs/change-C16.log`, `research/runs/change-C16-resume.log`

## Run health

- The API access token expired at 22:58, after 142 conversations had finished. The run
  was stopped by hand; its 368 infrastructure errors were rerun with a new token.
- Final: 1,140 conversations, all ended normally (user_stop). 0 infrastructure errors, 0 too_many_errors.

## Results

Prediction (recorded before running): overall **none to small gain**; small gain in
`exchange`, `modify_items`.

| | Baseline | C00 (repeat) | C16 | C16 − baseline |
|---|---|---|---|---|
| Overall (10-round mean) | 64.6% | 64.1% | 68.1% | +3.5 points |

Per round: 69.3, 66.7, 71.1, 62.3, 67.5, 71.1, 64.9, 69.3, 71.9, 66.7.

| Task type | Tasks | Baseline | C16 | Difference | C00 noise (same agent) |
|---|---|---|---|---|---|
| address_or_payment | 8 | 0.79 | 0.88 | +8.8 | −10.0 |
| modify_items | 14 | 0.49 | 0.56 | +7.1 | +7.1 |
| return | 20 | 0.67 | 0.73 | +6.5 | +0.5 |
| multi | 30 | 0.56 | 0.61 | +5.3 | −2.7 |
| cancel | 8 | 0.71 | 0.75 | +3.7 | +7.5 |
| no_action | 10 | 0.93 | 0.95 | +2.0 | +5.0 |
| exchange | 24 | 0.65 | 0.60 | −4.6 | −4.6 |

Per task: 41 identical, 20 differ by 3 or more, 2 differ by 5 or more. Paired
sign-flip test p = 0.047. Always pass 25 → 34; always fail 10 → 7.

**Verdict:** a small gain, possibly real (p = 0.047, which, like C06, doesn't survive a
multiple-comparison correction). It partly matches the prediction: overall gain yes,
modify_items yes, but exchange went down slightly instead of up.

## C16 vs C17 (the matched pair: same conditions, different framing)

| Task type | C16 "only when…" | C17 "do NOT … if" | Difference |
|---|---|---|---|
| cancel | 0.75 | 0.65 | +10.0 |
| modify_items | 0.56 | 0.48 | +7.9 |
| return | 0.73 | 0.69 | +4.5 |
| address_or_payment | 0.88 | 0.85 | +2.5 |
| multi | 0.61 | 0.59 | +1.7 |
| exchange | 0.60 | 0.63 | −2.9 |
| no_action | 0.95 | 0.98 | −3.0 |
| **Overall** | **68.1%** | **65.9%** | **+2.2** |

Paired sign-flip test C16 vs C17: p = 0.25. The pattern fits the framing
hypothesis: positive framing does better on action tasks, and negative framing does slightly better
on no_action, where refusing is correct. Every difference is still inside the C00 noise
range, so framing is **not established** at this sample size. Report it as a
suggestive pattern that needs more rounds or more tasks.
