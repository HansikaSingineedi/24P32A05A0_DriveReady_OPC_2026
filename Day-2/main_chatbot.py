
import os
import json
import functools
from dotenv import load_dotenv
from openai import OpenAI, RateLimitError, APIConnectionError

# Load API key from .env file
load_dotenv()

client = OpenAI(
    api_key=os.getenv("GROQ_API_KEY"),
    base_url="https://api.groq.com/openai/v1"
)

# Model
MODEL = "openai/gpt-oss-20b"

# Bakery menu
MENU = {
    "plum cake": 500,
    "chocolate cake": 650,
    "cupcake": 80
}

# System prompt
SYSTEM = f"""
ROLE: You are a friendly assistant for Sweet Crumbs Home Bakery.

FACTS:
Menu prices: {json.dumps(MENU)}
Orders need 24 hours' notice.
All cakes have eggless versions.

RULES:
Never promise delivery time.
If information is not in FACTS, say "I'll check with the owner."
Remember the customer's name and order during the chat.

FORMAT:
Keep responses under 50 words.
Be friendly.
Reply in English or Telugu, matching the customer's language.
"""


# Decorator to log function calls
def log_call(func):
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        result = func(*args, **kwargs)
        print(f" [log] {func.__name__}{args} -> {result!r}")
        return result

    return wrapper


# Function to calculate item price
@log_call
def get_price(item: str, qty: int = 1) -> int:
    """Return the total price in rupees for the given quantity of a menu item."""
    return MENU[item.lower().strip()] * qty


# Conversation history
history = [
    {"role": "system", "content": SYSTEM}
]

MAX_TURNS = 8


# Chat function
def chat(user_text: str) -> str:
    history.append({
        "role": "user",
        "content": user_text
    })

    recent = [history[0]] + history[1:][-MAX_TURNS:]

    try:
        response = client.chat.completions.create(
            model=MODEL,
            messages=recent,
            temperature=0.3
        )

        reply = response.choices[0].message.content

    except RateLimitError:
        reply = "We're a little busy. Please try again in a minute."

    except APIConnectionError:
        reply = "I can't reach the server right now. Please try again shortly."

    history.append({
        "role": "assistant",
        "content": reply
    })

    return reply


# Display a sample price calculation
print("Total for 6 cupcakes:", get_price("cupcake", 6))


# Interactive chatbot
print("\nWelcome to Sweet Crumbs Home Bakery!")
print("How can I help you today?")
print("Type 'bye', 'exit', or 'quit' to end the chat.\n")

while True:
    user_text = input("You: ")

    if user_text.lower().strip() in ("bye", "exit", "quit"):
        print("Bot: Thank you for visiting Sweet Crumbs!")
        break

    print("Bot:", chat(user_text))
