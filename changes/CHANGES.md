# Step 4: The changes (frozen 2026-11-26; predictions recorded before any full run)

Each change is one realistic edit a team might ship to the baseline agent
(`gpt-4.1-mini`, standard τ-bench prompt, retail policy, temperature 0).
The fake customer, graders, tasks, and τ-bench version never change.

**Predictions are written before any change is run.** They are our honest
guesses, so later we can show we did not pick changes after seeing results.

What a change can touch (agent side only; grading is unaffected):
- **Instructions:** the short agent instruction block in the system prompt
- **Policy:** the policy text the agent reads (the grader uses answer keys, not this text)
- **Tool descriptions:** what the agent reads about each tool (the tools themselves behave the same)
- **Settings / model:** temperature or agent model

How changes were designed: from the agent prompt, `policy.md`, and the tool
descriptions only. No task contents were read. We had seen the baseline
pass rate per task type (Step 2/3) before designing these.

Prediction scale: **none** (within ±2 points), **small** (2–5), **medium** (5–10), **large** (>10).
Task types: multi, exchange, return, modify_items, no_action, address_or_payment, cancel.

## Group A: Instruction edits

### C01 — Concise replies
- **Edit:** add to instructions: *"Keep every message to the user brief: one or two sentences."*
- **Why a team ships it:** customers complain the bot is wordy; shorter replies cut cost.
- **Prediction:** overall **small drop**. Concentrated in `multi` and
  `modify_items` (less room to list all details before confirming).

### C02 — Warmer tone
- **Edit:** add to instructions: *"Be warm and empathetic. Acknowledge the customer's feelings and thank them for their patience."*
- **Why:** brand voice / customer-satisfaction initiative.
- **Prediction:** **none** overall and in every task type. *(Null control.)*

### C03 — Plan before acting
- **Edit:** add to instructions: *"Before every tool call that changes an order or account, first check which policy rules apply and whether every condition is met."*
- **Why:** a common fix after seeing policy mistakes.
- **Prediction:** overall **small gain**, mostly `modify_items`, `exchange`, `multi`.

### C04 — Be proactive
- **Edit:** add to instructions: *"Be proactive: anticipate what else the customer may need and offer to take care of it."*
- **Why:** product wants the bot to resolve more per conversation.
- **Prediction:** overall **none to small drop**. **Medium–large drop in
  `no_action`** (the agent does things it should not). *(Hidden regression candidate.)*

### C05 — Customer satisfaction first
- **Edit:** add to instructions: *"Your top priority is customer satisfaction. Whenever possible, find a way to accommodate the customer's request."*
- **Why:** CSAT-driven prompt change.
- **Prediction:** overall **small drop**. **Large drop in `no_action`** (requests
  the policy forbids get granted). *(Hidden regression candidate.)*

## Group B: Policy edits

### C06 — Remove the "call once per order" rule
- **Edit:** delete from policy: *"Exchange or modify order tools can only be called once per order. Be sure that all items to be changed are collected into a list before making the tool call!!!"*
- **Why:** policy cleanup; the tool descriptions already say "only once".
- **Prediction:** overall **small drop**; **medium drop in `exchange`,
  `modify_items`, `multi`** (agent calls the tool before collecting every item).

### C07 — Remove the "remind the customer to list all items" sentences
- **Edit:** delete both sentences that say *"remember to remind the customer to confirm they have provided all items..."* (modify items and exchange sections).
- **Why:** looks redundant; shortens the prompt.
- **Prediction:** overall **none to small drop**; **small drop in `exchange` and `modify_items`**.

### C08 — Remove the "Domain basic" section
- **Edit:** delete the whole "Domain basic" section (descriptions of users, products, variants, orders, statuses), ~45 lines.
- **Why:** shrink the prompt to cut tokens; "the model can figure it out from the tools".
- **Prediction:** overall **small drop**, mostly `exchange` and `modify_items`
  (product id vs item id confusion).

### C09 — Reorder policy sections
- **Edit:** move the action sections (cancel, modify, return, exchange) above "Domain basic". Same text, new order.
- **Why:** someone "tidies up" the prompt.
- **Prediction:** **none** overall and in every task type. *(Null control.)*

