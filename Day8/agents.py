from uuid import uuid4
import re
from tools import *
from intent import understand_intent
def mark(state,name):
    done=list(state.get("done",[]))
    if name not in done: done.append(name)
    return done

def sales_agent(state):
    msg = state.get("message", "").strip()
    low = msg.lower()

    # 1. Handle simple greetings.
    greetings = {
        "hello", "hi", "hey", "good morning",
        "good afternoon", "good evening", "namaste"
    }

    if low.strip("!.,? ") in greetings:
        return {
            "reply": "Hello! Welcome to Sree Foam Agencies. 😊\n"
                     "How can I help you today? You can ask about "
                     "mattresses, pillows, foam sheets, prices or orders.",
            "product_details": [],
            "done": mark(state, "sales")
        }

    # 2. Identify the requested product category.
    category = (
        "mattress" if "mattress" in low
        else "pillow" if "pillow" in low
        else "foam sheet" if "foam sheet" in low
        or "foam sheets" in low
        else "foam" if "foam" in low
        else None
    )

    # 3. Extract budget, if provided.
    m = re.search(r"(?:under|below|within)\s*₹?\s*([\d,]+)", low)
    budget = float(m.group(1).replace(",", "")) if m else None

    # 4. Find matching products.
    recs = recommend_product(category, budget)

    # 5. Detect whether the customer wants to place an order.
    order_request = any(phrase in low for phrase in [
        "make an order",
        "place an order",
        "place order",
        "order for",
        "i want to order",
        "i would like to order",
        "i'd like to order",
        "i want to buy",
        "confirm order",
        "book this",
        "purchase"
    ])

    # Also recognize a direct "buy" request.
    if re.search(r"\bbuy\b", low):
        order_request = True

    result = {
        "reply": "",
        "product_details": recs,
        "done": mark(state, "sales")
    }

    # 6. Prepare an order if requested.
    if order_request:
        all_available = recommend_product()

        # First try an explicit product ID.
        pm = re.search(r"\b(P-\d{3})\b", msg, re.I)
        product = None

        if pm:
            product = next(
                (p for p in all_available
                 if p["product_id"] == pm.group(1).upper()),
                None
            )
        elif recs:
            # If only one matching product exists, select it.
            if len(recs) == 1:
                product = recs[0]

        if not category and not pm:
            result["reply"] = (
                "Which product would you like to order: "
                "mattress, pillow or foam sheet?"
            )
            return result

        if not product:
            result["reply"] = (
                "I couldn't identify an available matching product. "
                "Please check the product name or product ID."
            )
            return result

        # Recognize numeric and written quantities.
        quantity_words = {
            "one": 1, "two": 2, "three": 3,
            "four": 4, "five": 5
        }

        qty_match = re.search(
            r"\b(\d+|one|two|three|four|five)\s*"
            r"(?:pieces?|units?|qty)?\b",
            low
        )

        qty = (
            quantity_words.get(qty_match.group(1), 1)
            if qty_match and not qty_match.group(1).isdigit()
            else int(qty_match.group(1))
            if qty_match else 1
        )

        if qty < 1:
            result["reply"] = "Please enter a valid quantity."
            return result

        if qty > int(product["available_quantity"]):
            result["reply"] = (
                f"Sorry, only {product['available_quantity']} "
                f"units of {product['product_name']} are available."
            )
            return result

        customer = state.get("customer_details", {})

        result["order"] = {
            "order_id": "ORD-" + uuid4().hex[:8].upper(),
            "customer_name": customer.get(
                "name", "Customer name required"
            ),
            "customer_phone": customer.get("phone", ""),
            "items": [{
                "product_id": product["product_id"],
                "product_name": product["product_name"],
                "quantity": qty,
                "unit_price": float(product["price"]),
                "specifications": {
                    "size": product.get("size"),
                    "thickness": product.get("thickness")
                }
            }],
            "customer_requirements": msg,
            "total_amount": round(
                qty * float(product["price"]), 2
            ),
            "status": "PENDING_APPROVAL"
        }

        result["reply"] = (
            f"Order draft prepared!\n"
            f"Product: {product['product_name']}\n"
            f"Product ID: {product['product_id']}\n"
            f"Quantity: {qty}\n"
            f"Unit price: ₹{float(product['price']):,.2f}\n"
            f"Total: ₹{qty * float(product['price']):,.2f}\n"
            f"Owner approval is required before processing."
        )

        return result

    # 7. Handle ordinary product enquiries.
    if recs:
        result["reply"] = (
            "Available matching options:\n"
            + "\n".join(
                f"- {x['product_name']} ({x['product_id']}): "
                f"₹{float(x['price']):,.2f}; "
                f"stock {x['available_quantity']}"
                for x in recs
            )
        )
    else:
        result["reply"] = (
            "I couldn't find matching products. "
            "Please try another product type or budget."
        )

    return result


