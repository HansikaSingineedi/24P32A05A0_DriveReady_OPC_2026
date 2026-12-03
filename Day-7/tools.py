from pathlib import Path
from datetime import datetime
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from openpyxl import Workbook, load_workbook

load_dotenv()

# Groq LLM
llm = ChatGroq(
    model="openai/gpt-oss-20b",
    temperature=0.2,
    max_retries=3
)

# Stationery Menu (Prices in INR)
MENU = {
    "notebook": 50,
    "blue pen": 10,
    "black pen": 10,
    "pencil": 5,
    "eraser": 5,
    "geometry box": 80,
    "marker": 25,
    "file": 20
}

# Excel file location
ORDER_FILE = (
    Path(__file__).resolve().parent
    / "data"
    / "Campus_Corner_Orders.xlsx"
)

HEADERS = [
    "Order ID",
    "Date & Time",
    "Customer Name",
    "Product",
    "Quantity",
    "Unit Price",
    "Subtotal",
    "Pickup Date",
    "Total Amount"
]


def get_price(product: str) -> int:
    """Get the price of a stationery product."""

    product = product.lower().strip()

    if product not in MENU:
        raise ValueError("Product not found in menu.")

    return MENU[product]


def calculate_total(items: list) -> float:
    """Calculate the total order amount."""

    total = 0

    for item in items:
        price = get_price(item["product"])
        total += price * item["quantity"]

    return total


def save_order(order: dict) -> None:
    """Save confirmed orders into Excel."""

    ORDER_FILE.parent.mkdir(parents=True, exist_ok=True)

    if ORDER_FILE.exists():
        workbook = load_workbook(ORDER_FILE)
        sheet = workbook.active
    else:
        workbook = Workbook()
        sheet = workbook.active
        sheet.title = "Orders"
        sheet.append(HEADERS)

    order_id = datetime.now().strftime("%Y%m%d%H%M%S")
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    for item in order["items"]:

        price = get_price(item["product"])

        subtotal = price * item["quantity"]

        sheet.append([
            order_id,
            timestamp,
            order["name"],
            item["product"],
            item["quantity"],
            price,
            subtotal,
            order["pickup_date"],
            order["total"]
        ])

    workbook.save(ORDER_FILE)