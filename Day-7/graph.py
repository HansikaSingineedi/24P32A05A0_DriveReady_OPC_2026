from typing import Optional

from pydantic import BaseModel, Field
from typing_extensions import TypedDict

from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import interrupt

from tools import MENU, llm, calculate_total, save_order


# Order item validation
class OrderItem(BaseModel):

    product: str = Field(
        description="Stationery product name"
    )

    quantity: int = Field(
        gt=0,
        description="Number of products required"
    )


# Customer order validation
class OrderDetails(BaseModel):

    name: Optional[str] = None

    items: list[OrderItem] = Field(
        default_factory=list
    )

    pickup_date: Optional[str] = None


# LangGraph state
class CampusState(TypedDict, total=False):

    message: str
    history: list
    order: dict
    approved: bool
    reply: str
    needs_details: bool


# Structured output
extractor = llm.with_structured_output(OrderDetails)


# NODE 1: Extract customer order
def sales(state: CampusState) -> dict:

    history = state.get("history", [])

    history.append(state["message"])

    conversation = "\n".join(history)

    order = extractor.invoke([
        (
            "system",
            """
            You are an AI order assistant for Campus Corner
            Stationery Store.

            Extract the complete order from the conversation.

            Required information:
            1. Customer name
            2. Product names
            3. Product quantities
            4. Pickup date

            Available products:
            notebook, blue pen, black pen, pencil,
            eraser, geometry box, marker, file.

            Understand different ways customers mention products.

            Remember previous conversation details.

            Do not invent missing information.
            Do not invent products or quantities.
            """
        ),
        ("human", conversation)
    ])

    items = [
        item.model_dump()
        for item in order.items
    ]

    return {
        "history": history,
        "order": {
            "name": order.name,
            "items": items,
            "pickup_date": order.pickup_date
        }
    }


# NODE 2: Check missing information
def check_order(state: CampusState) -> dict:

    order = state["order"]

    missing = []

    if not order.get("name"):
        missing.append("your name")

    if not order.get("items"):
        missing.append("stationery products and quantities")

    if not order.get("pickup_date"):
        missing.append("pickup date")

    invalid_products = [
        item["product"]
        for item in order.get("items", [])
        if item["product"].lower().strip() not in MENU
    ]

    if invalid_products:
        return {
            "reply": (
                f"Sorry, {', '.join(invalid_products)} "
                "are not available in our menu. "
                f"Please choose from: {', '.join(MENU.keys())}."
            ),
            "needs_details": True
        }

    if missing:

        return {
            "reply": (
                "I need a few more details: "
                + ", ".join(missing)
                + "."
            ),
            "needs_details": True
        }

    # Normalize product names
    for item in order["items"]:
        item["product"] = item["product"].lower().strip()

    total = calculate_total(order["items"])

    order["total"] = total

    return {
        "order": order,
        "needs_details": False
    }


# NODE 3: Prepare order summary
def prepare_order(state: CampusState) -> dict:

    order = state["order"]

    summary = []

    for item in order["items"]:

        price = MENU[item["product"]]

        subtotal = price * item["quantity"]

        summary.append(
            f"{item['quantity']} x {item['product']} "
            f"= Rs. {subtotal}"
        )

    return {
        "reply": (
            f"Customer: {order['name']}\n"
            + "\n".join(summary)
            + f"\nPickup Date: {order['pickup_date']}"
            + f"\nTotal Amount: Rs. {order['total']}"
        )
    }


# NODE 4: Customer confirmation
def customer_confirmation(state: CampusState) -> dict:

    decision = interrupt({
        "question": "Do you confirm this order?",
        "order": state["order"]
    })

    approved = (
        str(decision).strip().lower()
        in {"yes", "y"}
    )

    return {"approved": approved}


# NODE 5: Save confirmed order
def operations(state: CampusState) -> dict:

    order = state["order"]

    save_order(order)

    return {
        "reply": (
            f"Thank you {order['name']}! "
            "Your order has been confirmed successfully.\n"
            f"Total Amount: Rs. {order['total']}\n"
            f"Pickup Date: {order['pickup_date']}\n"
            "Please confirm product availability "
            "and pickup arrangements with the store."
        )
    }


# NODE 6: Decline order
def decline(state: CampusState) -> dict:

    return {
        "reply": (
            "Your order was cancelled. "
            "No order has been saved."
        )
    }


# Conditional routing
def route_order(state: CampusState) -> str:

    if state["needs_details"]:
        return "missing"

    return "prepare"


def after_confirmation(state: CampusState) -> str:

    if state["approved"]:
        return "operations"

    return "decline"


# Build LangGraph workflow
builder = StateGraph(CampusState)

builder.add_node("sales", sales)
builder.add_node("check_order", check_order)
builder.add_node("prepare_order", prepare_order)
builder.add_node(
    "customer_confirmation",
    customer_confirmation
)
builder.add_node("operations", operations)
builder.add_node("decline", decline)


builder.add_edge(START, "sales")

builder.add_edge("sales", "check_order")

builder.add_conditional_edges(
    "check_order",
    route_order,
    {
        "missing": END,
        "prepare": "prepare_order"
    }
)

builder.add_edge(
    "prepare_order",
    "customer_confirmation"
)

builder.add_conditional_edges(
    "customer_confirmation",
    after_confirmation,
    {
        "operations": "operations",
        "decline": "decline"
    }
)

builder.add_edge("operations", END)

builder.add_edge("decline", END)


# Compile graph with memory
graph = builder.compile(
    checkpointer=InMemorySaver()
)