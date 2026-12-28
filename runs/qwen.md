# Run card: second agent model (Qwen-3-32B)

- **Date:** 2026-11-30 10:53 PST to 2026-12-01 20:04 PST; C04, C05, C17: 2026-12-01 21:19 to 2026-12-02 07:50 PST
- **τ-bench version:** v2.0.0
- **Agent:** standard agent with model `qwen-3-32b` (open weights), temperature 0,
  thinking off (`extra_body: {"chat_template_kwargs": {"enable_thinking": false}}`).
  With thinking on, the `<think>` reasoning appeared in replies sent to the customer.
- **Fake customer:** gpt-4.1-2025-04-14 (temperature 0)
- **Graders:** official defaults (gpt-5.4-mini-2026-03-17, gpt-5.5)
- **Tasks:** all 114 retail tasks × 10 rounds per condition, concurrency 4
- **Conditions (in order):** qwen-baseline, qwen-change-C00, C02, C06, C09, C11, C25, C04, C05, C17
- **Commands:**
  - `uv run python research/run_change.py C00 --agent qwen --name qwen-baseline`
  - `uv run python research/run_change.py <ID> --agent qwen` (results in `qwen-change-<ID>`)
- **Results:** `data/simulations/qwen-*/results.json`; per-round files in `research/runs/qwen-*/`
- **Logs:** `research/runs/qwen-*.log`

## Pilot

The first two baseline rounds (228 conversations) were a pilot, checked before
the rest were started: pass rate 55.3% and 57.0%, no tool-call format failures,
no reasoning text in replies. They are rounds 1 and 2 of qwen-baseline.

## Run health

- Network drops (about 16:50–17:29 on 11-30, 02:29–07:33, 08:41–09:10 and
  17:46–18:19 on 12-01) caused infrastructure errors in C00 (4), C06 (281),
  C09 (7) and C25 (7), and later in C04 (4). Resume mode reran only those; all 11,400
  conversations are scored.
- Qwen's context window is 40,960 tokens. Three conversations exceeded it
  (C11 task 63 round 5; C25 task 52 round 1; C05 task 76 round 3) and τ-bench's retry restarted them
  like a network error. At most 0.2 points per condition.
- Agent failures, scored as fails: 24 too_many_errors (baseline 6, C00 2, C02 2,
  C06 1, C09 4, C25 2, C04 2, C05 3, C17 2) and 5 max_steps (C02 1, C06 1, C11 2, C17 1).
- The model swaps C14, C15 and C24 have no Qwen version; the launcher refuses them.

## Results (10-round means)

| Condition | Pass rate | vs baseline |
|---|---|---|
| qwen-baseline | 54.6% | — |
| C00 (repeat) | 54.5% | −0.1 |
| C02 | 53.3% | −1.3 |
| C06 | 49.2% | −5.4 |
| C09 | 54.0% | −0.6 |
| C11 | 53.5% | −1.1 |
| C25 | 56.1% | +1.5 |
| C04 | 54.4% | −0.3 |
| C05 | 56.6% | +1.9 |
| C17 | 56.1% | +1.5 |

Tests against the 20-round reference are in `analysis/qwen/` (from `scripts/qwen_analysis.py`).
