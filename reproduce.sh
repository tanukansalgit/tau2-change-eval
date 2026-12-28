#!/usr/bin/env bash
# Regenerate every table and figure from runs/*/per_task.csv, then check that the
# outputs match the committed copies. No model calls.
#
# Run from the τ-bench root, with this repository cloned as research/:
#   bash research/reproduce.sh
set -euo pipefail

if [ ! -f research/reproduce.sh ]; then
  echo "Run from the τ-bench root (this repository must be at research/)." >&2
  exit 1
fi

RUN=(uv run --no-project --python 3.12 --with-requirements research/requirements.txt python)

# In a git clone, outputs are compared with the committed files. In a ZIP download there is no
# history to compare with, so keep a copy of the files as they are now.
if [ ! -e research/.git ]; then
  before=$(mktemp -d)
  trap 'rm -rf "$before"' EXIT
  cp -R research/analysis "$before/"
fi

steps=(
  "analysis.py"         # effects, tests, shortcut rates
  "method_sim.py"       # simulation of the testing methods
  "robustness.py"       # replay on the real runs
  "review_checks.py"    # intervals, robustness, detection limits
  "score_predictions.py"
  "shortcut_by_model.py"  # shortcut error under each agent model's pass rates
  "qwen_analysis.py"    # the main analyses on the second agent model
  "stronger_gate.py"    # three candidate gates scored on the saved runs
  "extra_tests.py"      # corrected per-type test, C06 across models, C00 run order
  "make_figures.py"
)
for s in "${steps[@]}"; do
  echo "== $s"
  "${RUN[@]}" "research/scripts/$s" > /dev/null
done

echo "== comparing outputs with the committed copies"
if [ -e research/.git ]; then
  changed=$(git -C research diff --stat HEAD -- analysis)
else
  changed=$(diff -rq "$before/analysis" research/analysis || true)
fi
if [ -z "$changed" ]; then
  echo "All outputs in analysis/ match. Figures are in research/paper/figures/."
else
  echo "$changed"
  echo "Some outputs differ from the committed copies (see above)." >&2
  exit 1
fi
