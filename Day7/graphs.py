from langgraph.graph import StateGraph,START,END
from langgraph.checkpoint.sqlite import SqliteSaver
from models import TeamState
from agents import (
    sales_agent,
    operations_agent,
    marketing_agent,
    owner_approval,
    supervisor_code_route,
    order_management_agent,
    customer_support_agent,
    business_analytics_agent,
    procurement_agent,
    pricing_agent
)
def rejected_response(state):
    order = state.get("order", {})
    customer = order.get("customer_name", "Customer")
    reason = state.get("rejection_reason") or (
        "We are unable to fulfil this order at the moment."
    )

    return {
        "reply": (
            f"Hello {customer},\n\n"
            "Thank you for choosing Sree Foam Agencies.\n\n"
            "We are sorry, but we could not accept your order "
            "at this time.\n\n"
            f"Reason: {reason}\n\n"
            "We apologize for the inconvenience and appreciate "
            "your understanding.\n\n"
            "Thank you!"
        )
    }
def build_day7_graph(checkpointer):
    g=StateGraph(TeamState)
    g.add_node("sales",sales_agent); g.add_node("owner_approval",owner_approval)
    g.add_node("operations",operations_agent)
    g.add_node("rejected", rejected_response)
    g.add_node("finish",lambda s:{})
    g.add_edge(START,"sales")
    g.add_conditional_edges("sales",lambda s:"owner_approval" if s.get("order") else "finish",
      {"owner_approval":"owner_approval","finish":"finish"})
    g.add_conditional_edges("owner_approval",lambda s:"operations" if s.get("approved") is True else "rejected",
      {"operations":"operations","rejected":"rejected"})
    g.add_edge("operations","finish"); g.add_edge("rejected","finish"); g.add_edge("finish",END)
    return g.compile(checkpointer=checkpointer)

def supervisor(state):
    nxt, reason = supervisor_code_route(state)

    updates = {
        "next": nxt,
        "reason": reason
    }

    # Preserve the LLM's analysis in LangGraph state.
    for key in [
        "intent",
        "intent_data",
        "clarification_pending",
        "reply"
    ]:
        if key in state:
            updates[key] = state[key]

    return updates

def build_day8_graph(checkpointer):
    g = StateGraph(TeamState)

    # Existing agents
    g.add_node("supervisor", supervisor)
    g.add_node("sales", sales_agent)
    g.add_node("operations", operations_agent)
    g.add_node("marketing", marketing_agent)

    # New specialist agents
    g.add_node("order_management", order_management_agent)
    g.add_node("customer_support", customer_support_agent)
    g.add_node("business_analytics", business_analytics_agent)
    g.add_node("procurement", procurement_agent)
    g.add_node("pricing", pricing_agent)

    # Existing approval and finish nodes
    g.add_node("owner_approval", owner_approval)
    g.add_node("rejected", rejected_response)
    g.add_node("finish", lambda s: {})

    g.add_edge(START, "supervisor")

    def route(state):
        return (
            "owner_approval"
            if state.get("next") == "approval"
            else state.get("next", "FINISH")
        )

    destinations = {
        "sales": "sales",
        "operations": "operations",
        "marketing": "marketing",
        "order_management": "order_management",
        "customer_support": "customer_support",
        "business_analytics": "business_analytics",
        "procurement": "procurement",
        "pricing": "pricing",
        "owner_approval": "owner_approval",
        "FINISH": "finish"
    }

    g.add_conditional_edges(
        "supervisor",
        route,
        destinations
    )

    # Specialist agents return to the supervisor.
    specialist_agents = [
        "sales",
        "operations",
        "marketing",
        "order_management",
        "customer_support",
        "business_analytics",
        "procurement",
        "pricing"
    ]

    for agent in specialist_agents:
        g.add_edge(agent, "supervisor")

    # Preserve the existing owner approval workflow.
    g.add_conditional_edges(
        "owner_approval",
        lambda s: (
            "operations"
            if s.get("approved") is True
            else "rejected"
        ),
        {
            "operations": "operations",
            "rejected": "rejected"
        }
    )

    g.add_edge("rejected", "supervisor")
    g.add_edge("finish", END)

    return g.compile(checkpointer=checkpointer)
def open_checkpointer(path):
    import sqlite3
    from pathlib import Path
    Path(path).parent.mkdir(parents=True,exist_ok=True)
    conn=sqlite3.connect(path,check_same_thread=False)
    saver=SqliteSaver(conn); saver.setup()
    return conn,saver
