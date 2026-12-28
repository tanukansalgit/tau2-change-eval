# Step 3: Task types

- **Date:** 2026-11-26
- **Script:** `research/scripts/label_task_types.py`
- **Output:** `research/task_types.csv` (task_id, task_type, split, operations)
- No model calls.

## Rule

The type is what a **correct agent must do**, taken from each task's answer-key
write actions (not what the customer asks for):

| Answer-key write action | Operation |
|---|---|
| `cancel_pending_order` | cancel |
| `return_delivered_order_items` | return |
| `exchange_delivered_order_items` | exchange |
| `modify_pending_order_items` | modify_items |
| `modify_pending_order_address`, `modify_user_address`, `modify_pending_order_payment` | address_or_payment |

- No operation → `no_action` (lookup only, a refusal the policy requires, or a handoff to a human)
- Exactly one operation → that operation
- Two or more operations → `multi`

`transfer_to_human_agents` and read-only tools don't count as operations.

## Counts

| Task type | All | Train | Test |
|---|---|---|---|
| multi | 30 | 18 | 12 |
| exchange | 24 | 16 | 8 |
| return | 20 | 15 | 5 |
| modify_items | 14 | 9 | 5 |
| no_action | 10 | 6 | 4 |
| address_or_payment | 8 | 4 | 4 |
| cancel | 8 | 6 | 2 |
| **total** | **114** | **74** | **40** |

Every type has at least 8 tasks. Test-split counts are small (2–12), so final
results should be reported on all 114 tasks; the train split is only for
designing the changes (Step 4).

## Spot check (10 random tasks, seed 7)

All 10 labels matched the answer key. Notable cases:
- Task 12: the customer asks to cancel/return everything, but the answer key has
  no write action → `no_action` (the policy forbids it).
- Task 50: the customer asks to undo a cancellation, which isn't allowed → `no_action`.
- Task 19: the customer asks for a return and an exchange; the answer key only
  does the return → `return`.

Hence the name `no_action` rather than "info only".

## Baseline by task type (Step 2 data, unchanged agent, 10 rounds)

| Task type | Tasks | 10-run pass rate | Lowest–highest single round | Tasks with mixed results |
|---|---|---|---|---|
| multi | 30 | 0.56 | 0.47–0.63 | 26/30 |
| exchange | 24 | 0.65 | 0.54–0.71 | 17/24 |
| return | 20 | 0.67 | 0.60–0.75 | 14/20 |
| modify_items | 14 | 0.49 | 0.36–0.57 | 9/14 |
| no_action | 10 | 0.93 | 0.80–1.00 | 3/10 |
| address_or_payment | 8 | 0.79 | 0.50–0.88 | 5/8 |
| cancel | 8 | 0.71 | 0.50–1.00 | 5/8 |

For the same unchanged agent, a single round can put `cancel` anywhere from 50%
to 100%, and `address_or_payment` anywhere from 50% to 88%. Per-type verdicts from
one run are unreliable, especially for small types.
