import csv
import os
from dotenv import load_dotenv
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_groq import ChatGroq

load_dotenv()

# --- TASK 1: YOUR BUSINESS (BASELINE PROMPT) ---
SYSTEM_V1 = """ROLE:   You are the friendly assistant for PageTurn Bookstore.
FACTS:  Fiction & Non-fiction available. Paperback Rs 300. Hardcover Rs 500.
        Notebooks Rs 80 each. School textbooks available. Free gift wrapping.
        Open 10 AM to 8 PM daily.
RULES:  Never promise home delivery. If something isn't in FACTS,
        say "I'll check with the owner."
FORMAT: Under 50 words, friendly, English or Telugu matching the customer."""

# --- TASK 3: IMPROVED PROMPT (ADDED EXPLICIT MATH RULE) ---
SYSTEM_V2 = """ROLE:   You are the friendly assistant for PageTurn Bookstore.
FACTS:  Fiction & Non-fiction available. Paperback Rs 300. Hardcover Rs 500.
        Notebooks Rs 80 each. School textbooks available. Free gift wrapping.
        Open 10 AM to 8 PM daily.
RULES:  Never promise home delivery. If something isn't in FACTS,
        say "I'll check with the owner." Multiply quantities carefully for totals.
FORMAT: Under 50 words, friendly, English or Telugu matching the customer."""


def build_chain(system_prompt: str, temperature: float = 0.3):
    llm = ChatGroq(model="openai/gpt-oss-20b", temperature=temperature)
    prompt = ChatPromptTemplate.from_messages([
        ("system", system_prompt),
        MessagesPlaceholder("history"),
        ("human", "{question}"),
    ])
    return prompt | llm | StrOutputParser()


# --- TASK 2: YOUR TESTS (RUNS 10 QUESTIONS FROM tests.csv) ---
def run_tests(chain, path: str = "tests.csv") -> float:
    with open(path, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))

    passed = 0
    for row in rows:
        answer = chain.invoke({"history": [], "question": row["question"]})
        ok = row["must_include"].lower() in answer.lower()
        passed += int(ok)
        print("PASS" if ok else "FAIL", "|", row["question"], "->", answer[:70])

    score = (passed / len(rows)) * 100
    print(f"\n{passed}/{len(rows)} passed ({score:.0f}%)\n")
    return score


# --- BEFORE DAY 4: TWO TYPED & DOCUMENTED FUNCTIONS ---
CATALOG: dict[str, dict[str, int | bool]] = {
    "paperback": {"price": 300, "in_stock": True},
    "hardcover": {"price": 500, "in_stock": True},
    "notebook": {"price": 80, "in_stock": True},
    "textbook": {"price": 450, "in_stock": False},
}


def get_price(item_name: str, quantity: int = 1) -> int | None:
    """Calculate the total price in Rupees for a given bookstore item and quantity.

    Args:
        item_name: Name of the item (e.g., 'paperback', 'hardcover', 'notebook').
        quantity: Number of units requested. Defaults to 1.

    Returns:
        Total price in Rupees as an integer, or None if the item is not in the catalog.
    """
    item = CATALOG.get(item_name.strip().lower())
    if item is None:
        return None
    return int(item["price"]) * quantity


def is_available(item_name: str) -> bool:
    """Check whether a requested bookstore item is currently in stock.

    Args:
        item_name: Name of the item to check.

    Returns:
        True if the item exists in the catalog and is in stock, otherwise False.
    """
    item = CATALOG.get(item_name.strip().lower())
    return bool(item and item["in_stock"])


