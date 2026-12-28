# Run cards

Each `<condition>.md` file is the run card for one condition, written while the
study ran (2026-11-25 to 2026-12-02). `qwen.md` covers all ten conditions on
the second agent model (`qwen-baseline`, `qwen-change-<ID>`). The setup, dates, and run-health sections
are the record of what was run. The results sections are working notes: they
compare each condition with the 10-run baseline, and some contain early
interpretations that the final analysis revised.

The paper's numbers come from `scripts/` and compare each change with the 20-run
reference (baseline and C00 pooled), so they differ slightly from the run cards
(for example, C24 is -13.1 points here and -12.9 in the paper).

`<condition>/per_task.csv` gives pass (1) or fail (0) for each task in each of the
10 runs; `<condition>/rounds_summary.csv` gives each run's pass rate. The full
conversations are in the separate data archive (see the main README).
