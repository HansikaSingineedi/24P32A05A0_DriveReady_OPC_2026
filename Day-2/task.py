
import os
import json
from dotenv import load_dotenv
from openai import OpenAI, RateLimitError, APIConnectionError


load_dotenv()

api_key = os.getenv("GROQ_API_KEY")

if not api_key:
    raise ValueError("GROQ_API_KEY not found. Check your .env file.")

client = OpenAI(
    api_key=api_key,
    base_url="https://api.groq.com/openai/v1"
)

MODEL = "openai/gpt-oss-120b"


def ask_llm(messages, response_format=None):
    """Send messages to the LLM and return its response."""
    try:
        options = {
            "model": MODEL,
            "messages": messages,
            "temperature": 0.2
        }

        if response_format:
            options["response_format"] = response_format

        response = client.chat.completions.create(**options)
        return response.choices[0].message.content

    except RateLimitError:
        return "Error: API rate limit exceeded."

    except APIConnectionError:
        return "Error: Could not connect to the API."

    except Exception as e:
        return f"Error: {e}"


# ==================================================
# TASK 1: PROMPT PARTS - WITH AND WITHOUT RULES
# ==================================================

def prompt_parts_experiment():

    base_prompt = """
    You are a helpful assistant for Sweet Crumbs Home Bakery.

    FACTS:
    - All cakes are freshly prepared.
    - Orders require at least 24 hours' notice.
    """

    rules = """
    RULES:
    - Never invent information.
    - If you do not know something, say you will check with the owner.
    - Never promise something that is not mentioned in the facts.
    """

    question = "Can you deliver in 1 hour?"

    print("\n--- WITHOUT RULES ---")

    prompt_without_rules = base_prompt

    answer1 = ask_llm([
        {"role": "system", "content": prompt_without_rules},
        {"role": "user", "content": question}
    ])

    print(answer1)

    print("\n--- WITH RULES ---")

    prompt_with_rules = base_prompt + rules

    answer2 = ask_llm([
        {"role": "system", "content": prompt_with_rules},
        {"role": "user", "content": question}
    ])

    print(answer2)


# ==================================================
# TASK 2: FEW-SHOT PROMPTING - BUSINESS CLASSIFIER
# ==================================================

def few_shot_experiment():

    system_prompt = """
    You are a business message classifier.

    Classify each message into one of these categories:
    - Order
    - Complaint
    - Enquiry

    Examples:

    Message: I want to buy two chocolate cakes.
    Category: Order

    Message: My cake arrived damaged.
    Category: Complaint

    Message: What flavours do you have?
    Category: Enquiry

    Return only the category name.
    """

    test_messages = [
        "I would like to order three cupcakes.",
        "The cake I received was not fresh.",
        "Do you have eggless cakes?",
        "Please book a plum cake for tomorrow.",
        "My order has not arrived yet."
    ]

    for message in test_messages:

        answer = ask_llm([
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": message}
        ])

        print(f"\nMessage: {message}")
        print(f"Category: {answer}")


# ==================================================
# TASK 3: JSON MODE - ORDER DETAILS
# ==================================================

def json_experiment():

    system_prompt = """
    You are a bakery order assistant.

    Extract the order details from the user's message.

    Return a valid JSON object with exactly these fields:
    - name
    - item
    - qty
    - date
    - eggless

    Use null for any missing information.
    The eggless field must be true or false.
    Return JSON only.
    """

    user_message = input(
        "\nEnter your order (example: I am Ravi, I want 2 eggless plum cakes for Friday): "
    )

    answer = ask_llm([
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_message}
    ], response_format={"type": "json_object"})

    print("\nLLM Response:")
    print(answer)

    try:
        order = json.loads(answer)

        print("\nParsed Order:")
        print("Name:", order.get("name"))
        print("Item:", order.get("item"))
        print("Quantity:", order.get("qty"))
        print("Date:", order.get("date"))
        print("Eggless:", order.get("eggless"))

    except (json.JSONDecodeError, TypeError):
        print("Could not parse the response as valid JSON.")


# ==================================================
# TASK 4: MEMORY - MAX_TURNS = 2
# ==================================================

def memory_experiment():

    MAX_TURNS = 2

    system_prompt = """
    You are a friendly and helpful assistant.
    Answer questions briefly and naturally.
    """

    history = []

    def chat(user_message):
        """Maintain the latest two conversation exchanges."""

        print("\nYou:", user_message)

        history.append({
            "role": "user",
            "content": user_message
        })

        recent_history = history[-(MAX_TURNS * 2):]

        messages = [
            {"role": "system", "content": system_prompt}
        ] + recent_history

        answer = ask_llm(messages)

        print("Bot:", answer)

        history.append({
            "role": "assistant",
            "content": answer
        })

        history[:] = history[-(MAX_TURNS * 2):]

    print("\nWelcome! Let's have a conversation.")
    print("Type 'bye' to exit.")

    chat("My name is Ravi.")
    chat("What is a bakery?")
    chat("Tell me one popular cake flavour.")
    chat("What is my name?")


# ==================================================
# TASK 5: YOUR BUSINESS - SWEET CRUMBS
# ==================================================

def my_business_experiment():

    # Business catalogue
    catalogue = {
        "plum cake": 500,
        "chocolate cake": 650,
        "cupcake": 80,
        "vanilla cake": 450
    }

    def get_price(item: str) -> str:
        """Return the price of an item from the bakery catalogue."""

        price = catalogue.get(item.lower())

        if price is None:
            return "Item not available in the catalogue."

        return f"The price of {item} is Rs. {price}."

    system_prompt = f"""
    You are a customer support assistant for Sweet Crumbs Home Bakery.

    FACTS:
    - We sell freshly prepared cakes and cupcakes.
    - Our catalogue and prices are:
    {json.dumps(catalogue, indent=4)}
    - Orders require at least 24 hours' notice.

    RULES:
    - Never invent prices or product availability.
    - Use only the given catalogue.
    - If an item is unavailable, say so.
    - Keep responses short and helpful.
    """

    print("\n--- SWEET CRUMBS HOME BAKERY ---")
    print("Catalogue:", catalogue)

    item = input("\nEnter an item to check its price: ")

    print(get_price(item))

    question = input("\nAsk the bakery a question: ")

    answer = ask_llm([
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": question}
    ])

    print("\nAssistant:", answer)


# ==================================================
# MAIN MENU
# ==================================================

while True:
    print("1. Prompt Parts Experiment")
    print("2. Few-Shot Prompting")
    print("3. JSON Experiment")
    print("4. Memory Experiment")
    print("5. Your Business")
    print("0. Exit")

    choice = input("\nEnter your choice: ")

    if choice == "1":
        prompt_parts_experiment()

    elif choice == "2":
        few_shot_experiment()

    elif choice == "3":
        json_experiment()

    elif choice == "4":
        memory_experiment()

    elif choice == "5":
        my_business_experiment()

    elif choice == "0":
        print("Exiting Day 2 tasks.")
        break

    else:
        print("Invalid choice. Please try again.")
