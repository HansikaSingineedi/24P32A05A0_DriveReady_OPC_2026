# Complete Single Agent: RAG + Thread Memory (The Reading Nook)

## Completed Tasks
- [x] Loaded all 18 store facts from `Day-4/businessFacts.txt` into a ChromaDB collection (`reading_nook_faq`).
- [x] Built `search_store_faq` tool with clear topic coverage in its docstring.
- [x] Wired `InMemorySaver` checkpointer into the agent and verified isolated memory across two `thread_id`s (`ravi` vs `sravani`).
- [x] Verified fallback guardrail (`"I'll check with the owner."`) on out-of-scope questions.

## Experiment #4: Break It (Out-of-Scope Question)
- **Question:** `"Do you sell coffee mugs?"` / `"Do you sell laptops or coffee mugs?"`
- **Result:** The agent queried `search_store_faq`, found no matching policy/product in `businessFacts.txt`, and properly responded with `"I'll check with the owner."` instead of hallucinating.

## Experiment #5: Test Sign-Off (`tests.csv`)
- **Pass Rate:** *(Update with your exact score after running `python task.py`, e.g., `7/7 (100.0%)`)*

## Before Day 6: Customer Request Flow (Text Diagram)
```text
Customer Message
       │
       ▼
  [Agent Brain]
   ├── Policy / FAQ? ──────► search_store_faq (ChromaDB) ──► Answer from facts (or "check with owner")
   ├── Book Price / Stock? ► check_book ───────────────────► Reply with Rs & stock count
   ├── Store Timings? ─────► check_store_hours ────────────► Reply with hours
   └── Reserve Book? ──────► Check all 5 fields present?
                               ├── Missing fields ─────────► Ask customer for missing details
                               └── Complete ───────────────► log_book_reservation (CSV) ──► Confirm & read back total