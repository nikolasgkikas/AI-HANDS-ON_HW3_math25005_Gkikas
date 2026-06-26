# Homework 3 - Agentic AI: Multi-Tool Multi-Agent System
**Φοιτητής:** Γκίκας Νικόλαος  
**ΑΜ:** math25005  
**Μάθημα:** AI Hands On - ΣΕΜΦΕ, ΕΜΠ

---

## 1. System Overview

This project implements a fully-routed multi-agent system using LangGraph. The system routes user messages to specialized agents based on intent classification.

![Graph](results/graph.png)

### Agents:
| Agent | Description |
|-------|-------------|
| **Weather** | Answers weather and climate questions |
| **Search** | Retrieves real-time web information using Tavily |
| **RAG** | Answers questions from the internal e-commerce knowledge base |
| **SQL** | Translates natural language to SQL and queries the database |
| **General** | Handles all other questions using the LLM directly |

### Flow:
1. User message arrives
2. Conversation history loaded from SQLite
3. Intent Router classifies the message
4. Message routed to appropriate agent
5. Agent generates response
6. Response saved to SQLite memory database

---

## 2. Setup Instructions

### Install dependencies
```bash
pip install -r requirements.txt
```

### Set API keys
Copy `.env.example` to `.env` and fill in your keys:
```bash
cp .env.example .env
```

Then edit `.env`:
```
GROQ_API_KEY=your_groq_api_key_here
TAVILY_API_KEY=your_tavily_api_key_here
```

### Build the ChromaDB index (first time only)
```bash
python -c "from src.tools.rag_tool import build_vector_store; build_vector_store()"
```

### Initialize the SQLite database
```bash
python data/create_database.py
```

---

## 3. How to Run

```bash
python main.py
```

When prompted, press Enter for a new conversation or provide an existing `conversation_id` to resume:
```
Enter conversation_id (or press Enter for new): 
```

Type `quit` to exit, `new` to start a new conversation.

---

## 4. Knowledge Base

**Domain:** E-commerce

| Document | Content |
|----------|---------|
| `doc1_ecommerce_overview.txt` | E-commerce models, metrics, payment methods, security |
| `doc2_product_returns.txt` | Return policies, statistics, reasons, reverse logistics |
| `doc3_customer_behavior.txt` | Customer segmentation, RFM, loyalty programs, CLV |
| `doc4_pricing_strategy.txt` | Pricing strategies, discount impact on returns |
| `doc5_ml_in_ecommerce.txt` | ML applications, return prediction, feature engineering |
| `doc6_ecommerce_trends.pdf` | E-commerce trends, mobile commerce, AR, future outlook |

Example RAG queries:
- "What are the most common reasons for product returns?"
- "How does discount percentage affect return rates?"
- "What is customer lifetime value?"

---

## 5. Database

**Domain:** E-commerce transactions

**Schema:**
- `customers` (50 rows): customer_id, name, email, age, region, is_member, join_date
- `products` (15 rows): product_id, name, category, price, stock_quantity
- `orders` (100 rows): order_id, customer_id, order_date, total_amount, discount_pct, status, returned
- `order_items` (198 rows): item_id, order_id, product_id, quantity, unit_price

**Example Query 1:**
```sql
SELECT COUNT(*) as total_customers FROM customers WHERE region = 'North';
```
Result: 14 customers from the North region.

**Example Query 2:**
```sql
SELECT category, AVG(price) as avg_price FROM products GROUP BY category;
```
Result: Average price by product category (Electronics, Clothing, Books).

---

## 6. Router Test Cases

| Input Message | Expected Route | Actual Route |
|---------------|---------------|--------------|
| "What is the weather in Athens tomorrow?" | weather | weather |
| "What are the latest AI developments?" | search | search |
| "Who won the Nobel Prize this year?" | search | search |
| "What are common reasons for product returns?" | rag | rag |
| "How does discount affect return rates?" | rag | rag |
| "What is customer lifetime value?" | rag | rag |
| "How many customers are from the North region?" | sql | sql |
| "What were total sales last month?" | sql | sql |
| "Which product has the highest price?" | sql | sql |
| "Explain what LangGraph is." | general | general |
| "What is machine learning?" | general | general |
| "Write me a Python function." | general | general |