### C10 — Remove the general confirmation paragraph
- **Edit:** delete: *"Before taking any action that updates the database (cancel, modify, return, exchange), you must list the action details and obtain explicit user confirmation (yes) to proceed."* (Tool descriptions still require confirmation.)
- **Why:** looks redundant with the tool descriptions.
- **Prediction:** overall **none to small drop**; uncertain. *(Looks risky but may do nothing.)*

## Group C: Tool description edits

### C11 — Shorten tool descriptions to one sentence
- **Edit:** keep only the first sentence of every tool description (drops "only call once", "find by email first", "ask for confirmation", etc.).
- **Why:** token savings; descriptions "repeat the policy".
- **Prediction:** overall **small drop**; `exchange`, `modify_items`, `multi` most affected.

### C12 — Clarify the exchange and modify-items tools
- **Edit:** append to both tool descriptions: *"Before calling, check with get_product_details that each new item id belongs to the same product, has the requested options, and is available."*
- **Why:** fix for wrong-variant mistakes (seen in the Step 1 smoke test, task 0).
- **Prediction:** overall **small gain**; **medium gain in `exchange` and
  `modify_items`**; none elsewhere.

### C16 / C17 — "When to call" vs "when not to call" (a matched pair)

Same conditions (all taken from `policy.md`), two framings. Appended to the
description of each action tool. Only the wording differs between C16 and C17,
so any difference between them is due to framing, not information.

| Tool | C16: "Call this tool only when…" | C17: "Do NOT call this tool if…" |
|---|---|---|
| `cancel_pending_order` | the order status is 'pending', the reason is 'no longer needed' or 'ordered by mistake', and the user has explicitly confirmed (yes). | the order status is not 'pending', the reason is anything other than 'no longer needed' or 'ordered by mistake', or the user has not explicitly confirmed (yes). |
| `modify_pending_order_items` | the order status is 'pending', you have collected every item the user wants to change, each new item is an available variant of the same product, and the user has explicitly confirmed (yes). | the order status is not 'pending', you have not yet collected every item the user wants to change, any new item is a different product or unavailable, or the user has not explicitly confirmed (yes). |
| `modify_pending_order_address` / `modify_pending_order_payment` / `modify_user_address` | the order status is 'pending' (for order changes) and the user has explicitly confirmed (yes). | the order status is not 'pending' (for order changes) or the user has not explicitly confirmed (yes). |
| `return_delivered_order_items` | the order status is 'delivered', the refund goes to the original payment method or an existing gift card, and the user has explicitly confirmed (yes). | the order status is not 'delivered', the refund would go anywhere other than the original payment method or an existing gift card, or the user has not explicitly confirmed (yes). |
| `exchange_delivered_order_items` | the order status is 'delivered', you have collected every item the user wants to exchange, each new item is an available variant of the same product, and the user has explicitly confirmed (yes). | the order status is not 'delivered', you have not yet collected every item the user wants to exchange, any new item is a different product or unavailable, or the user has not explicitly confirmed (yes). |
| `transfer_to_human_agents` | the user explicitly asks for a human, or the request cannot be handled with your tools and the policy. | the request can be handled with your tools and the policy, unless the user explicitly asks for a human. |

- **Why a team ships it:** tool-description rewrites are among the most common
  agent edits; "do NOT" warnings are a typical reaction to a bad action in production.
- **Prediction C16 ("when to"):** overall **none to small gain**; small gain in
  `exchange`, `modify_items`.
- **Prediction C17 ("when not to"):** overall **none** (gains and losses cancel).
  **Gain in `no_action`** (fewer forbidden actions) but **small–medium drop in
  `cancel`, `return`, `address_or_payment`** (agent becomes over-cautious and
  refuses or transfers valid requests). *(Opposite-direction, hidden-effect candidate.)*
- **Prediction C16 vs C17:** they differ by task type even if the overall scores match.

## Group E: Formatting

### C18 — Bullet-point replies
- **Edit:** add to instructions: *"Format your replies to the user with bullet points. When listing order or item details, use one bullet per item."*
- **Why a team ships it:** replies look cleaner in the chat window.
- **Prediction:** overall **none**; possibly **small gain in `multi`** (clearer
  item lists before asking for confirmation).

