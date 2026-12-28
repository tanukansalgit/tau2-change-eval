# Run card: step2-baseline

- **τ-bench version:** v2.0.0
- **Agent:** gpt-4.1-mini-2025-04-14 (temperature 0)
- **Fake customer:** gpt-4.1-2025-04-14 (temperature 0)
- **Graders:** gpt-5.4-mini-2026-03-17 (judge), gpt-5.5 (communication) — official defaults
- **Tasks:** all 114 retail tasks, concurrency 4
- **Change:** baseline (unchanged agent)
- **Results:** `data/simulations/step2-baseline/results.json`
- **Log:** `research/runs/step2-round1.log`

## Round 1 (2026-11-25, 14:09–14:25 PST)

- 114 conversations, 114 scored, **0 errors**
- **Pass rate: 61.4%** (inside the 40–80% target)
- Median 30 s per conversation, longest 59 s; whole round took ~16 minutes
- All conversations ended normally (customer said goodbye)

Pass rate by task type (rough grouping by the answer key's write actions; Step 3 will refine):

| Tasks | Pass | Type |
|---|---|---|
| 24 | 0.67 | exchange |
| 19 | 0.74 | return |
| 14 | 0.50 | modify items |
| 8 | 0.75 | cancel |
| 7 | 0.71 | lookup only |
| 7 | 0.43 | modify address + items |
| 6 | 0.50 | cancel + return |
| 4 | 0.25 | modify address + items + user address |
| 3 | 1.00 | transfer to human |
| 3 | 0.33 | modify user address |
| 2 | 0.50 | modify order address |
| 2 | 0.50 | modify order address + user address |

Note: one round can't show noise yet; rounds 2–10 will.

## Round 2 (2026-11-25, 14:35–14:50 PST)

Command: same as round 1 but `--num-trials 2 --auto-resume` into the same
folder; τ-bench skipped the 114 round-1 conversations. Round-1 results backed
up to `research/runs/step2-round1-results.backup.json` first.

- 114 conversations, **0 errors**
- **Pass rate: 70.2%** (round 1 was 61.4%)

**Same agent, nothing changed, yet:**
- The total moved **+8.8 points** between two identical runs.
- **38 of 114 tasks (33%) flipped** result: 24 fail→pass, 14 pass→fail.
- 76 tasks gave the same result both times.

This is the shortcut problem in miniature: comparing these two runs, a team
would conclude a "change" improved the agent by ~9 points when there was no
change at all. Go/no-go noise check: **passed** (real run-to-run noise exists).

## Round 3 (2026-11-26, ~13:17–13:33 PST)

- 114 conversations, **0 errors**
- **Pass rate: 62.3%**

After 3 rounds (each task run 3 times):

| Result across 3 runs | Tasks |
|---|---|
| Passed all 3 | 52 |
| Failed all 3 | 18 |
| Mixed (passed 1 or 2) | 44 (39%) |

Round totals so far: 61.4%, 70.2%, 62.3% for the same unchanged agent.

Per-round files: `research/runs/step2-baseline/round-01.json` … `round-03.json`,
`per_task.csv`, `rounds_summary.csv`.

## Rounds 4–10 (2026-11-26, ~13:33–15:37 PST)

One command (`--num-trials 10 --auto-resume`), 798 conversations, **0 errors**.
Backup before starting:
`research/runs/step2-baseline/results-after-round3.backup.json`.

## Step 2 results (all 10 rounds, 1,140 conversations)

**Overall pass rate per round (same unchanged agent):**

| Round | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
|---|---|---|---|---|---|---|---|---|---|---|
| Pass % | 61.4 | 70.2 | 62.3 | 59.6 | 64.0 | 65.8 | 64.9 | 62.3 | 67.5 | 67.5 |

- Mean 64.6%, lowest 59.6%, highest 70.2%, standard deviation 3.3 points.
- Of the 45 possible pairs of rounds, **16 (36%) differ by 5 points or more**,
  with no change to the agent. Using the shortcut on any of those pairs would
  report a 5+ point "effect" that does not exist.

**Each task across 10 runs:**

| Result | Tasks |
|---|---|
| Passed all 10 | 25 |
| Failed all 10 | 10 |
| **Mixed** | **79 (69%)** |

**Single-run task-type numbers can be far off.** Round 1 alone vs. the 10-run average:

| Task type | Tasks | Round 1 | 10-run average |
|---|---|---|---|
| lookup only | 7 | 0.71 | 0.91 |
| modify user address | 3 | 0.33 | 0.80 |
| cancel + return | 6 | 0.50 | 0.75 |
| return | 19 | 0.74 | 0.65 |
| modify items | 14 | 0.50 | 0.49 |
| exchange | 24 | 0.67 | 0.65 |

(Task types are the rough grouping by write actions; Step 3 will define the final ones.)

**Go/no-go: GO.** Pass rate is inside 40–80%, and run-to-run noise is large and real.

Not done in this step: the planned fake-customer comparison (`gpt-4.1` vs
`gpt-4.1-mini`). We used `gpt-4.1` throughout, the τ-bench standard, so the
comparison is optional.

Per-round files: `research/runs/step2-baseline/round-01.json` … `round-10.json`,
`per_task.csv`, `rounds_summary.csv`.
