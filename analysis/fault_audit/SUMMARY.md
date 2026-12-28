> **Working notes** written during the study. The paper's final numbers come from `scripts/` and the CSV files in this folder; where this file differs, the paper and the CSVs are authoritative.

# Fault audit: who caused the failures? (2026-11-29)

**Sample:** 50 of the 404 failed baseline conversations, drawn uniformly at random (seed 7) with
`uv run python research/scripts/render_failures.py`. Pages: `conv_01.md` … `conv_50.md` (customer role card,
answer key, grader verdict, full conversation with full tool results). Labels: `labels.csv`.

**Method:** each page was labeled with one primary cause (AGENT, CUSTOMER, TASK, GRADER, UNCLEAR) and an
optional secondary cause, checked against the policy, the tool results, and db.json. An AI-assisted first pass labeled all 50 pages under one rubric (five parallel labeling runs, ten pages each); the author spot-checked four pages (conv_12, 25, 38, 43). A blind second AI pass on ten other pages (conv_13, 14, 31, 32, 33, 35, 39, 41, 46, 50), without access to the stored labels, agreed on the primary cause nine of ten times; conv_13 went to human review as AGENT.

**Human review (2026-11-29):** one person reviewed 24 of the 50 pages in two passes.
1. A spot-check of 10 pages: conv_13 (the disagreement above) plus 9 drawn at random (seed 2026): conv_07, 08, 16,
   22, 34, 40, 41, 43, 48.
2. Because pass 1 changed only CUSTOMER labels, every remaining page labeled CUSTOMER in the first pass (14 pages):
   conv_10, 11, 12, 19, 24, 29, 35, 36, 38, 42, 44, 45, 49, 50. Four (conv_38, 42, 44, 45) repeat a task already
   decided in pass 1 and were labeled by applying that ruling after spot-checking each page.

Results: the human changed 5 of 24 primary labels, all from CUSTOMER to AGENT (conv_12, 13, 38, 40, 48). Of the 18 CUSTOMER labels seen in review, 13 held; all six AGENT labels in that set held. Every final CUSTOMER label is
human-confirmed. The 26 unreviewed pages are labeled AGENT (24), TASK (1), GRADER (1) in `labels.csv`. Process: the reviewer read short AI-written summaries rather than the full pages, without seeing the stored primary label;
suggested labels were offered on some pages (conv_07, 13, 22, 24, 29, 34, 48), so the review is not fully independent. `labels.csv` holds the final labels; `human_review.csv` logs each human decision.

## Results

| Primary cause | Count (of 50) | Of which human-reviewed |
|---|---|---|
| Agent | 35 (70%) | 11 |
| Fake customer | 13 (26%) | 13 |
| Task flaw | 1 (2%) | 0 |
| Grader | 1 (2%) | 0 |

The fake customer is the primary or secondary cause in 24 of 50 failures. In many customer-caused failures the agent could have recovered (for example, by looking up the real orders), which is recorded as a secondary AGENT cause.

The sample covers 31 distinct tasks. Failures cluster: tasks 2, 3, and 4, which all ask for the number of available T-shirt options, provide 9 of 50.

## What goes wrong

**Agent (70%):**
- Miscounts or invents facts: says 12 or 13 T-shirt options when 10 are available (all 9 pages from tasks 2-4);  bad arithmetic; an invented address.
- Picks the wrong variant from long product lists: not the cheapest or most expensive, wrong size, "shorter" read as longer.
- Breaks policy: cancels a whole order while telling the customer only one item was cancelled (5 pages); "exchanges" an item for the same item id; tries to swap across product types.
- Gives up: transfers to a human, or claims it searched when it didn't.

**Fake customer (26%):**
- Drops a goal on the role card when it hits friction. Typical case: it assumes all items are in one order, and when told one isn't there, abandons it (4 pages from one task).
- Skips the card's conditional fallbacks (accept a gift-card refund; cancel if the price is over $3,000) and asks for a human instead.
- Invents details it was never given (order ids, product names, a credit card).
- Accepts the agent's wrong proposal instead of correcting it from the card.

**Task and grader (4%):**
- Task 64: two variants fit the role card equally; the answer key accepts only one.
- Grader: the judge failed "−$9.89" against an expected "$9.89" (the database was correct).
- Secondary task issues: task 36's role-card email differs from db.json; task 59 asks about the "older" order but orders have no dates; the hidden-intent "gaming" task is fragile.

## Environment bug found (τ-bench v2.0.0)

`modify_pending_order_items` (`src/tau2/domains/retail/tools.py`, around line 578) reuses the `variant` variable from the validation loop when it applies changes. When several items are changed in one call, every
changed item gets the last new item's price and options. Item ids and the payment amount are correct. Grading isn't affected, because the answer key is replayed through the same code, but the order details the agent sees afterwards are wrong (seen in conv_49). Already reported upstream as issues #317 and #318; the author hit it independently on v2.0.0 (issue #807).

## What this means for the paper

- Most failures (70%) are the agent's fault, so the benchmark mostly measures the agent.
- About a quarter (26%) have the fake customer as the main cause. That adds noise but not bias for our comparisons, because every change used the same customer model and settings, and C00 measures this noise directly. It's part of why the same agent's score swings by up to 10 points between runs.
- Task and grader errors are rare (2 of 50).
- To report as: "In a random sample of 50 baseline failures, 70% were attributable to the agent, 26% to the simulated customer, and 4% to task or grader issues."
