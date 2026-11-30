# =====================================================
# SWEET CRUMBS HOME BAKERY
# DAY 6: INTENT CLASSIFICATION & CONDITIONAL ROUTING
# =====================================================

# Install dependencies separately:
# pip install langgraph langchain pydantic typing_extensions

# =====================================================
# CELL 1: IMPORTS AND STATE
# =====================================================

from typing import Literal
from typing_extensions import TypedDict
from pydantic import BaseModel, Field

from langgraph.graph import StateGraph, START, END
from langchain.agents import create_agent


# Define Bakery State
class BakeryState(TypedDict):
    message: str
    intent: str
    reply: str


# Define Intent Classification
class Intent(BaseModel):

    intent: Literal["order", "faq", "other"] = Field(
        description=(
            "order = wants to buy or book cakes; "
            "faq = asks about prices, timings or policies; "
            "other = greetings or anything unrelated to the bakery"
        )
    )


# Create Structured Output Classifier
classifier = llm.with_structured_output(Intent)


# =====================================================
# CELL 2: TWO FOCUSED AGENTS
# =====================================================

# FAQ Agent Prompt
FAQ_PROMPT = """
You answer questions for Sweet Crumbs Home Bakery.

Use get_price for prices,
is_open for timings and
search_faq for policies.

Never guess.

If the answer isn't found,
say "I'll check with the owner."

Keep responses under 50 words.
"""


# Order Agent Prompt
ORDER_PROMPT = """
You take cake orders for Sweet Crumbs Home Bakery.

Use get_price for totals.

Before log_order, make sure you have:
1. Customer name
2. Cake item
3. Quantity
4. Pickup date

Ask for anything missing.

After saving, read the order back.

Keep responses under 60 words.
"""


# Create FAQ Agent
faq_agent = create_agent(
    model=llm,
    tools=[search_faq, get_price, is_open],
    system_prompt=FAQ_PROMPT
)


# Create Order Agent
order_agent = create_agent(
    model=llm,
    tools=[get_price, log_order],
    system_prompt=ORDER_PROMPT
)


# =====================================================
# CELL 3: LANGGRAPH NODES
# =====================================================

# Node 1: Classify Customer Intent

def classify(state: BakeryState) -> dict:

    result = classifier.invoke(state["message"])

    return {
        "intent": result.intent
    }


# Helper Function: Ask Agent

def ask_agent(agent, message: str) -> str:

    result = agent.invoke(
        {
            "messages": [
                {
                    "role": "user",
                    "content": message
                }
            ]
        }
    )

    return result["messages"][-1].content


# Node 2: FAQ Response

def answer_faq(state: BakeryState) -> dict:

    response = ask_agent(
        faq_agent,
        state["message"]
    )

    return {
        "reply": response
    }


# Node 3: Order Processing

def take_order(state: BakeryState) -> dict:

    response = ask_agent(
        order_agent,
        state["message"]
    )

    return {
        "reply": response
    }


# Node 4: Other Messages

def other(state: BakeryState) -> dict:

    return {
        "reply": (
            "Hello from Sweet Crumbs! "
            "I can help with cakes, prices, "
            "orders and our policies."
        )
    }


# =====================================================
# CELL 4: CONDITIONAL ROUTING
# =====================================================

def route(state: BakeryState) -> str:

    return state["intent"]


# Create State Graph
builder = StateGraph(BakeryState)


# Add Nodes
builder.add_node("classify", classify)
builder.add_node("faq", answer_faq)
builder.add_node("order", take_order)
builder.add_node("other", other)


# Add Starting Edge
builder.add_edge(START, "classify")


# Add Conditional Edges
builder.add_conditional_edges(
    "classify",
    route,
    {
        "order": "order",
        "faq": "faq",
        "other": "other"
    }
)


# Connect Nodes to END
builder.add_edge("faq", END)
builder.add_edge("order", END)
builder.add_edge("other", END)


# Compile Graph
graph = builder.compile()


# =====================================================
# CELL 5: VISUALIZE THE GRAPH
# =====================================================

from IPython.display import Image, display

try:
    display(
        Image(
            graph.get_graph().draw_mermaid_png()
        )
    )

except Exception as e:
    print("Graph visualization unavailable:", e)


# =====================================================
# CELL 6: RUN AND WATCH
# =====================================================

tests = [
    "Do you deliver to my area?",

    "I'm Ravi, book 2 eggless plum cakes for 24 Dec",

    "Good morning!",

    "Is the plum cake nut-free?"
]


# Run Each Customer Message
for msg in tests:

    print("\nCustomer:", msg)

    for step in graph.stream(
        {"message": msg},
        stream_mode="updates"
    ):

        print("  ", step)


# =====================================================
# CELL 7: INTERACTIVE CHAT
# =====================================================

def chat(message: str):

    print("\nCustomer:", message)

    final_state = graph.invoke(
        {"message": message}
    )

    print("Bot:", final_state["reply"])

    print("Detected Intent:", final_state["intent"])


# Example Interactive Tests

chat("Hi, good morning!")

chat("Do you deliver cakes?")

chat("I want to book 2 chocolate cakes for tomorrow.")