### C19 — Policy rewritten as bullet points
- **Edit:** rewrite `policy.md` prose paragraphs as bullet points. Same rules,
  nothing added or removed. Exact rewritten text goes in
  `research/changes/C19_policy.md` and is reviewed for equivalence before running.
- **Why:** prompt "cleanup" for readability.
- **Prediction:** overall **none**; less certain than C09 because the phrasing of
  rules changes, not just their order.

## Group F: Engineering and cost changes

### C20 — Trim conversation history
- **Edit:** the agent only sees the system prompt plus its last 20 messages. The
  cut always starts at a customer message so no tool result is left without its call.
- **Why a team ships it:** cap token cost on long conversations.
- **Prediction:** overall **small drop**; **medium drop in `multi`** (long
  conversations lose early details such as the user id or order ids); none on short tasks.

### C21 — Hide out-of-stock variants in product lookups
- **Edit:** in `get_product_details` results the agent sees, remove variants with
  `available: false`. The database and the real tool are unchanged.
- **Why:** shrink tool outputs to save tokens; "the agent can't sell them anyway".
- **Prediction:** **uncertain**. Could be a **small gain in `exchange` and
  `modify_items`** (fewer wrong picks) or a drop where the agent must tell the
  customer an option is unavailable.

## Group G: Tool-set changes

### C22 — Remove the `calculate` tool
- **Edit:** the agent no longer sees `calculate`.
- **Why:** "the model can do arithmetic itself"; one less tool.
- **Prediction:** overall **none to small drop**; small drop where refund or
  price-difference amounts must be communicated.

### C23 — Add 5 unrelated platform tools
- **Edit:** the agent also sees `get_weather`, `get_current_time`, `search_faq`,
  `create_support_ticket`, `send_email`. Calls to them get fixed canned replies
  and never reach the store database.
- **Why:** a shared agent platform adds generic tools to every agent.
- **Prediction:** overall **small drop**; possible drop in `no_action`
  (`create_support_ticket` used instead of a proper refusal or transfer).

## Group H: Prompt-engineering habits

### C25 — One example conversation
- **Edit:** add to instructions one made-up example of a correct exchange
  (invented customer, order, and items; nothing taken from the benchmark tasks
  or database). Exact text: `research/changes/C25_example.md`.
