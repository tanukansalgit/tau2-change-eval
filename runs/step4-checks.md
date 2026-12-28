# Step 4: Launcher checks

- **Date:** 2026-11-26
- **Launcher:** `research/run_change.py` (registers `change_<ID>` agents; tau2 source untouched)
- **What the agent sees per change:** `research/changes/rendered/<ID>.md`

## Static checks

- C00 (no change) produces a system prompt and tool list **identical** to tau2's
  standard `llm_agent`.
- Every change C01–C26 renders without error; each diff vs C00 touches only the
  intended text/tools/settings (spot-checked C01, C06, C07, C12, C17, C22, C24).
- C21 filter tested on a real `get_product_details` result: 20 variants → 13
  (all 7 unavailable removed).
- C25 example: none of its names or ids exist in the store database.

## One-conversation checks (task 0, 1 run each)

All 27 ran to completion with exit code 0 and ended normally. Results are not
meaningful with one run; this only shows each change works end to end.

| Change | Reward | Messages | Tool errors |
|---|---|---|---|
| C00 | 0 | 22 | 0 |
| C01 | 1 | 19 | 0 |
| C02 | 0 | 25 | 0 |
| C03 | 1 | 20 | 0 |
| C04 | 0 | 22 | 0 |
| C05 | 0 | 21 | 0 |
| C06 | 0 | 21 | 0 |
| C07 | 1 | 22 | 0 |
| C08 | 0 | 27 | 0 |
| C09 | 0 | 23 | 0 |
| C10 | 0 | 19 | 0 |
| C11 | 0 | 21 | 0 |
| C12 | 0 | 21 | 0 |
| C13 | 1 | 20 | 0 |
| C14 | 1 | 21 | 0 |
| C15 | 0 | 41 | 7 (weaker model fills tool arguments wrongly; expected) |
| C16 | 0 | 24 | 0 |
| C17 | 0 | 23 | 0 |
| C18 | 1 | 22 | 0 |
| C19 | 0 | 22 | 0 |
| C20 | 0 | 23 | 0 |
| C21 | 0 | 24 | 0 |
| C22 | 1 | 22 | 0 |
| C23 | 1 | 21 | 0 |
| C24 | 1 | 21 | 1 |
| C25 | 1 | 22 | 0 |
| C26 | 1 | 24 | 0 |

Results: `data/simulations/check-<ID>/`. Logs: `research/runs/checks/<ID>.log`.

## Known limitation

C23: calls to the 5 platform tools are answered inside the agent and do not
appear in the saved conversation. If needed later, add a counter.