def operations_agent(state):
    order = dict(state.get("order") or {})

    # Read-only operational requests.
    if not order:
        msg = state.get("message", "").lower()
        analysis = state.get("intent_data") or {}

        intent = analysis.get(
            "intent",
            state.get("intent", "")
        )

        category = str(
            analysis.get("product_category", "")
        ).lower().strip()

        # Normalize plural category names.
        if category.endswith("s") and len(category) > 3:
            category = category[:-1]

        # 1. Low-stock report.
        if any(word in msg for word in [
            "low stock", "running low", "reorder"
        ]):
            rows = get_low_stock()

            result = {"low_stock": rows}

            if rows:
                reply = (
                    "Products requiring stock attention:\n"
                    + "\n".join(
                        f"- {x['product_name']}: "
                        f"{x['available_quantity']} remaining "
                        f"(reorder level: {x['reorder_level']})"
                        for x in rows
                    )
                )
            else:
                reply = "No products are currently below their reorder levels."

        # 2. Specific product inventory query.
        elif intent == "inventory_query" and category:
            rows = check_stock()

            matching = [
                x for x in rows
                if category in (
                    str(x.get("product_name", "")).lower()
                    + " " +
                    str(x.get("product_id", "")).lower()
                ).split()
                or category in str(
                    next(
                        (
                            p.get("category", "")
                            for p in get_products()
                            if p["product_id"] == x["product_id"]
                        ),
                        ""
                    )
                ).lower()
            ]

            result = {"inventory": matching}

            if matching:
                reply = (
                    "Current stock information:\n"
                    + "\n".join(
                        f"- {x['product_name']}: "
                        f"{x['available_quantity']} units remaining"
                        for x in matching
                    )
                )
            else:
                reply = (
                    f"I couldn't find an inventory record "
                    f"for {category}."
                )

        # 3. Complete inventory report.
        elif intent == "inventory_query":
            rows = check_stock()

            result = {"inventory": rows}

            reply = (
                "Current inventory:\n"
                + "\n".join(
                    f"- {x['product_name']}: "
                    f"{x['available_quantity']} units"
                    for x in rows
                )
            ) if rows else "No inventory records found."

        # 4. Sales report.
        elif intent == "sales_report":
            result = get_sales_report()

            reply = (
                f"Approved orders: {result['approved_orders']}\n"
                f"Recorded revenue: ₹"
                f"{result['recorded_revenue_inr']:,.2f}"
            )

        # 5. Other operational intents are not implemented yet.
        else:
            result = {}
            reply = (
                "This operational request is not supported yet."
            )

        return {
            "operations_result": result,
            "reply": reply,
            "done": mark(state, "operations")
        }

    # Transactional operations require owner approval.
    if state.get("approved") is not True:
        raise PermissionError(
            "Operations blocked: owner approval required"
        )

    order["status"] = "APPROVED"

    # 1. Deduct inventory.
    stock = update_inventory(order)

    # 2. Save the order.
    saved = save_order(order)

    # 3. Generate invoice.
    invoice = generate_invoice(order)

    return {
        "order": order,
        "operations_result": {"saved": saved},
        "inventory_status": stock,
        "invoice": invoice,
        "reply": (
            f"Order processed. "
            f"Invoice {invoice['invoice_id']} generated."
        ),
        "done": mark(state, "operations")
    }

def marketing_agent(state):
    names=", ".join(x["product_name"] for x in get_products()[:5]) or "mattresses, pillows and foam sheets"
    draft=("SREE FOAM AGENCIES\nComfort for every home!\nExplore our "+names+
      ". Contact the store for verified prices and availability.\nKandakam Road, Mangalavaripeta, Rajahmundry.\n"+
      "DRAFT ONLY — owner review required before publication.\nBrief: "+state.get("message",""))
    return {"marketing_post":draft,"reply":draft,"done":mark(state,"marketing")}

