import csv
import os
from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_groq import ChatGroq

load_dotenv()

llm = ChatGroq(model="openai/gpt-oss-20b", temperature=0.3)

SYSTEM = """ROLE:   You are the friendly assistant for Sweet Crumbs Home Bakery.
FACTS:  Plum cake Rs 500. Chocolate cake Rs 650. Cupcake Rs 80 each.
        Orders need 24 hours' notice. All cakes have eggless versions.
RULES:  Never promise a delivery time or place. If it isn't in FACTS,
        say "I'll check with the owner." Work out totals carefully.
FORMAT: Under 50 words, friendly, English or Telugu matching the customer."""

prompt = ChatPromptTemplate.from_messages([
    ("system", SYSTEM),
    MessagesPlaceholder("history"),
    ("human", "{question}"),
])
chain = prompt | llm | StrOutputParser()

history: list[tuple[str, str]] = []


def ask(question: str) -> str:
    answer = chain.invoke({"history": history, "question": question})
    history.extend([("human", question), ("ai", answer)])
    return answer


def run_sweet_crumbs_tests() -> None:
    sample_tests = [
        {"question": "Do you make eggless cakes?", "must_include": "eggless"},
        {"question": "Can I get a cake today?", "must_include": "24 hours"},
        {"question": "Do you deliver to Kakinada?", "must_include": "check with the owner"},
        {"question": "What is the cost of 6 cupcakes?", "must_include": "480"},
        {"question": "How much is a plum cake?", "must_include": "500"},
    ]
    passed = 0
    for row in sample_tests:
        answer = chain.invoke({"history": [], "question": row["question"]})
        ok = row["must_include"].lower() in answer.lower()
        passed += int(ok)
        print("PASS" if ok else "FAIL", "|", row["question"], "->", answer[:70])
    print(f"\nSweet Crumbs Score: {passed}/{len(sample_tests)} ({passed / len(sample_tests):.0%})")


if __name__ == "__main__":
    print("--- Memory Check ---")
    print(ask("Hi, I'm Ravi. Do you make eggless cakes?"))
    print(ask("What's my name?"))

    print("\n--- Sweet Crumbs Tests ---")
    run_sweet_crumbs_tests()

    print("\n--- Agent Sneak Peek ---")
    agent = create_agent(model=llm, tools=[], system_prompt=SYSTEM)
    result = agent.invoke({"messages": [{"role": "user", "content": "Do you make eggless cakes?"}]})
    print(result["messages"][-1].content)