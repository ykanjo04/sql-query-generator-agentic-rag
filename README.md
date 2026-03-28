# SQL Query Generator with Agentic RAG

An AI-powered database analyst that translates natural language business questions into SQL queries and returns human-readable answers. Built with **LangChain**, **Google Gemini**, **FAISS**, and **Streamlit**.

![Demo](screenshots/demo_chat_overview.png)

---

## Overview

This project implements a **multi-agent system** using Retrieval-Augmented Generation (RAG) to interact with the **Northwind Traders** SQLite database. Users ask business questions in plain English and receive accurate, natural language answers — no SQL knowledge required.

### Key Features

- **Natural Language to SQL** — Translates plain English questions into executable SQL queries
- **Agentic RAG** — Retrieves database schema and business rules from a FAISS vector store to ground the LLM's output
- **Multi-Agent Architecture** — Two specialized agents collaborate to generate and execute queries
- **Conversation Memory** — Maintains chat context across multiple questions
- **Interactive Chat UI** — Clean Streamlit interface for real-time interaction

---

## Architecture

The system uses two agents working in tandem:

```
User Question
     │
     ▼
┌─────────────────────────┐
│   SQL Analyst Agent      │  (Agent 1 - ReAct Agent)
│   • Receives question    │
│   • Delegates to tool    │
│   • Formats final answer │
│   • Maintains memory     │
└────────┬────────────────┘
         │
         ▼
┌─────────────────────────┐     ┌──────────────────┐
│   SQL Generator Chain    │◄────│  FAISS Vector     │
│   (Agent 2 - RAG Chain)  │     │  Store (RAG)      │
│   • Retrieves schema     │     │  • Table schemas   │
│   • Generates SQL query  │     │  • Business rules  │
└────────┬────────────────┘     └──────────────────┘
         │
         ▼
┌─────────────────────────┐
│   Northwind SQLite DB    │
│   • Executes SQL query   │
│   • Returns raw results  │
└─────────────────────────┘
         │
         ▼
   Natural Language Answer
```

### Agent 1: SQL Analyst Agent
A **ReAct agent** with conversation memory that serves as the main interface. It receives the user's question, invokes the SQL generator tool, and formats the database results into a clear, human-readable response.

### Agent 2: SQL Generator Chain
A **RAG-powered LangChain chain** that retrieves relevant table schemas and business rules from the FAISS vector store, then uses Google Gemini to generate an accurate SQL query grounded in the actual database structure.

---

## How RAG Improves SQL Accuracy

Without RAG, the LLM would have to *guess* the database structure, leading to frequent errors. RAG solves this by:

| Problem | How RAG Solves It |
|---------|-------------------|
| **Hallucinated table/column names** | Retrieves the actual schema so the LLM uses correct names like `Order Details` instead of guessing `Sales` |
| **Incorrect SQL logic** | Embeds business rules (e.g., "revenue = Quantity × UnitPrice") that guide the LLM to write mathematically correct queries |
| **Missing JOIN conditions** | Schema context shows table relationships, ensuring proper JOINs between `Orders` and `Order Details` |

---

## Demo

<details>
<summary>Click to see more demo screenshots</summary>

![Supplier and Revenue Queries](screenshots/demo_revenue_and_employees.png)

![Customer and Product Analysis](screenshots/demo_customers_and_products.png)

![Product Details and Supplier Lookup](screenshots/demo_product_details.png)

</details>

### Sample Interactions

| Question | Answer |
|----------|--------|
| *"Which customers ordered the most in 2024?"* | QUICK-Stop placed the most orders (27), followed by Bottom-Dollar Markets (25) and Vins et alcools Chevalier (24). |
| *"What are the top 3 selling product categories in France?"* | Confections (311,726 units), Beverages (290,299 units), and Seafood (289,143 units). |
| *"How many suppliers are based in the UK?"* | There are 2 suppliers based in the UK. |
| *"What is the total revenue from all orders?"* | The total revenue from all orders is $448,386,633.17. |
| *"Which supplier provides the product named Chai?"* | Exotic Liquids supplies the product "Chai". |

---

## Tech Stack

| Technology | Purpose |
|------------|---------|
| **LangChain** | Agent orchestration, chains, and tool management |
| **Google Gemini 1.5 Pro** | LLM for SQL generation and natural language responses |
| **FAISS** | Vector store for RAG — stores schema and business rules |
| **SQLite** | Northwind Traders database |
| **Streamlit** | Interactive chat-based web UI |
| **Python** | Core programming language |

---

## Getting Started

### Prerequisites

- Python 3.10+
- A [Google AI Studio](https://aistudio.google.com/apikey) API key (for Gemini)

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/YOUR_USERNAME/sql-query-generator-agentic-rag.git
   cd sql-query-generator-agentic-rag
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up your API key**

   Create a `.env` file in the project root:
   ```
   GOOGLE_API_KEY=your_google_api_key_here
   ```

4. **Run the application**
   ```bash
   streamlit run app.py
   ```

   The app will open in your browser at `http://localhost:8501`.

---

## Project Structure

```
├── app.py                 # Streamlit chat UI
├── sql_agent_logic.py     # Core agent logic, RAG setup, and chains
├── northwind.sqlite       # Northwind Traders SQLite database
├── requirements.txt       # Python dependencies
├── .gitignore             # Git ignore rules
├── .env                   # API key (not tracked by git)
├── screenshots/           # Demo screenshots
│   ├── demo_chat_overview.png
│   ├── demo_supplier_query.png
│   ├── demo_revenue_and_employees.png
│   ├── demo_customers_and_products.png
│   └── demo_product_details.png
└── README.md
```

---

## License

This project is for educational and portfolio purposes.
