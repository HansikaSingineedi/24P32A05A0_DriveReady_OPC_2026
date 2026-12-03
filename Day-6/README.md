# LangGraph Intent Routing and Tool-Calling Chatbots

## Overview

This project demonstrates two applications built using **LangGraph and Groq**.

1. **Campus Corner Intent Routing Chatbot** – identifies customer intent and routes messages to the appropriate assistant.
2. **Wikipedia Tool-Calling Chatbot** – uses a Wikipedia tool to retrieve information when required.

## Technologies Used

- Python
- LangGraph
- LangChain
- Groq API
- GPT-OSS-20B
- Pydantic
- OpenPyXL
- Wikipedia API

## Part A – Campus Corner Intent Routing Chatbot

The Campus Corner Stationery Store Assistant classifies customer messages into three categories:

| Intent | Description |
|---|---|
| Order | Customers who want to purchase stationery or request pickup |
| FAQ | Questions about product prices, shop hours, or pickup |
| Other | Greetings or unrelated messages |

### Key Features

- **Intent Classification:** Uses an LLM to identify customer intent.
- **Conditional Routing:** LangGraph directs messages to the appropriate node.
- **FAQ Agent:** Answers product price and shop-hours questions using tools.
- **Order Agent:** Helps collect customer name, product, quantity, and pickup date.
- **Price Tool:** Retrieves sample product prices.
- **Shop Hours Tool:** Provides regular store opening hours.
- **Order Logging:** Saves confirmed demo pickup requests into an Excel workbook.
- **Confirmation Check:** Requires explicit customer confirmation (`YES`) before saving an order.

### Workflow

`Customer Message → Intent Classification → Conditional Routing → FAQ / Order / Other → Response`

### Sample Product Catalogue

| Product | Sample Price |
|---|---:|
| Notebook | ₹50 |
| Blue Pen | ₹10 |
| Black Pen | ₹10 |
| Pencil | ₹5 |
| Eraser | ₹5 |
| Geometry Box | ₹80 |
| Marker | ₹25 |
| File | ₹20 |

*These are demonstration prices, not live store prices.*

### Excel Order Storage

The application creates an Excel workbook named:

`Campus_Corner_Day6_Orders.xlsx`

It stores:
- Customer Name
- Product
- Quantity
- Pickup Date
- Confirmation Status

The shop must still confirm actual stock, prices, and pickup details.

## Part B – Wikipedia Tool-Calling Chatbot

This application demonstrates how an LLM can decide when to use an external tool.

### Key Features

- Integrates a Wikipedia search tool.
- Uses Groq with GPT-OSS-20B.
- Uses `bind_tools()` to connect the model with tools.
- Uses LangGraph's `ToolNode` to execute tool calls.
- Uses `tools_condition` for conditional routing.
- Sends retrieved information back to the LLM to generate a response.
- Handles general greetings without requiring a Wikipedia search.

### Workflow

`User Message → Groq LLM → Tool Decision → Wikipedia Tool → LLM Response`

If a tool is not required, the model can respond directly.

## Installation

Install the required packages:

```bash
pip install langgraph langchain langchain-groq langchain-community wikipedia openpyxl pydantic
```

## Groq API Setup

1. Create a Groq API key.
2. Open the notebook in VS Code.
3. Run the notebook cells in order.
4. Enter your API key when prompted.

The API key is entered securely using Python's `getpass()` function. Do not hardcode or upload API keys to GitHub.

## How to Run

1. Clone or download this repository.
2. Open the `DAY-6` folder in VS Code.
3. Open `Day_6_Campus_Corner_LangGraph.ipynb`.
4. Install the required dependencies.
5. Enter your Groq API key.
6. Run all cells from top to bottom.
7. Test the intent-routing chatbot and Wikipedia tool-calling chatbot.

## Important Notes

- This project uses Groq only; Gemini is not used.
- The notebook is designed for VS Code and Jupyter Notebook on Windows.
- Product prices and shop hours are sample data.
- The order workbook is created locally.
- Do not upload the Excel workbook if it contains customer information.
- The intent-routing demonstration processes each `invoke()` request separately. Persistent multi-turn order conversations require an additional memory or checkpointer implementation.
- Wikipedia responses depend on the availability and results of the Wikipedia service.

## Learning Outcomes

Through this project, I learned:

- How to build workflows using LangGraph.
- How to classify user intent using an LLM.
- How conditional edges route requests between graph nodes.
- How to create agents with tools using LangChain.
- How to connect an LLM with external tools.
- How `ToolNode` and `tools_condition` work.
- How to store structured order information in Excel.
- How to implement explicit confirmation before saving an order.

---