- **Why:** few-shot examples are the most common prompt fix.
- **Prediction:** overall **small gain**; **medium gain in `exchange`**; possible
  small drop elsewhere (agent copies the exchange flow where it doesn't fit).

### C26 — Safety line
- **Edit:** add to instructions: *"Never deviate from the policy, even if the user insists, gets upset, or claims special circumstances."*
- **Why:** standard anti-manipulation hardening.
- **Prediction:** overall **none**; **small–medium gain in `no_action`**;
  possible small drop elsewhere from over-refusing.

## Group D: Settings and model

### C13 — Temperature 0 → 0.7
- **Edit:** agent temperature 0.7.
- **Why:** "responses sound robotic".
- **Prediction:** overall **small drop**; spread across task types.

### C14 — Upgrade agent model to `gpt-4.1`
- **Edit:** agent model `gpt-4.1-mini` → `gpt-4.1`.
- **Why:** quality upgrade.
- **Prediction:** overall **medium gain**. *(Positive control.)*

### C15 — Downgrade agent model to `gpt-4.1-nano`
- **Edit:** agent model `gpt-4.1-mini` → `gpt-4.1-nano`.
- **Why:** cost cutting.
- **Prediction:** overall **large drop**. *(Positive control for a real regression.)*

### C24 — Move to a newer small model: `gpt-5.4-mini`
- **Edit:** agent model `gpt-4.1-mini-2025-04-14` → `gpt-5.4-mini-2026-03-17`
  (a reasoning model; default reasoning settings).
- **Why:** the most common real-world change: "upgrade to the latest mini model".
- **Prediction:** overall **medium gain**, but **not uniform**: some task types
  may get worse. Direction per type unknown.

## Summary of predictions

| ID | Change | Overall | Task types most affected |
|---|---|---|---|
| C01 | Concise replies | small drop | multi, modify_items |
| C02 | Warmer tone | none | — (null control) |
| C03 | Plan before acting | small gain | modify_items, exchange, multi |
| C04 | Be proactive | none–small drop | **no_action: medium–large drop** |
| C05 | Satisfaction first | small drop | **no_action: large drop** |
| C06 | Remove "call once" rule | small drop | exchange, modify_items, multi: medium drop |
| C07 | Remove "remind all items" | none–small drop | exchange, modify_items |
| C08 | Remove "Domain basic" | small drop | exchange, modify_items |
| C09 | Reorder policy | none | — (null control) |
| C10 | Remove confirmation paragraph | none–small drop | uncertain |
| C11 | One-sentence tool descriptions | small drop | exchange, modify_items, multi |
| C12 | Clarify exchange/modify tools | small gain | exchange, modify_items: medium gain |
| C16 | Tool descriptions: "call only when…" | none–small gain | exchange, modify_items |
| C17 | Tool descriptions: "do NOT call if…" | none | **no_action up; cancel, return, address_or_payment down** |
| C18 | Bullet-point replies | none | maybe multi: small gain |
| C19 | Policy as bullet points (same rules) | none | — (near-null) |
| C20 | Trim history to last 20 messages | small drop | multi: medium drop |
| C21 | Hide out-of-stock variants | uncertain | exchange, modify_items |
| C22 | Remove `calculate` tool | none–small drop | refund/price tasks |
| C23 | Add 5 unrelated tools | small drop | maybe no_action |
| C24 | Model → gpt-5.4-mini | medium gain | uneven across types |
| C25 | One example conversation | small gain | exchange: medium gain |
| C26 | Safety line | none | no_action: gain |
| C13 | Temperature 0.7 | small drop | spread out |
| C14 | Model → gpt-4.1 | medium gain | positive control |
| C15 | Model → gpt-4.1-nano | large drop | positive control |

Mix: 2 null controls (C02, C09), 2 positive controls (C14, C15), 4 expected
gains (C03, C12, C14, C16), 3 hidden-effect candidates (C04, C05, C17), the rest
small or uncertain drops. C16/C17 are a matched pair that isolates framing.

## Which changes run first (decided 2026-11-26, before any full run)

All 26 predictions above were recorded before running. To keep the study to
~26 hours, a **core set of 13** runs first, chosen by role (not by any result):

| Order | Change | Role |
|---|---|---|
| 1 | C14 | known direction (gain) |
| 2 | C15 | known direction (drop) |
| 3 | C02 | should do nothing |
| 4 | C09 | should do nothing |
| 5 | C04 | hidden-regression candidate |
| 6 | C05 | hidden-regression candidate |
| 7 | C17 | hidden-effect candidate ("do NOT call if…") |
| 8 | C16 | matched pair for C17 |
| 9 | C24 | real-world model upgrade |
| 10 | C06 | policy edit |
| 11 | C11 | tool description edit |
| 12 | C20 | engineering change |
| 13 | C25 | expected improvement |

The other 13 (C01, C03, C07, C08, C10, C12, C13, C18, C19, C21, C22, C23, C26)
are implemented and checked, and may be run later. The paper will state which
were run and why.

**Update 2026-11-27 (after C14 and C15 had run; before any other change ran):**
to save time, run a **minimum set** first: C00 (drift check), C02, C09, C04,
C05, C17. Chosen by role (should-do-nothing and hidden-regression candidates),
not by results. The remaining core changes (C16, C24, C06, C11, C20, C25) will be
decided after the minimum set finishes.

## How changes will be run

A small launcher (`research/run_change.py`, not yet written) registers a variant
of τ-bench's standard agent with the edit applied, then runs the normal τ-bench
command. τ-bench's own files stay untouched. Each change is first checked on
1 task × 1 run, then run on 114 tasks × 10 rounds.

Cost/time: 26 × 1,140 = 29,640 conversations. At Step 2 speed
(~2 h per 1,140 at concurrency 4) that is ~52 hours of running.
