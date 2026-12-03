# Day 3 — LangChain Prompts, Memory, Testing & Agent Prep

## Business Chosen
**PageTurn Bookstore** — Local bookstore selling fiction, non-fiction, notebooks, and school textbooks.

## Test Results & Prompt Iteration (Steps 2 & 3)
* **Baseline Pass Rate (`SYSTEM_V1`, `temperature=0.3`):** `9/10 (90%)`
* **Change Made in `SYSTEM_V2`:** Added `"Multiply quantities carefully for totals."` to the `RULES` section.
* **New Pass Rate (`SYSTEM_V2`, `temperature=0.3`):** `9/10 (90%)` — All factual and calculation questions passed; the single failure on `"What are your store timings?"` happened because the model output a Unicode narrow no-break space (`10\u202fAM`) instead of a standard ASCII space (`10 AM`), while responses became noticeably more concise.

## Temperature 1.0 Comparison (Step 4)
* **Run 1 Pass Rate (`temperature=1.0`):** `9/10 (90%)`
* **Run 2 Pass Rate (`temperature=1.0`):** `8/10 (80%)`
* **Observation:** Yes, the results changed between runs. At `temperature=1.0`, phrasing varied noticeably (switching from `Rs` to `₹`), and on Run 2 the model ignored a stated fact (`notebooks in stock`) and defaulted to `"I'll check with the owner"`, showing why lower temperature (`0.3`) is more reliable for rule-bound support bots.

## Agent or Not? — 3 Business Jobs (Step 5)
1. **Calculate total bill for a customer's book order:** **Plain code** — Pure deterministic arithmetic; using an LLM is slower, costs tokens, and risks math mistakes.
2. **Answer customer FAQs about store timings, book formats, and gift wrapping:** **One LLM call** — Needs friendly natural language responses grounded in static store facts, with no external actions required.
3. **Process a book reservation end-to-end (check live stock, calculate total, reserve items, and send confirmation):** **Agent** — Requires a multi-step think → act → observe loop using inventory and order tools based on customer replies.
