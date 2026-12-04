
import json
import re

from typing import Literal
from pydantic import BaseModel, Field

from config import GROQ_API_KEY, MODEL_NAME, USE_LLM


# ---------------------------------------------------------
# 1. Structured output expected from the AI
# ---------------------------------------------------------

class IntentAnalysis(BaseModel):

    intent: Literal[
        "greeting",
        "product_search",
        "product_question",
        "price_inquiry",
        "recommendation",
        "order_create",
        "order_status",
        "order_history",
        "invoice_request",
        "inventory_query",
        "sales_report",
        "marketing_request",
        "customer_support",
        "procurement",
        "general_question",
        "clarification",
        "unknown"
    ]

    audience: Literal[
        "customer",
        "owner",
        "unknown"
    ] = "unknown"

    product_category: str = ""

    product_name: str = ""

    product_id: str = ""

    quantity: int | None = None

    budget: float | None = None

    needs_clarification: bool = False

    clarification_question: str = ""

    context_reference: bool = False

    confidence: float = Field(default=0.5, ge=0, le=1)


def parse_intent_response(response):
    """Extract and validate JSON from an LLM response."""

    content = response.content

    if isinstance(content, list):
        content = "".join(
            part.get("text", "")
            if isinstance(part, dict)
            else str(part)
            for part in content
        )

    content = str(content).strip()

    # Remove Markdown code fences.
    content = re.sub(
        r"^```(?:json)?\s*|\s*```$",
        "",
        content,
        flags=re.IGNORECASE
    ).strip()

    # Locate the first JSON object.
    start = content.find("{")

    if start == -1:
        raise ValueError("No JSON object found in LLM response.")

    # Decode the JSON object, allowing surrounding text.
    data, _ = json.JSONDecoder().raw_decode(content[start:])

    # Validate all fields and allowed values.
    result = IntentAnalysis.model_validate(data)

    return result.model_dump()

# ---------------------------------------------------------
# 2. Basic fallback intent detection
# ---------------------------------------------------------

def fallback_intent(message):

    text = message.lower().strip()

    result = {
        "intent": "unknown",
        "audience": "unknown",
        "product_category": "",
        "product_name": "",
        "product_id": "",
        "quantity": None,
        "budget": None,
        "needs_clarification": False,
        "clarification_question": "",
        "context_reference": False,
        "confidence": 0.4
    }

    greetings = {
        "hi", "hello", "hey", "namaste",
        "good morning", "good afternoon",
        "good evening"
    }

    if text.strip("!.,? ") in greetings:
        result.update(
            intent="greeting",
            audience="customer",
            confidence=0.95
        )
        return result

    # Product identification
    if "mattress" in text:
        result["product_category"] = "mattress"
    elif "pillow" in text:
        result["product_category"] = "pillow"
    elif "foam sheet" in text or "foam sheets" in text:
        result["product_category"] = "foam sheet"
    elif "foam" in text:
        result["product_category"] = "foam"
        result["needs_clarification"] = True
        result["clarification_question"] = (
            "Are you looking for a foam mattress, "
            "foam sheet, or another type of foam?"
        )

    # Product ID
    match = re.search(r"\bP-\d{3}\b", message, re.I)
    if match:
        result["product_id"] = match.group().upper()

    # Quantity
    
    # Quantity: only extract when a product quantity is explicit.
    quantity_pattern = (
        r"\b(\d+|one|two|three|four|five)\s*"
        r"(?:pieces?|units?|qty|mattresses?|pillows?|sheets?)\b"
    )

    match = re.search(quantity_pattern, text)

    if match:
        quantities = {
            "one": 1,
            "two": 2,
            "three": 3,
            "four": 4,
            "five": 5
        }

        value = match.group(1)

        result["quantity"] = (
            quantities[value]
            if value in quantities
            else int(value)
        )


    # Budget
    match = re.search(
        r"(?:under|below|within|budget|around|"
        r"approximately|less than)\s*₹?\s*([\d,]+)",
        text
    )

    if match:
        result["budget"] = float(
            match.group(1).replace(",", "")
        )

    # Intent detection
    if any(x in text for x in [
        "place an order", "make an order",
        "i want to order", "i want to buy",
        "purchase", "book this"
    ]):
        result.update(
            intent="order_create",
            audience="customer"
        )

    elif any(x in text for x in [
        "show me the orders", "order history",
        "all orders", "list orders"
    ]):
        result.update(
            intent="order_history",
            audience="owner"
        )

    elif any(x in text for x in [
        "track my order", "where is my order",
        "order status", "my order status"
    ]):
        result.update(
            intent="order_status",
            audience="customer"
        )

    elif any(x in text for x in [
        "invoice", "bill", "receipt"
    ]):
        result.update(
            intent="invoice_request",
            audience="unknown"
        )

    elif any(x in text for x in [
        "low stock", "inventory", "stock report",
        "available stock", "how many are left"
    ]):
        result.update(
            intent="inventory_query",
            audience="owner"
        )

    elif any(x in text for x in [
        "sales report", "revenue", "total sales",
        "monthly sales", "sales this month"
    ]):
        result.update(
            intent="sales_report",
            audience="owner"
        )

    elif any(x in text for x in [
        "instagram", "whatsapp", "promotion",
        "marketing", "advertisement", "campaign"
    ]):
        result.update(
            intent="marketing_request",
            audience="owner"
        )

    elif any(x in text for x in [
        "supplier", "purchase request",
        "restock", "reorder products"
    ]):
        result.update(
            intent="procurement",
            audience="owner"
        )

    elif any(x in text for x in [
        "complaint", "damaged", "defective",
        "return", "refund", "problem"
    ]):
        result.update(
            intent="customer_support",
            audience="customer"
        )

    elif any(x in text for x in [
        "recommend", "suggest", "which is best",
        "suitable", "good for"
    ]):
        result.update(
            intent="recommendation",
            audience="customer"
        )

    elif any(x in text for x in [
        "price", "cost", "how much",
        "rate", "pricing"
    ]):
        result.update(
            intent="price_inquiry",
            audience="customer"
        )

    elif any(x in text for x in [
        "show me", "available products",
        "what products", "list products"
    ]):
        result.update(
            intent="product_search",
            audience="customer"
        )

    elif result["product_category"]:
        result.update(
            intent="product_question",
            audience="customer"
        )

    return result


