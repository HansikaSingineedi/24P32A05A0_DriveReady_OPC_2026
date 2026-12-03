# Tools, Pydantic Validation & Logging (The Reading Nook)

## Completed Tasks
- [x] `task.py`: Built `@tool` functions (`check_book`, `check_store_hours`, `log_book_reservation`) and `BookReservation` Pydantic model for **The Reading Nook**.
- [x] `with_structured_output`: Tested extraction on 5 messy customer messages.
- [x] `businessFacts.txt`: Added 18 store facts for Day 5 RAG.
- [x] Edge-case testing: Verified handling of unknown book titles, missing pickup dates, and invalid (`0`) quantities.

## Experiment #4: Break It (`tool1` with docstring `"does stuff"`)
- **Result:** When `check_book` was temporarily renamed to `tool1` with a vague docstring (`"does stuff"`), the agent struggled to reliably identify the tool's purpose compared to having descriptive `snake_case` naming and clear docstrings. Reverted back to `check_book` with full parameter documentation.

## Experiment #5: Trace Count
- **Prompt:** `"Are you open on Sunday and is Atomic Habits in stock?"`
- **Model calls:** 3
- **Tool calls:** 2 (`check_store_hours` + `check_book`)