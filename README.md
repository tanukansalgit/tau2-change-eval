# Did My Change Break the Agent?

**One benchmark run before a change and one after is not a reliable way to test an LLM agent.**

Code and per-task results for the paper *Did My Change Break the Agent? How Often Single-Run
Testing Gets It Wrong* by Tanu Kansal.

- **Paper:** arXiv link coming soon
- **Full conversations (28,500):** link coming soon; pass/fail for every task and run is already in this repository

![Pass rates of 20 runs of the same unchanged agent. Single runs differ by up to 11.4 points.](docs/fig1_same_agent_spread.png)

*The same agent, run 20 times on the same 114 tasks. With nothing changed, single runs differ by up to 11.4 points.*

## Key findings

- **Single runs mislead.** At a 2-point threshold, comparing one run before and one after called
  do-nothing changes a gain or a loss 58–70% of the time on gpt-4.1-mini and 52–73% on Qwen-3-32B.
  A 5-point threshold cut this to 18–44% across both models, but on gpt-4.1-mini it missed small
  real gains 58% of the time.
- **Totals miss a regression confined to one task type.** In simulation, comparing totals caught
  these about 5% of the time even with 10 runs, no better than its false-alarm rate.
- **Testing every task type catches them.** A simple sequential gate, with false blocks near 5%,
  caught planted 17–19-point drops in the larger task types 96–100% of the time within 10 runs.
- **Predictions did not help.** None of 16 advance predictions about which task type a change would
  affect was confirmed.
- **Effects may not transfer between models.** Removing one policy rule helped gpt-4.1-mini by 3.5
  points and hurt Qwen-3-32B by 5.4.

## A better way to test a change

1. Run the unchanged agent 10 times once, and reuse those runs for every change.
2. After each run of the changed agent, test the total **and every task type** against a calibrated boundary.
3. Block the change as soon as one of them is clearly worse. Ship it if nothing is after 5 runs.

| On gpt-4.1-mini | One run before, one after | This recipe |
|---|---|---|
| Unchanged agent wrongly blocked | 32% | 6% |
| Clear regression caught (−12.9 points overall) | 98% | 100%, after 1–2 runs |
| Planted hidden drop caught, `multi` / `exchange` (−18.5 / −16.9 points) | 33% / 33% | 95% / 84% |
| Planted hidden drop caught, `cancel`, only 8 tasks (−20 points) | 32% | 53% |
| Conversations per change | 114 | at most 570 |

How small a drop you can detect depends more on how many tasks a type has than on how many runs you do.

## Use it on your own benchmark

