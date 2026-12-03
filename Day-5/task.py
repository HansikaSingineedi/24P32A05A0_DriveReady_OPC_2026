import csv
import os
import sys
import chromadb
from dotenv import load_dotenv
from langgraph.checkpoint.memory import InMemorySaver
from langchain_groq import ChatGroq
from langchain.tools import tool
from langchain.agents import create_agent

# Load GROQ_API_KEY from root .env
load_dotenv()

# Import Day-4 tools from ../Day-4/task.py
DAY4_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "Day-4"))
sys.path.append(DAY4_DIR)
from task import check_book, check_store_hours, log_book_reservation

llm = ChatGroq(model="openai/gpt-oss-20b", temperature=0.2, max_retries=3)

# --- 1. Load your 18 facts from Day-4/businessFacts.txt into ChromaDB ---
FACTS_FILE = os.path.join(DAY4_DIR, "businessFacts.txt")
with open(FACTS_FILE, mode="r", encoding="utf-8") as f:
    facts = [line.strip() for line in f if line.strip()]

chroma_client = chromadb.Client()
faq_collection = chroma_client.get_or_create_collection(name="reading_nook_faq")
faq_collection.upsert(
    ids=[f"fact_{i+1}" for i in range(len(facts))],
    documents=facts,
)
print(f"Loaded {faq_collection.count()} facts into ChromaDB.")


# --- 2. Your search_... tool ---
@tool
def search_store_faq(question: str) -> str:
    """Search The Reading Nook's policies and FAQs: location, delivery fees, student discounts,
    bulk discounts, return/exchange rules, gift wrapping, restock times, book club, payment methods, and Wi-Fi lounge.
    Use for any question about store policies or general rules, not for specific book prices/stock or daily hours."""
    results = faq_collection.query(query_texts=[question], n_results=3)
    return "\n".join(results["documents"][0])


# --- 3. Agent with Memory (InMemorySaver) + RAG ---
SYSTEM = """ROLE:   You are the friendly bookstore assistant for The Reading Nook.
RULES:  Use check_book for book prices/stock and check_store_hours for opening timings; never guess them.
        For any policy, discount, delivery, or store FAQ question, use search_store_faq and answer ONLY from what it returns.
        If the answer isn't in the returned facts or tools, say "I'll check with the owner." Do NOT make anything up.
        Before calling log_book_reservation, confirm customer_name, book_title, qty, pickup_date, and fulfillment.
FORMAT: Under 60 words, warm and helpful."""

agent = create_agent(
    model=llm,
    tools=[check_book, check_store_hours, log_book_reservation, search_store_faq],
    system_prompt=SYSTEM,
    checkpointer=InMemorySaver(),
)


def chat(thread_id: str, text: str) -> str:
    config = {"configurable": {"thread_id": thread_id}}
    try:
        result = agent.invoke({"messages": [{"role": "user", "content": text}]}, config)
        return result["messages"][-1].content
    except Exception as e:
        print("Agent error:", e)
        return "Sorry, I'm a little busy. Please try again in a minute."


# --- Test #3 & #4: Two threads + Memory + RAG + Out-of-scope Break It ---
def run_conversation_demos():
    print("\n=== 3 & 4. MULTI-THREAD MEMORY, RAG & BREAK-IT TEST ===")
    print("Ravi  :", chat("ravi", "Hi, I'm Ravi. Is home delivery free if I buy Clean Code?"))
    print("Ravi  :", chat("ravi", "Also, do you have free gift wrapping?"))
    print("Sravani:", chat("sravani", "Can I exchange a highlighted book after 3 days?"))
    print("Ravi  :", chat("ravi", "What's my name, and do you sell coffee mugs?"))  # Memory + Break-it check
    print("Sravani:", chat("sravani", "Do you know my name?"))  # Should NOT know Ravi's name


# --- Test #5: Automated Test Suite & Pass Rate Sign-off ---
def run_tests():
    print("\n=== 5. TEST SUITE SIGN-OFF ===")
    tests_path = os.path.join(os.path.dirname(__file__), "tests.csv")
    passed = 0
    total = 0

    with open(tests_path, mode="r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for idx, row in enumerate(reader, start=1):
            total += 1
            question = row["question"].strip()
            expected = row["expected"].strip().lower()
            # Fresh thread per test so runs stay independent
            reply = chat(f"test_thread_{idx}", question)
            is_pass = expected in reply.lower()
            if is_pass:
                passed += 1
            status = "PASS" if is_pass else "FAIL"
            print(f"[{status}] Q: {question}\n       Expected: '{expected}' | Got: {reply}\n")

    rate = (passed / total) * 100 if total else 0
    print(f"Final Sign-Off Score: {passed}/{total} passed ({rate:.1f}%)")


if __name__ == "__main__":
    run_conversation_demos()
    run_tests()