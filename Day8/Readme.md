# Sree Foam Agencies — Agentic AI (Day 8)

## Intelligent Supervisor and Multi-Agent Routing

Day 8 upgrades the Sree Foam Agencies Agentic AI system by introducing an **Intelligent Supervisor** using LangGraph.

Instead of relying only on predefined routing, the supervisor analyses user requests, identifies their intent and directs them to the appropriate specialist agent.

## Major Improvements

- Intelligent request understanding.
- LLM-based intent classification.
- Rule-based fallback for intent detection.
- Supervisor-based agent routing.
- Stateful workflow orchestration.
- Conversation context support.
- Human-in-the-loop order approval.
- Rejection handling.
- Prevention of unnecessary repeated agent execution.

## Agent Architecture

| Agent / Component | Responsibility |
|---|---|
| Intelligent Supervisor | Analyses requests and selects the appropriate agent |
| Sales Agent | Handles product enquiries and order preparation |
| Operations Agent | Handles inventory and approved order processing |
| Marketing Agent | Generates marketing content drafts |
| Owner Approval | Requests owner approval for customer orders |
| Rejected Response | Handles rejected orders |
| Finish Node | Ends the workflow |

## Supported Intent Categories

The intent analyser supports:

- Greeting
- Product search
- Product questions
- Price inquiry
- Product recommendation
- Order creation
- Order status
- Order history
- Invoice request
- Inventory query
- Sales report
- Marketing request
- Customer support
- Procurement
- General questions
- Clarification
- Unknown requests

## Intelligent Workflow

```text
             User Request
                  |
                  v
        Intelligent Supervisor
                  |
                  v
           Intent Analysis
                  |
                  v
          Agent Selection
                  |
       +----------+----------+
       |          |          |
       v          v          v
     Sales    Operations  Marketing
       |          |          |
       +----------+----------+
                  |
                  v
          Supervisor Again
                  |
                  v
                Finish
```

### Customer Order Approval Workflow

```text
       Customer Order
              |
              v
        Owner Approval
              |
         +----+----+
         |         |
      Approved  Rejected
         |         |
         v         v
    Operations  Rejection
         |       Response
         v
    Update Inventory
         |
         v
      Save Order
         |
         v
   Generate Invoice
```

## Technology Stack

- Python 3.13
- LangGraph
- LangChain
- Groq LLM
- Pydantic
- CSV-based business data storage
- SQLite checkpointing
- ChromaDB FAQ knowledge base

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

Choose the Day 8 workflow if the application displays a workflow selection.

## Testing

Run the test suite:

```bash
python3 -m pytest -v
```

The previously recorded test baseline was **7 passing tests**. Run the suite on your current version to verify its status.

## Security and Limitations

- LLM intent classification does not authenticate users.
- Owner-only reports and private customer records require real authentication and authorization.
- Customer orders must pass through the owner approval workflow.
- CSV storage is intended for the prototype; production use should include transactional database safeguards.
- Marketing content is generated as a draft and is not automatically published.
- LLM responses must be validated before being used in business operations.

## Project Milestone

**Day 8: Intelligent supervisor-based multi-agent orchestration with human-in-the-loop approval.**
