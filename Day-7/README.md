# Campus Corner – Conversational Stationery Ordering Assistant

## Overview

An interactive command-line ordering assistant powered by **LangGraph**, **LangChain**, and **Groq (`GPT-OSS-20B`)**. The system interprets free-form customer requests, validates order details, computes itemized totals, pauses for explicit human approval, and logs confirmed pickups into an Excel spreadsheet.

---

## Architecture & Workflow

```text
Customer Message
       │
       ▼
[1. Extract & Validate] ──► Missing fields? ──► Prompt customer for details
       │ (All fields present)
       ▼
[2. Calculate Totals & Draft Summary]
       │
       ▼
[3. Human-in-the-Loop Confirmation]
       ├── Approved ──► Append row to Excel workbook
       └── Declined ──► Discard order without saving