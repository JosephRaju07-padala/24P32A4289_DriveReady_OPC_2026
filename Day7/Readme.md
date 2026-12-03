# Sree Foam Agencies — Agentic AI (Day 7)

## Approval-Based Multi-Agent AI Workflow

Day 7 focuses on building a multi-agent AI assistant for **Sree Foam Agencies / Sree Ram Mattress and Foam** using Python and LangGraph.

The system coordinates business operations through specialized AI agents while maintaining human approval before processing customer orders.

## Key Features

- Product search and catalogue lookup.
- Product price retrieval.
- Automatic quotation calculation.
- Inventory availability checking.
- Customer order preparation.
- Owner approval before order confirmation.
- Inventory deduction after approval.
- Order storage and invoice generation.
- Marketing content draft generation.

## Agent Architecture

| Agent | Responsibility |
|---|---|
| Sales Agent | Handles product enquiries and prepares customer orders |
| Operations Agent | Handles inventory and approved order processing |
| Marketing Agent | Generates marketing content drafts |
| Owner Approval | Requests human approval before order processing |
| Rejected Response | Handles rejected orders |

## Workflow

1. Customer submits a request.
2. Sales Agent processes the request.
3. Product and inventory information is retrieved.
4. An order is prepared.
5. Owner receives the order for approval.
6. If approved, Operations Agent processes the order.
7. Inventory is updated.
8. Order is saved and invoice is generated.
9. If rejected, the order workflow stops.

## Technology Stack

- Python 3.13
- LangGraph
- LangChain
- Groq LLM
- Pydantic
- CSV-based data storage
- SQLite checkpointing
- ChromaDB for FAQ knowledge-base functionality

## Project Structure

```text
sree_foam_ai/
│
├── agents.py
├── app.py
├── graphs.py
├── models.py
├── tools.py
├── storage.py
├── config.py
├── intent.py
│
├── data/
│   ├── products.csv
│   ├── inventory.csv
│   ├── orders.csv
│   ├── invoices.csv
│   └── faqs.csv
│
├── tests/
│
├── requirements.txt
└── README.md
```

## How to Run

### 1. Clone the repository

```bash
git clone <YOUR_REPOSITORY_URL>
cd sree_foam_ai
```

### 2. Create a virtual environment

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file:

```env
GROQ_API_KEY=your_groq_api_key
MODEL_NAME=openai/gpt-oss-120b
USE_LLM=true
LOW_STOCK_THRESHOLD=5
```

### 5. Run the application

```bash
python3 app.py
```

Choose the Day 7 workflow if the application displays a workflow selection.

## Testing

Run the test suite:

```bash
python3 -m pytest -v
```

## Important Notes

- Owner approval is required before completing customer orders.
- Inventory updates happen only after approval.
- Marketing content is generated as a draft and is not automatically published.
- Demo data should be replaced with verified business information before real-world use.
- Authentication and production-grade database safeguards are required before exposing sensitive business information.

## Project Milestone

**Day 7: Human-in-the-loop approval-based multi-agent workflow.**