You need pass/fail results (1 or 0) for 10 runs of the unchanged agent, one or more runs of the
changed agent, and a type label for each task. This example uses the saved runs for change C24, a
switch to gpt-5.4-mini. Do the [setup below](#reproduce-the-results), save this as `gate_example.py`
in the τ-bench root, and replace `ref`, `chg`, and `types` with your own arrays:

```python
import sys

import numpy as np

sys.path.insert(0, "research/scripts")
import method_sim as ms

ref = ms.load("step2-baseline")  # tasks x 10 runs of the unchanged agent
chg = ms.load("change-C24")  # tasks x runs of the changed agent
types = ms.task_types()  # one label per task
budget = 5  # the most runs you will do of a change
ms.check_runs(ref, chg, types)

scopes, masks, _ = ms.scope_masks(types)
C = ms.calibrate(ref.mean(axis=1), masks, budget, np.random.default_rng(0))

for k in range(1, budget + 1):
    effect, se = ms.stats(ref.sum(axis=1), chg[:, :k].sum(axis=1), k, masks)
    worse = [f"{s} ({e:+.1f} points)" for s, e, z in zip(scopes, effect, effect / se) if z < -C]
    if worse:
        print(f"BLOCK after run {k}: {', '.join(worse)}")
        break
else:
    print(f"SHIP: nothing clearly worse after {budget} runs")
```

```bash
uv run --no-project --python 3.12 --with-requirements research/requirements.txt python gate_example.py
```

- The reference must have exactly 10 runs (`REF_ROUNDS` in `method_sim.py`); `check_runs` raises an error if not.
- The boundary `C` depends on the benchmark, so recalibrate it for yours.
- The gate assumes conversations are independent. If tasks share state, check that first.

## Reproduce the results

This makes no model calls and takes about 1–3 minutes. You need [uv](https://docs.astral.sh/uv/).
The repository must sit in a folder called `research/` inside τ-bench v2.0.0 (commit `989d3285`):

```bash
git clone https://github.com/sierra-research/tau2-bench && cd tau2-bench
git checkout 989d3285
git clone https://github.com/tanukansalgit/tau2-change-eval.git research
bash research/reproduce.sh
```

`reproduce.sh` regenerates every file the analysis scripts write to `analysis/`, checks them against
the committed copies, and writes the figures to `research/paper/figures/`. If something differs, see
what changed with `git -C research diff analysis/`.

## How the study works

- **Benchmark:** τ-bench 2.0 retail, 114 customer-service tasks in 7 task types, with a simulated customer.
- **Runs:** every condition is run 10 times over all 114 tasks.
- **gpt-4.1-mini:** the unchanged agent, a no-change repeat (C00), and 13 changes to the prompt,
  policy, tools, or model (17,100 conversations).
- **Qwen-3-32B:** the unchanged agent, the repeat, and 8 of those changes (11,400 conversations).
- **Changes:** 26 were written, each with a prediction recorded before it was run. 13 were run. The
  other 13 are implemented but have no results here.

## What is in this repository

| Path | What it is |
|---|---|
| `changes/CHANGES.md` | All 26 changes, with their predictions |
| `changes/rendered/` | The exact prompt and tool descriptions the agent sees under each change |
| `run_change.py` | Applies a change to τ-bench's standard agent and runs the normal τ-bench CLI |
| `task_types.csv` | The type of each of the 114 tasks |
| `runs/<condition>/per_task.csv` | Pass/fail for every task and run |
| `runs/*.md` | Run cards: dates, models, and run health, written during the study (see `runs/README.md`) |
| `analysis/` | Outputs of the scripts. `RESULTS.md` is working notes, not the final numbers |
| `analysis/fault_audit/` | 50 failed conversations, each labeled with its cause (AI first pass, partly human-reviewed; see `SUMMARY.md`) |
| `reproduce.sh`, `requirements.txt` | One-command reproduction with pinned versions |

The main scripts in `scripts/`:

| Script | What it does |
|---|---|
| `analysis.py` | Estimated effects and how often single runs give the wrong verdict |
| `method_sim.py` | The gate, its calibration, and the simulations, including the planted hidden regressions |
| `robustness.py`, `review_checks.py` | Replay on the real runs, intervals, and detection limits |
| `qwen_analysis.py` | The main analyses on Qwen-3-32B |
| `stronger_gate.py` | Three variants of the gate, as an example of scoring a new method on the saved runs |
| `make_figures.py` | The figures |
| `repeat_calls.py` | Repeated exchange and modify calls; needs the full conversations |

## Rerun the conversations

This calls paid model APIs. One full condition is 1,140 conversations and took about 2.6–2.9 hours
with 4 in parallel. Install τ-bench v2.0.0 (`uv sync`) and set `OPENAI_API_KEY`, then run from the
τ-bench root:

```bash
uv run python research/run_change.py C05 --render   # show what the agent sees; no model calls
uv run python research/run_change.py C05 --check    # try 1 task, 1 run
uv run python research/run_change.py C05            # full run: 114 tasks x 10 runs
uv run python research/scripts/save_rounds.py change-C05
```

**Qwen-3-32B:** add `--agent qwen`. The agent is called as `openai/qwen-3-32b`, so set
`OPENAI_BASE_URL` to an OpenAI-compatible endpoint. That setting also redirects the simulated customer
and the graders, so the endpoint must serve those GPT models as well as Qwen.

Hosted models can change over time. Before comparing new runs with these, rerun the no-change
condition (`C00`) and check it against the saved baseline.

## Limitations

- One benchmark domain (retail), a simulated customer, and two agent models.
- The hidden regressions are planted, with the total held flat, so a totals-only test is expected to
  miss them. None of the changes run here produced a significant regression hidden in one task type.
- A change is called "no effect" when its estimate is not significant. Overall effects smaller than
  about 3 points can be missed.
- Customers, orders, and products are τ-bench's synthetic data. There is no data about real people.
- This is research code for reproducing the paper, not a maintained library.

## Citation

```bibtex
@misc{kansal2026change,
  title  = {Did My Change Break the Agent? How Often Single-Run Testing Gets It Wrong},
  author = {Kansal, Tanu},
  year   = {2026},
  note   = {arXiv link coming soon}
}
```

## License

MIT (see `LICENSE`). This repository also includes material from
[τ-bench](https://github.com/sierra-research/tau2-bench), © 2025 Sierra Research, under the MIT
license: its retail policy and tool descriptions, and tasks, answer keys, and store records shown in
the 50 fault-audit conversations. See `THIRD_PARTY_NOTICES.md`.