def owner_approval(state):
    from langgraph.types import interrupt

    if not state.get("order"):
        return {
            "approved": False,
            "approval_decision": "NOT_REQUIRED"
        }

    decision = interrupt({
        "type": "owner_approval",
        "message": "Owner approval is required.",
        "order": state["order"]
    })

    approved = (
        decision.get("approved", False)
        if isinstance(decision, dict) else False
    )

    return {
        "approved": approved,
        "approval_decision": "APPROVED" if approved else "REJECTED",
        "rejection_reason": (
            decision.get("rejection_reason", "")
            if isinstance(decision, dict) and not approved
            else ""
        )
    }


def supervisor_code_route(state):
    done = set(state.get("done", []))

    # Continue an existing order workflow first.
    if state.get("order") and state.get("approved") is True:
        if "operations" not in done:
            return "operations", "Approved order awaits processing."
        return "FINISH", "Order processing is complete."

    if state.get("order") and state.get("approved") is False:
        return "FINISH", "Order rejected; stop without processing."

    if state.get("order") and state.get("approved") is None:
        return "approval", "Order requires owner approval."

    # Understand the request using Groq.
    try:
        analysis = understand_intent(
            state.get("message", ""),
            conversation_history=state.get("conversation_history", [])
        )

        # Save intent information into the graph state.
        state["intent"] = analysis["intent"]
        state["intent_data"] = analysis

        # Ask for clarification when necessary.
        if analysis.get("needs_clarification"):
            state["clarification_pending"] = True
            state["reply"] = analysis.get(
                "clarification_question",
                "Could you please provide more details?"
            )
            return "FINISH", "Clarification required."

        state["clarification_pending"] = False

        # Route based on the detected intent.
        routes = {
            "greeting": "sales",
            "product_search": "sales",
            "product_question": "sales",
            "price_inquiry": "pricing",
            "recommendation": "sales",
            "order_create": "sales",

            "order_status": "order_management",
            "order_history": "order_management",
            "invoice_request": "order_management",

            "inventory_query": "operations",
            "sales_report": "business_analytics",

            "marketing_request": "marketing",
            "customer_support": "customer_support",
            "procurement": "procurement",

            "general_question": "customer_support",
            "clarification": "FINISH",
            "unknown": "sales"
        }

        next_agent = routes.get(analysis["intent"], "sales")

        if next_agent == "FINISH":
            return "FINISH", "No specialist action required."

        if next_agent in done:
            return "FINISH", f"{next_agent} agent has completed its work."

        return next_agent, (
            f"Groq identified the intent as {analysis['intent']}."
        )

    except Exception as error:
        print("Supervisor intent error:", error)

        # Safe keyword fallback if intent analysis fails.
        msg = state.get("message", "").lower()

        marketing_request = any(w in msg for w in [
            "instagram", "whatsapp", "promotion",
            "promotional", "advertisement", "marketing"
        ])

        operations_request = any(w in msg for w in [
            "inventory", "stock", "remaining",
            "how many", "sales report", "revenue"
        ])

        if marketing_request and "marketing" not in done:
            return "marketing", "Fallback marketing route."

        if operations_request and "operations" not in done:
            return "operations", "Fallback operations route."

        if "sales" not in done:
            return "sales", "Fallback sales route."

        return "FINISH", "Fallback processing complete."


def order_management_agent(state):
    msg = state.get("message", "")
    low = msg.lower()

    # Do not expose customer orders without verification.
    if not (
        state.get("customer_verified")
        or state.get("owner_authenticated")
    ):
        return {
            "reply": (
                "Order Management Agent:\n"
                "For privacy and security, order records can only "
                "be accessed after customer or owner verification. "
                "Authentication needs to be configured first."
            ),
            "done": mark(state, "order_management")
        }

    match = re.search(r"\bORD-[A-Z0-9]+\b", msg, re.I)

    if not match:
        return {
            "reply": "Please provide the order ID, for example ORD-12345678.",
            "done": mark(state, "order_management")
        }

    order_id = match.group(0).upper()
    order = get_order(order_id)

    if not order:
        reply = f"I couldn't find order {order_id}."
    else:
        invoice = get_invoice_by_order(order_id)

        reply = (
            f"Order: {order_id}\n"
            f"Status: {order.get('status', 'Unknown')}\n"
            f"Total: ₹{float(order.get('total_amount') or 0):,.2f}\n"
            f"Date: {order.get('created_at', 'Not available')}\n"
        )

        if invoice:
            reply += f"Invoice: {invoice.get('invoice_id', 'Available')}\n"
        else:
            reply += "Invoice: No invoice record found.\n"

    return {
        "operations_result": {"order_lookup": order_id},
        "reply": reply,
        "done": mark(state, "order_management")
    }


