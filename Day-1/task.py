# ==================================
# DAY 1 - AGENTIC AI
# ==================================

import os
from dotenv import load_dotenv
from langchain_groq import ChatGroq

load_dotenv()

# Initialize Groq model
llm = ChatGroq(
    model="openai/gpt-oss-120b",
    temperature=0.2
)

# Activity 1: Temperature Experiment

print("Temperature = 0.2")

for i in range(3):
    response = llm.invoke(
    "Write exactly ONE short tagline for Sweet Crumbs. "
    "Do not provide alternatives or explanations.")
    print(response.content)


# Change temperature to 1.2
llm_creative = ChatGroq(
    model="openai/gpt-oss-120b",
    temperature=1.2
)

print("\nTemperature = 1.2")

for i in range(3):
    response = llm_creative.invoke("Write a tagline for Sweet Crumbs")
    print(response.content)

# ==========================================
# Activity 2: Hallucination Experiment
# ==========================================

# System prompt WITHOUT FACTS
SYSTEM_NO_FACTS = """You are the assistant for Sweet Crumbs Home Bakery.
Rules: Never promise a delivery time.
If the answer isn't known, say "I'll check with the owner."
Format: Under 50 words, friendly English or Telugu."""

# Ask about delivery to Kakinada
response = llm.invoke([
    ("system", SYSTEM_NO_FACTS),
    ("human", "Do you deliver to Kakinada?")
])

print("\nActivity 2: Hallucination Experiment")
print(response.content)


# ==========================================
# Activity 3: No Memory Experiment
# ==========================================

print("\nActivity 3: No Memory Experiment")

# First API call
response1 = llm.invoke("My name is Ravi.")
print("First response:", response1.content)

# Second API call (separate call)
response2 = llm.invoke("What is my name?")
print("Second response:", response2.content)

# Same conversation with both messages

response = llm.invoke([
    ("human", "My name is Ravi."),
    ("human", "What is my name?")
])

print("\nSame conversation:")
print(response.content)


# ==========================================
# Activity 4: Token Comparison
# ==========================================

print("\nActivity 4: Token Comparison")

# English question
english_response = llm.invoke("What are the benefits of drinking water? Answer in 2 sentences.")

# Telugu question
telugu_response = llm.invoke("నీళ్లు తాగడం వల్ల కలిగే ప్రయోజనాలు ఏమిటి? రెండు వాక్యాల్లో సమాధానం ఇవ్వండి.")

# Display responses
print("\nEnglish Response:")
print(english_response.content)

print("\nTelugu Response:")
print(telugu_response.content)

# Compare token usage
print("\nToken Usage:")

print("English input tokens:",
      english_response.usage_metadata["input_tokens"])

print("Telugu input tokens:",
      telugu_response.usage_metadata["input_tokens"])


# ==========================================
# Activity 5: My Business - Bookstore
# ==========================================

print("\nActivity 5: The Reading Nook Bookstore")

BOOKSTORE_SYSTEM = """ROLE:
You are the customer assistant for The Reading Nook bookstore.

FACTS:
1. The store sells fiction, non-fiction and academic books.
2. Paperback novels start at Rs 199.
3. Free delivery is available on orders above Rs 999.
4. Orders are processed within 2 business days.
5. Customers can return damaged books within 7 days of delivery.

RULES:
1. Never invent book availability or prices.
2. Never guarantee exact delivery dates.
3. If information is unavailable, say "I'll check with the store."

FORMAT:
Reply politely in under 60 words.
"""

def ask_bookstore(question):
    return llm.invoke([
        ("system", BOOKSTORE_SYSTEM),
        ("human", question)
    ]).content


# Three customer questions
questions = [
    "Do you sell academic books?",
    "Is delivery free for an order worth Rs 1200?",
    "Do you have Harry Potter books in stock?"
]

for question in questions:
    print("\nCustomer:", question)
    print("Assistant:", ask_bookstore(question))
