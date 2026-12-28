# Scripts

Run everything from the τ-bench root, with this repository cloned as `research/`.

**Run by `reproduce.sh`** (no model calls)

| Script | What it does |
|---|---|
| `analysis.py` | Estimated effects, and how often single runs give the wrong verdict |
| `method_sim.py` | The gate, its calibration, and the simulations, including the planted hidden regressions |
| `robustness.py` | Replays the methods on the real runs |
| `review_checks.py` | Intervals, detection limits, and robustness of the gate |
| `score_predictions.py` | Scores the predictions made before running |
| `shortcut_by_model.py` | Single-run error rates under each agent model's pass rates |
| `qwen_analysis.py` | The main analyses on Qwen-3-32B |
| `stronger_gate.py` | Three variants of the gate, as an example of scoring a new method on the saved runs |
| `extra_tests.py` | A corrected per-type test compared with the gate, whether C06's effect differs between the two models, and when the gate wrongly blocks the unchanged agent |
| `make_figures.py` | The figures |

**Run on their own**

| Script | What it does |
|---|---|
| `gate_example.py` | Tests one change with the gate; edit it to use your own benchmark |
| `check_runs.py` | Checks the run CSVs, then calls `reproduce.sh` |
| `compare.py` | Quick comparison of one change with the baseline |
| `label_task_types.py` | Assigns each task its type (writes `task_types.csv`) |
| `save_rounds.py` | Splits a τ-bench results file into one file per run, plus the CSVs |
| `render_failures.py` | Renders the fault-audit pages; needs a baseline rerun |
| `repeat_calls.py` | Counts repeated exchange and modify calls; needs the full conversations |
| `repro_modify_bug.py` | Reproduces a τ-bench v2.0.0 bug in `modify_pending_order_items` |

## Rerun the conversations

This calls paid model APIs. One full condition is 1,140 conversations and took about 2.6–2.9 hours
with 4 in parallel. Install τ-bench v2.0.0 (`uv sync`) and set `OPENAI_API_KEY`, then:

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