def customer_support_agent(state):
    msg = state.get("message", "")

    matches = search_faq(msg, k=3)

    if matches:
        answer = "\n".join(
            f"Q: {row.get('question', '')}\n"
            f"A: {row.get('answer', '')}"
            for row in matches
        )

        reply = (
            "Customer Support Agent:\n"
            "Here is the relevant information from our FAQ:\n\n"
            + answer
        )
    else:
        reply = (
            "Customer Support Agent:\n"
            "I couldn't find a verified answer in our FAQ database. "
            "Please contact Sree Foam Agencies for assistance."
        )

    return {
        "reply": reply,
        "done": mark(state, "customer_support")
    }


def business_analytics_agent(state):
    # Sales and revenue reports are owner-only.
    if not state.get("owner_authenticated"):
        return {
            "reply": (
                "Business Analytics Agent:\n"
                "Owner authentication is required to access "
                "business sales and revenue reports."
            ),
            "done": mark(state, "business_analytics")
        }

    report = get_sales_report()

    reply = (
        "BUSINESS ANALYTICS REPORT\n"
        "-------------------------\n"
        f"Approved orders: {report['approved_orders']}\n"
        f"Recorded revenue: ₹{report['recorded_revenue_inr']:,.2f}\n"
    )

    return {
        "operations_result": {"analytics": report},
        "reply": reply,
        "done": mark(state, "business_analytics")
    }


def procurement_agent(state):
    low_stock = get_low_stock()

    if not low_stock:
        return {
            "reply": "Procurement Agent: No products currently require replenishment.",
            "done": mark(state, "procurement")
        }

    items = []

    for product in low_stock:
        current = int(product.get("available_quantity", 0))
        reorder = int(
            product.get("reorder_level") or LOW_STOCK_THRESHOLD
        )

        suggested = max(reorder * 2 - current, 1)

        items.append({
            "product_id": product["product_id"],
            "product_name": product["product_name"],
            "current_stock": current,
            "reorder_level": reorder,
            "suggested_quantity": suggested
        })

    request = create_purchase_request(items)

    reply = (
        "PROCUREMENT AGENT\n"
        "-----------------\n"
        "Low-stock products identified:\n"
        + "\n".join(
            f"- {x['product_name']}: "
            f"{x['current_stock']} remaining; "
            f"suggested reorder: {x['suggested_quantity']}"
            for x in items
        )
        + f"\n\nPurchase request: {request['request_id']}"
        + "\nStatus: DRAFT — owner approval required."
    )

    return {
        "operations_result": {"purchase_request": request},
        "reply": reply,
        "done": mark(state, "procurement")
    }


def pricing_agent(state):
    msg = state.get("message", "")
    low = msg.lower()

    products = get_products()

    # Identify a product from the verified catalogue.
    matches = [
        p for p in products
        if p.get("product_name", "").lower() in low
    ]

    if not matches:
        category = (
            "mattress" if "mattress" in low
            else "pillow" if "pillow" in low
            else "foam sheet" if "foam sheet" in low
            else None
        )

        if category:
            matches = [
                p for p in products
                if category in p.get("category", "").lower()
            ]

    if not matches:
        return {
            "reply": (
                "Pricing Agent: Please specify the product name "
                "or product ID so I can provide its verified price."
            ),
            "done": mark(state, "pricing")
        }

    product = matches[0]

    price = get_price(product["product_id"])

    if price is None:
        reply = "No verified catalogue price is available for this product."
    else:
        quantity_match = re.search(r"\b(\d+)\b", low)
        quantity = int(quantity_match.group(1)) if quantity_match else 1

        if quantity < 1:
            quantity = 1

        quote = calculate_quote([{
            "product_id": product["product_id"],
            "product_name": product["product_name"],
            "quantity": quantity
        }])

        reply = (
            "PRICING AGENT\n"
            "-------------\n"
            f"Product: {product['product_name']}\n"
            f"Product ID: {product['product_id']}\n"
            f"Quantity: {quantity}\n"
            f"Unit price: ₹{price:,.2f}\n"
            f"Total quotation: ₹{quote['total_amount']:,.2f}\n"
            "Prices are based on the current product catalogue."
        )

    return {
        "product_quote": quote if price is not None else {},
        "reply": reply,
        "done": mark(state, "pricing")
    }