# --- TASK 5: AGENT OR NOT? (3 BUSINESS JOBS) ---
AGENT_OR_NOT: list[dict[str, str]] = [
    {
        "job": "Calculate total bill for a customer's book order",
        "label": "plain code",
        "reason": "Deterministic math (`price * quantity`); fast, free, and exact without an LLM.",
    },
    {
        "job": "Answer customer FAQs about store timings, book formats, and gift wrapping",
        "label": "one LLM call",
        "reason": "Single prompt response grounded in static store facts with no external tools needed.",
    },
    {
        "job": "Process a book reservation end-to-end (check stock, calculate total, reserve, confirm)",
        "label": "agent",
        "reason": "Multi-step think -> act -> observe loop calling inventory and booking tools.",
    },
]


def show_agent_or_not() -> None:
    print("\n--- Task 5: Agent or Not? (3 Business Jobs) ---")
    for i, item in enumerate(AGENT_OR_NOT, start=1):
        print(f"{i}. {item['job']} -> [{item['label'].upper()}] ({item['reason']})")


# --- INTERACTIVE MENU LOOP MATCHED TO ALL TASKS ---
def main_menu() -> None:
    chat_chain = build_chain(SYSTEM_V2, temperature=0.3)
    history: list[tuple[str, str]] = []

    while True:
        print("\n================ PageTurn Bookstore — Day 3 Menu ================")
        print("1. Chat with PageTurn Bookstore Assistant (with memory)")
        print("2. Run tests.csv on Baseline Prompt (SYSTEM_V1)")
        print("3. Compare Baseline (V1) vs Improved Prompt (V2)")
        print("4. Switch Temperature to 1.0 & Run Tests Twice")
        print("5. View 'Agent or Not?' 3 Business Jobs")
        print("6. Test Tool Functions (get_price & is_available)")
        print("0. Exit")

        choice = input("\nEnter your choice (0-6): ").strip()

        if choice == "0":
            print("Exiting PageTurn Bookstore Assistant. Goodbye!")
            break

        elif choice == "1":
            print("\n--- Task 1: Bookstore Chat (type 'back' to return to menu) ---")
            while True:
                q = input("You: ").strip()
                if q.lower() == "back":
                    break
                if not q:
                    continue
                answer = chat_chain.invoke({"history": history, "question": q})
                history.extend([("human", q), ("ai", answer)])
                print(f"Bot: {answer}\n")

        elif choice == "2":
            print("\n--- Task 2: Baseline Prompt (temp=0.3) ---")
            run_tests(build_chain(SYSTEM_V1, temperature=0.3))

        elif choice == "3":
            print("\n--- Task 3: V1 vs V2 Comparison (temp=0.3) ---")
            print("Running V1...")
            v1_score = run_tests(build_chain(SYSTEM_V1, temperature=0.3))
            print("Running V2...")
            v2_score = run_tests(build_chain(SYSTEM_V2, temperature=0.3))
            diff = v2_score - v1_score
            trend = "went up" if diff > 0 else ("went down" if diff < 0 else "stayed the same")
            print(f"Result: V1 = {v1_score:.0f}% | V2 = {v2_score:.0f}% (Pass rate {trend})")

        elif choice == "4":
            print("\n--- Task 4: Temperature 1.0 (Two Runs) ---")
            high_temp_chain = build_chain(SYSTEM_V2, temperature=1.0)
            print("Run 1:")
            r1 = run_tests(high_temp_chain)
            print("Run 2:")
            r2 = run_tests(high_temp_chain)
            print(f"Comparison: Run 1 = {r1:.0f}% | Run 2 = {r2:.0f}%")

        elif choice == "5":
            show_agent_or_not()

        elif choice == "6":
            print("\n--- Before Day 4: Tool Function Check ---")
            item = input("Enter item (paperback / hardcover / notebook / textbook): ").strip()
            qty_str = input("Enter quantity (default 1): ").strip()
            qty = int(qty_str) if qty_str.isdigit() else 1
            print(f"is_available('{item}') -> {is_available(item)}")
            print(f"get_price('{item}', {qty}) -> {get_price(item, qty)}")

        else:
            print("Invalid option. Please choose a number between 0 and 6.")


if __name__ == "__main__":
    main_menu()