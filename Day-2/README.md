# Day 2 – Agentic AI Experiments

## Overview

This project explores different LLM concepts using Python and the Groq API. It includes five experiments based on prompt engineering, few-shot prompting, structured output, conversation memory, and a custom business chatbot.

## Technologies Used

- Python
- Groq API
- OpenAI Python SDK
- JSON
- Python-dotenv

---


## Part 1: Main Build – Sweet Crumbs Home Bakery Chatbot

**Objective: **

Build an interactive LLM-powered chatbot that can respond to customer queries, use bakery information, calculate prices, and maintain conversation context.

**Implementation: **

Created a product menu using a Python dictionary containing product names and prices.

Built a system prompt using the bakery's role, facts, rules, and response format.

Implemented a get_price() function to calculate the total price based on the item and quantity.

Used a decorator (@log_call) to log function calls and their results.

Maintained conversation history using a Python list.

Used MAX_TURNS to limit the conversation history sent to the model.

Used try/except to handle API rate-limit and connection errors.

Implemented an interactive chat loop that continues until the customer enters bye, exit, or quit.

**Key Takeaways: **

A system prompt defines the assistant's role and behaviour.

Dictionaries store menu information as key-value pairs.

Functions make operations reusable.

Decorators add functionality to existing functions without changing their original logic.

Conversation history provides context to otherwise stateless LLM API calls.

Exception handling helps manage API errors gracefully.

## Part 2: Tasks Experiment


## Activity 1: Prompt Parts Experiment

**Objective:** Understand how adding rules to a system prompt affects an LLM's response.

**Implementation:**

- Created a system prompt containing bakery facts.
- Tested the question: "Can you deliver in 1 hour?"
- First, sent the prompt without rules.
- Then, added rules instructing the model not to invent information and tested the same question again.

**Observations:**

- Without rules, the model correctly mentioned the 24-hour notice requirement but also suggested ready-to-go items, which were not included in the given facts.
- With rules, the response was more direct and stayed within the provided information.

**Key Takeaway:**

Facts provide information to the model, while rules guide how it should respond. Rules help reduce unsupported responses but do not guarantee that hallucinations will never occur.

---

## Activity 2: Few-Shot Prompting

**Objective:** Understand how examples in a prompt help an LLM perform a classification task.

**Implementation:**

Created a business message classifier with three categories:

- Order
- Complaint
- Enquiry

Provided three example messages with their corresponding categories and tested the classifier with five new messages.

**Results:**

| Test Message | Predicted Category |
|---|---|
| I would like to order three cupcakes. | Order |
| The cake I received was not fresh. | Complaint |
| Do you have eggless cakes? | Enquiry |
| Please book a plum cake for tomorrow. | Order |
| My order has not arrived yet. | Complaint |

**Key Takeaway:**

Few-shot prompting provides examples within the prompt to guide the model's responses without requiring model training or fine-tuning.

---

## Activity 3: JSON Mode

**Objective:** Generate structured information from a natural language order.

**Implementation:**

- Created a bakery order assistant.
- Instructed the model to return order details in JSON format.
- Extracted the customer's name, item, quantity, date, and eggless preference.
- Used `json.loads()` to convert the JSON response into a Python dictionary.
- Used exception handling to handle invalid JSON responses.

**Sample Input:**

```text
I am Hansika. I would like 5 cheesecakes for New Year.
```

**Observed JSON Output:**

```json
{
    "name": "Hansika",
    "item": "cheesecake",
    "qty": 5,
    "date": "New Year",
    "eggless": null
}
```

The JSON response was successfully converted into a Python dictionary. Since the eggless preference was not specified, its value was `null` in JSON and `None` in Python.

**Key Takeaway:**

JSON mode helps obtain structured output from an LLM. Python's `json.loads()` converts JSON text into Python objects that can be accessed and processed programmatically.

---

## Activity 4: Conversation Memory

**Objective:** Understand how conversation history affects an LLM's ability to remember previous information.

**Implementation:**

- Set `MAX_TURNS = 2`.
- Maintained conversation history using a Python list.
- Added user messages and assistant responses to the history.
- Sent only the latest two exchanges to the LLM with each request.
- Tested whether the assistant could recall a name provided earlier in the conversation.

**Test Conversation:**

1. User: My name is Ravi.
2. User: What is a bakery?
3. User: Tell me one popular cake flavour.
4. User: What is my name?

**Observation:**

The assistant initially acknowledged the name Ravi. After three subsequent exchanges, the original name information was no longer included in the conversation context. When asked again, the assistant responded that it did not have that information.

**Key Takeaway:**

LLMs are stateless between independent API calls by default. An application can maintain conversation history and send relevant messages with each request to provide context.

Limiting conversation history reduces the amount of context sent to the model, but older information may be lost.

---

## Activity 5: Your Business – Sweet Crumbs Home Bakery

**Objective:** Build a simple business assistant using a custom catalogue, Python functions, and a system prompt.

**Implementation:**

- Created a product catalogue using a Python dictionary.
- Stored product names and their prices.
- Implemented a `get_price()` function to retrieve product prices.
- Added a docstring and type hints to the function.
- Created a custom system prompt containing business facts and rules.
- Used the LLM to answer customer queries based on the provided information.

**Catalogue:**

| Product | Price |
|---|---:|
| Plum Cake | ₹500 |
| Chocolate Cake | ₹650 |
| Cupcake | ₹80 |
| Vanilla Cake | ₹450 |

**Observed Results:**

- Price of vanilla cake: ₹450.
- When asked about today's special, the assistant referred to the regular menu instead of inventing a special offer.

**Key Takeaway:**

Python dictionaries help organize business data, while functions make operations reusable. A well-defined system prompt guides the LLM to respond according to the business information and rules.