# ---------------------------------------------------------
# 3. LLM-powered intent understanding
# ---------------------------------------------------------

def understand_intent(message, conversation_history=None,
                      force_llm=False):

    if not message or not message.strip():
        return fallback_intent("")

    use_llm = USE_LLM or force_llm

    # Use fallback classification if LLM is disabled.
    if not use_llm:
        return fallback_intent(message)

    if not GROQ_API_KEY:
        if force_llm:
            raise RuntimeError("GROQ_API_KEY is not configured.")

        return fallback_intent(message)

    from langchain_groq import ChatGroq

    llm = ChatGroq(
        model=MODEL_NAME,
        api_key=GROQ_API_KEY,
        temperature=0
    )

    history = conversation_history or []

    prompt = f"""
You are the Intent Understanding Agent for
Sree Foam Agencies, a mattress and foam business.

Your task is to understand the user's actual intention.

Do not simply match keywords.

Consider the complete conversation history when
interpreting the latest message.

CONVERSATION HISTORY:
{json.dumps(history, ensure_ascii=False)}

LATEST USER MESSAGE:
{message}

AVAILABLE INTENTS:

greeting
product_search
product_question
price_inquiry
recommendation
order_create
order_status
order_history
invoice_request
inventory_query
sales_report
marketing_request
customer_support
procurement
general_question
clarification
unknown


RULES:

1. Understand the user's actual intention using the complete
   conversation history, not individual keywords.

2. PRODUCT SEARCH:
   Requests such as:
   - Show me available mattresses.
   - What products do you sell?
   - Do you have pillows?
   - Which foam sheets are available?

   These are product_search, NOT inventory_query.

3. INVENTORY QUERY:
   Use inventory_query for business stock-management requests,
   such as:
   - How many mattresses are remaining?
   - Show low-stock products.
   - Give me an inventory report.

4. PRICE INQUIRY:
   Requests about product prices, rates and costs.

5. ORDER CREATION:
   If the user clearly wants to order a product and provides
   a recognisable product and quantity, classify it as
   order_create.

   Do not ask unnecessary questions about size, type or
   specifications unless the actual catalogue or business
   rules indicate that the information is required.

6. AMBIGUOUS PRODUCTS:
   If the user says only "foam", ask whether they mean
   a foam mattress, foam sheet or another product.

7. CONVERSATION CONTEXT:
   Understand follow-up messages such as:
   - What about the second one?
   - Is it available?
   - I want two.
   - How much does that cost?

8. Do not invent product variants, specifications,
   prices or availability.

9. Audience classification does not grant permission.
   Owner-only information must be protected by separate
   authorization checks.

10. If important information is genuinely missing,
    ask one relevant clarification question.

11. Use general_question for ordinary questions that
    do not fit another intent.

12. Return only valid JSON using the specified schema.

Use exactly these keys:

{{
  "intent": "one available intent",
  "audience": "customer, owner, or unknown",
  "product_category": "",
  "product_name": "",
  "product_id": "",
  "quantity": null,
  "budget": null,
  "needs_clarification": false,
  "clarification_question": "",
  "context_reference": false,
  "confidence": 0.0
}}
"""

    
    try:
        # First attempt
        response = llm.invoke(prompt)

        try:
            return parse_intent_response(response)

        except Exception as first_error:
            print(
                "First LLM response was invalid. Retrying:",
                str(first_error)[:200]
            )

        # Second attempt with stricter JSON instructions
        retry_prompt = prompt + """

IMPORTANT: Your previous response was not valid JSON.

Return one complete JSON object only.
Do not use Markdown.
Do not add explanations.
Do not omit any required keys.
Ensure every key and string value uses double quotes.
Ensure the JSON is syntactically valid.
"""

        retry_response = llm.invoke(retry_prompt)

        return parse_intent_response(retry_response)

    except Exception as error:

        if force_llm:
            raise RuntimeError(
                f"Intent understanding test failed: {error}"
            ) from error

        print(
            "WARNING: LLM intent understanding failed "
            "after retry. Using fallback detection:",
            str(error)[:300]
        )

        return fallback_intent(message)

