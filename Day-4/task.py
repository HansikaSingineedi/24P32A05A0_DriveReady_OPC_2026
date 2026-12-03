import csv
import os
from typing import Literal
from dotenv import load_dotenv
from pydantic import BaseModel, Field
from langchain_groq import ChatGroq
from langchain.tools import tool
from langchain.agents import create_agent

load_dotenv()

llm = ChatGroq(model="openai/gpt-oss-20b", temperature=0.2, max_retries=3)

# --- Sample Inventory & Store Data for The Reading Nook ---
CATALOG = {
    "atomic habits": {"price": 450, "stock": 6},
    "the alchemist": {"price": 320, "stock": 4},
    "clean code": {"price": 1200, "stock": 0},
    "deep work": {"price": 499, "stock": 3},
}

STORE_HOURS = {
    "monday": "10 am to 8 pm",
    "tuesday": "10 am to 8 pm",
    "wednesday": "10 am to 8 pm",
    "thursday": "10 am to 8 pm",
    "friday": "10 am to 9 pm",
    "saturday": "10 am to 9 pm",
    "sunday": "11 am to 6 pm",
}


# 1. Your two @tools with clear docstrings
@tool
def check_book(title: str) -> str:
    """Check price in rupees and stock availability for a book at The Reading Nook.

    Args:
        title: Exact or partial book title, e.g. "Atomic Habits" or "Clean Code"
    """
    book = CATALOG.get(title.lower().strip())
    if not book:
        return f"'{title}' is not in our current catalog. Available titles: {', '.join(CATALOG)}."
    status = f"{book['stock']} copies in stock" if book["stock"] > 0 else "currently out of stock"
    return f"'{title.title()}': Rs {book['price']} ({status})."


@tool
def check_store_hours(day: str) -> str:
    """Check opening hours for The Reading Nook on a specific day of the week.

    Args:
        day: Day of the week, e.g. "sunday" or "friday"
    """
    hours = STORE_HOURS.get(day.lower().strip())
    return f"The Reading Nook is open {hours} on {day.title()}." if hours else f"'{day}' is not a valid day."


# 2. Your Pydantic record class
class BookReservation(BaseModel):
    """A book reservation or special order request from a customer."""
    customer_name: str = Field(description="Customer's first name")
    book_title: str = Field(description="Title of the requested book")
    qty: int = Field(description="Number of copies requested", ge=1)
    pickup_date: str = Field(description="Pickup date as mentioned by the customer")
    fulfillment: Literal["pickup", "delivery"] = Field(description="Either 'pickup' or 'delivery'")


# 3. Your log_... tool saving confirmed records to a CSV sheet
LOG_FILE = os.path.join(os.path.dirname(__file__), "reading_nook_orders.csv")


@tool
def log_book_reservation(
    customer_name: str,
    book_title: str,
    qty: int,
    pickup_date: str,
    fulfillment: str = "pickup",
) -> str:
    """Save a confirmed book reservation to The Reading Nook orders sheet.
    Use only after the customer provides their name, book title, quantity, and pickup date."""
    try:
        record = BookReservation(
            customer_name=customer_name,
            book_title=book_title.lower().strip(),
            qty=qty,
            pickup_date=pickup_date,
            fulfillment=fulfillment.lower().strip(),
        )
    except Exception as e:
        return f"Could not save reservation: {e}. Ask the customer to fix the missing or invalid detail."

    unit_price = CATALOG.get(record.book_title, {}).get("price", 0)
    total = unit_price * record.qty

    file_exists = os.path.exists(LOG_FILE)
    with open(LOG_FILE, mode="a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        if not file_exists:
            writer.writerow(["customer_name", "book_title", "qty", "pickup_date", "fulfillment", "total"])
        writer.writerow([
            record.customer_name,
            record.book_title,
            record.qty,
            record.pickup_date,
            record.fulfillment,
            total,
        ])

    return (
        f"Saved reservation: {record.qty} x '{record.book_title.title()}' for {record.customer_name} "
        f"({record.fulfillment} on {record.pickup_date}), Total: Rs {total}."
    )

booking_result = agent.invoke({
        "messages": [
            {
                "role": "user",
                "content": "Hi, I'm Ananya. Please reserve 2 copies of Atomic Habits for store pickup this Saturday."
            }
        ]
    })
# --- Test #2: with_structured_output on 5 messy messages ---
def run_structured_tests():
    print("\n=== 2. STRUCTURED OUTPUT ON 5 MESSY MESSAGES ===")
    extractor = llm.with_structured_output(BookReservation)
    messy_messages = [
        "hey im ananya pls keep 2 copies of atomic habits for me, picking up this saturday",
        "rohan here!! need 1 clean code delivered by 18 dec urgent",
        "can u hold the alchemist 1 copy till tomorrow evening - karthik",
        "hi this is sneha want 3 deep work books store pickup on sunday",
        "vikram - 1 atomic habits home delivery next monday pls",
    ]
    for msg in messy_messages:
        res = extractor.invoke(f"Extract book reservation details from: {msg}")
        print(f"MSG : {msg}\nDATA: {res.model_dump()}\n")


# --- Test #5: Agent run + Trace count ---
SYSTEM = """ROLE:   You are the friendly bookstore assistant for The Reading Nook.
FACTS:  Out-of-stock books take 3 days to restock. Gift wrapping is free on request.
RULES:  Always use check_book for prices/stock and check_store_hours for timings; never guess.
        Before calling log_book_reservation, confirm customer_name, book_title, qty, pickup_date, and fulfillment.
        Read the reservation back with total after saving.
FORMAT: Under 60 words, warm and helpful."""


def run_agent_trace():
    print("\n=== 5. AGENT TRACE & CALL COUNTS ===")
    agent = create_agent(
        model=llm,
        tools=[check_book, check_store_hours, log_book_reservation],
        system_prompt=SYSTEM,
    )
    result = agent.invoke({
        "messages": [
            {"role": "user", "content": "Are you open on Sunday and is Atomic Habits in stock?"}
        ]
    })

    model_calls = 0
    tool_calls = 0
    for m in result["messages"]:
        m.pretty_print()
        if m.type == "ai":
            model_calls += 1
            tool_calls += len(getattr(m, "tool_calls", []))

    print(f"\nTrace Summary -> Model calls: {model_calls} | Tool calls: {tool_calls}")


if __name__ == "__main__":
    run_structured_tests()
    run_agent_trace()