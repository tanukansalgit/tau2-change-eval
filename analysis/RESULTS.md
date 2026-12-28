> **Working notes** written during the study. The paper's final numbers come from `scripts/` and the CSV files in this folder; where this file differs, the paper and the CSVs are authoritative.

# Step 6 results (first pass, 2026-11-29)

Script: `uv run python research/scripts/analysis.py` (seeded; ~13 s).
Outputs: `true_effects.csv`, `shortcut.csv` in this folder.

## Part 1: true effects

Reference = baseline + C00 pooled (20 rounds of the identical agent). Change = 10 rounds.
Test: permutation test that shuffles each task's 30 outcomes between reference and change;
Benjamini-Hochberg over all 88 change × scope cells (11 changes × overall + 7 types); real if q < 0.05.

**Null check passes:** C00 vs baseline finds nothing, overall or in any type
(smallest p = 0.11). Type differences reach ±10 points by noise alone.

| Change | Overall effect | Overall verdict | Task types with a real effect |
|---|---|---|---|
| C15 nano | −37.5 | hurt | all 7 hurt (−26 to −49) |
| C24 gpt-5.4-mini | −12.9 | hurt | cancel −30, address_or_payment −21, multi −21, no_action −12.5, return −12 |
| C14 gpt-4.1 | +9.5 | help | exchange +14, multi +12, return +10, modify_items +9 |
| C16 "only when…" | +3.7 | help | address_or_payment +13.7 |
| C06 remove "call once" | +3.5 | help | none individually |
| C25 example conversation | +6.4 | help | multi +12.3, return +10.8 (not exchange, the demonstrated type) |
| C09 reorder | +1.3 | none | **return +9.8 (a hidden effect: flat total, one type improved)** |
| C02, C04, C05, C11, C17, C20 | −1.9 to +1.5 | none | none |

(Table updated 2026-11-29 with C11 and C25; 13 changes, 104 cells in the BH correction.)

