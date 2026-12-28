# Did My Change Break the Agent?

**One benchmark run before a change and one after is not a reliable way to test an LLM agent.**

Code and per-task results for the paper *Did My Change Break the Agent? How Often Single-Run
Testing Gets It Wrong* by Tanu Kansal.

- **Paper:** arXiv link coming soon
- **Full conversations (28,500):** [doi.org/10.5281/zenodo.25724290](https://doi.org/10.5281/zenodo.25724290); pass/fail for every task and run is already in this repository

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
- **Test every type, not just the ones you expect to change.** None of 16 advance predictions about which
  task type a change would affect could be confirmed at this sample size.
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

## Use it on your own benchmark

After the setup above, this tests one of the saved changes and prints whether to block or ship it:

```bash
uv run --no-project --python 3.12 --with-requirements research/requirements.txt python research/scripts/gate_example.py
```

To test your own agent, replace the marked lines in [`scripts/gate_example.py`](scripts/gate_example.py)
with your pass/fail results.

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
| `changes/` | All 26 changes with their predictions, and the exact prompts the agent sees |
| `runs/` | Pass/fail for every task and run, with notes on each condition |
| `analysis/` | Results, including the audit of 50 failed conversations |
| `scripts/` | Analysis code; see [`scripts/README.md`](scripts/README.md) |
| `run_change.py` | Applies a change to τ-bench's agent and runs it; see [how to rerun](scripts/README.md#rerun-the-conversations) |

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
  note   = {Preprint}
}
```

## License

MIT (see `LICENSE`). This repository also includes material from
[τ-bench](https://github.com/sierra-research/tau2-bench), © 2025 Sierra Research, under the MIT
license: its retail policy and tool descriptions, and tasks, answer keys, and store records shown in
the 50 fault-audit conversations. See `THIRD_PARTY_NOTICES.md`.