Pooling C00 into the reference makes C06 and C16 significant after correction
(they weren't when compared with the baseline alone).

**No hidden regression was found** in 13 changes: no change with a flat or positive total
had a task type that got significantly worse. The only hidden type effect is a gain (C09 return).
Shortcut on C11 (null): wrong 27% at θ = 5. On C25 (+6.4): misses the gain 35% at θ = 5.

## Part 2: the shortcut (one run before vs one after, compare totals)

All 200 pairs (20 reference rounds × 10 change rounds) per change. Verdict: "hurt" if
the total drops by ≥ θ points, "help" if it rises by ≥ θ, else "no change".

| Truth | Changes | Wrong verdict, θ = 2 | Wrong verdict, θ = 5 |
|---|---|---|---|
| No effect | C02, C04, C05, C09, C17, C20 | 58–70% | 22–37% |
| Small gain (~+3.5) | C06, C16 | 34–39% | 58% (mostly "no change") |
| Medium gain (+9.5) | C14 | 7% | 12% |
| Medium loss (−12.9) | C24 | 1% | 6% |
| Large loss (−37.5) | C15 | 0% | 0% |

- A strict threshold (θ = 2) makes do-nothing changes look like wins or losses
  most of the time. A loose one (θ = 5) misses most small real gains. No threshold fixes both.
- Single-pair swings for do-nothing changes range up to −13.2 / +11.4 points.
- Even the −12.9 regression (C24) looks harmless in some pairs (best pair: −0.9).

## Implication for the paper's story

The shortcut-error result is strong. The "regression hidden inside a good total"
result isn't supported yet: 0 of 11 changes show one. Options: run the remaining
pre-registered changes, which may add cases (C11, C25), and/or frame the per-type
method around detecting type-level effects in either direction (C09 return, C16
address_or_payment) and around the number of runs needed.

## Part 3: per-type release gate vs common practice (simulation with known truth)

Script: `uv run python research/scripts/method_sim.py` (seeded; ~3 s; 4,000 simulated
experiments per world). Output: `method_sim.csv`.

**Why a simulation:** testing a method on the same rounds that defined the truth would
favor methods that use more rounds. Instead, each world fixes a true pass probability per
task and fresh rounds are drawn from it. This assumes conversations are independent across rounds.
Checked: the observed round-to-round spread of totals (2.7–4.0 pts) matches what independence
predicts (3.0–3.8 pts), so there's no shared day effect.

**Worlds:**
- identical agent (the reference rates);
- one "measured" world per change (observed rates where part 1 found a real effect, reference rates elsewhere);
- 6 **synthetic hidden regressions**: one task type drops 10 or 20 points while the others rise so the
  total is unchanged. These are clearly labeled synthetic, because no real change produced one.

**Should block:** total drops ≥ 5 points, or any type drops ≥ 10 points.

**Methods** (the team has 10 reference rounds):
- shortcut: 1 run vs 1 run, block if the total drops ≥ 2 points;
- total-N: N runs, one-sided z-test on the total;
- **gate-B**: after each run, z-test the total and all 7 types; block as soon as any is clearly
  worse; ship after B runs. The boundary is calibrated so the identical agent is falsely blocked 5%
  of the time (z < −2.96 / −3.08 / −3.13 for B = 3 / 5 / 10).

Share of experiments that block the change:

| World | Should block? | Shortcut | Total, 10 runs | Gate, 3 runs | Gate, 5 runs | Gate, 10 runs (runs used) |
|---|---|---|---|---|---|---|
| Identical agent | no | 0.32 | 0.06 | 0.06 | 0.06 | 0.06 (9.6) |
| Measured nulls (C02, C04, C05, C17, C20) | no | 0.31–0.33 | 0.05–0.06 | 0.05–0.06 | 0.05 | 0.05–0.06 |
| Measured gains (C06, C09, C14, C16) | no | 0.00–0.21 | 0.00 | 0.03–0.06 | 0.03–0.06 | 0.03–0.07 |
| C15 (−37.5) | yes | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 (1.0) |
| C24 (−12.9) | yes | 0.98 | 1.00 | 1.00 | 1.00 | 1.00 (1.2) |
| Hidden: multi −20 | yes | 0.31 | 0.05 | 0.84 | 0.95 | **1.00 (2.5)** |
| Hidden: exchange −20 | yes | 0.33 | 0.06 | 0.71 | 0.84 | **0.97 (3.4)** |
| Hidden: cancel −20 (8 tasks) | yes | 0.32 | 0.05 | 0.42 | 0.53 | **0.71 (5.9)** |
| Hidden: multi −10 | borderline | 0.33 | 0.05 | 0.23 | 0.33 | 0.50 |
| Hidden: exchange −10 | borderline | 0.32 | 0.06 | 0.22 | 0.28 | 0.41 |
| Hidden: cancel −10 | borderline | 0.33 | 0.06 | 0.13 | 0.14 | 0.19 |

Note (2026-11-29): `method_sim.csv` was regenerated after C11 and C25 were added, which changed the random
draws. Current values differ from this table by up to 0.02 (for example, gate-10 on cancel −20 is now 0.72).
The paper uses the CSV.

**Findings:**
1. **The shortcut blocks about a third of do-nothing changes** and blocks hidden regressions at
   the same rate. Its verdict is unrelated to whether a regression exists.
2. **Totals can't see hidden regressions, no matter how many runs:** total-N blocks them
   about 5% of the time, the same as its false-alarm rate, even with 10 runs.
3. **The per-type gate catches 20-point hidden regressions 71–100% of the time** with the same 5%
   false-block rate, and finds them early (2.5–5.9 runs). Clear large regressions (C15, C24) are
   blocked after 1 run.
4. **Detection limits:** a 10-point drop in a type is caught 19–50% of the time with 10 runs.
   Small types (8 tasks) are the hardest. Practical reading: per-type checks on τ-bench retail
   reliably detect drops of about 20 points or more per type; smaller ones need more tasks per type
   or more runs.
5. **Cost:** a safe change uses the full budget (no early ship), because proving "no regression"
   in an 8-task type isn't possible within 10 runs. The gate saves runs only when there is a regression.
6. Some gate blocks in good worlds (C14: 7%, on no_action, whose true effect there is −3.5; C06: 6%, on
   cancel, −6.2) are real small drops inside a better total. Whether they count as wrong blocks depends on the margin.

## Robustness: the methods replayed on the real saved runs

Script: `uv run python research/scripts/robustness.py` (seeded; ~5 s).
Reference = the 10 real baseline rounds. Each draw takes a random 5 of a change's 10 real
rounds, in random order, for the gate (5-run budget, the simulation's boundary z < −3.10), and a
random real (baseline round, change round) pair for the shortcut. 2,000 draws.
Planted = C00's real rounds with passes flipped to fails in one type and the same number of
fails flipped to passes elsewhere (each round's total unchanged).

| Real rounds | Shortcut blocks | Gate blocks | Runs used | Simulation said (gate, 5 runs) |
|---|---|---|---|---|
| C00 (identical agent) | 0.32 | 0.07 | 4.9 | 0.06; shortcut 0.32 |
| Presumed nulls (C02, C04, C05, C11, C17, C20) | 0.21–0.51 | 0.00–0.09 | 4.8–5.0 | 0.05–0.06 |
| Gains (C06, C09, C14, C16, C25) | 0.01–0.23 | 0.00 | 5.0 | 0.03–0.06 |
| C15 | 1.00 | 1.00 | 1.0 | 1.00 |
| C24 | 0.99 | 1.00 | 1.2 | 1.00 |
| C00 + multi −19 | 0.33 | 0.99 | 2.1 | 0.95 (−20) |
| C00 + exchange −23 | 0.34 | 1.00 | 1.5 | 0.84 (−20) |
| C00 + cancel −16 | 0.32 | 0.20 | 4.4 | 0.53 (−20) |
| C00 + multi −11 | 0.32 | 0.67 | 4.1 | 0.33 (−10) |
| C00 + exchange −10 | 0.35 | 0.76 | 3.6 | 0.28 (−10) |
| C00 + cancel −11 | 0.34 | 0.06 | 4.9 | 0.14 (−10) |

**Reading:** the headline rates match the simulation. On the identical agent, the gate falsely
blocks 7% (simulation: 6%) and the shortcut 32% (simulation: 32%). Real large regressions are
blocked 100% of the time, and the shortcut blocks planted hidden regressions at its usual ~33% rate.
Per-type planted results differ from the simulation in a predictable direction. The replay has only
one reference sample, so it inherits that sample's noise: C00 already ran 4.6 points below baseline on
exchange and 2.7 on multi, which adds to the planted drop and makes detection easier. It ran 7.5 points
above on cancel, which offsets the planted drop and makes detection harder. The simulation averages over
many reference samples, which is why it's the main result and the replay is the check. The planted
cancel drop came out at −16 rather than −20 because C00's cancel tasks have few passes to flip in some rounds.

## Fault audit: who caused the failures?

Details: `fault_audit/SUMMARY.md`. 50 random baseline failures (of 404), each labeled with its main cause:
**agent 35 (70%), fake customer 13 (26%), task flaw 1, grader 1** (final labels after human review of 24 pages, including every customer-labeled page). The customer is the main or secondary cause in 24.
Customer errors add noise but not bias, because every change used the same customer. Also found: a τ-bench v2.0.0 bug in
`modify_pending_order_items` (multi-item changes copy the last item's price and options). It doesn't affect grading.
Labeling: AI-assisted first pass (five parallel runs on 50 pages) plus a blind second AI pass on 10 pages (9/10
agreement); the author reviewed 24 pages and changed 5 primaries, all customer to agent. See
`fault_audit/SUMMARY.md`, `labels.csv`, and `human_review.csv`. All 13 final customer labels are human-confirmed;
24 agent primaries were not human-reviewed.

## Runs needed: the smallest hidden drop the gate catches reliably

Smallest drop in one task type (points; total unchanged) that the gate blocks in ≥ 80% of simulated
experiments, with a 5% false-block rate and 10 reference runs:

| Task type | Tasks | 3 runs | 5 runs | 10 runs |
|---|---|---|---|---|
| multi | 30 | 19 | 19 | 14 |
| exchange | 24 | 21 | 17 | 17 |
| return | 20 | 22 | 22 | 18 |
| modify_items | 14 | 28 | 22 | 19 |
| no_action | 10 | 25 | 20 | 20 |
| address_or_payment | 8 | 37 | 28 | 24 |
| cancel | 8 | 38 | 29 | 24 |

**Reading:** with 114 tasks, per-type checks reliably catch drops of about 15–20 points in the big types
and about 25 points in the 8-task types. More runs help, but slowly: going from 5 to 10 runs narrows
the limit by only about 0–5 points. The bigger lever is the number of tasks per type. This gives a concrete
recommendation for benchmark designers: at least about 20–30 tasks per type that a team wants to protect.
- C11 and C25 added (2026-11-29). Gate results for them: C11 blocked 6% (null), C25 blocked 7%
  (mostly on modify_items, whose true effect in that world is −1.4 plus noise, so those are false blocks).
