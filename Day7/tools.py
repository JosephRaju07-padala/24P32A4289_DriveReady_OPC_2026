from datetime import datetime
from uuid import uuid4
import json
from config import DATA_DIR,LOW_STOCK_THRESHOLD,CHROMA_DIR
from storage import CSVStore
def store(name): return CSVStore(DATA_DIR/name)
def get_products(): return store("products.csv").read()
def get_price(pid):
    p=next((x for x in get_products() if x["product_id"]==pid),None)
    return float(p["price"]) if p and p.get("price") else None
def check_stock(pid=None):
    products={x["product_id"]:x for x in get_products()}
    return [{**r,"product_name":products.get(r["product_id"],{}).get("product_name","Unknown")}
            for r in store("inventory.csv").read() if pid is None or r["product_id"]==pid]
def search_faq(question,k=3):
    words=set(question.lower().split()); scored=[]
    for row in store("faqs.csv").read():
        text=(row.get("question","")+" "+row.get("answer","")).lower()
        score=sum(1 for w in words if len(w)>2 and w in text)
        if score: scored.append((score,row))
    return [x[1] for x in sorted(scored,reverse=True,key=lambda x:x[0])[:k]]
def recommend_product(category=None,budget=None,keywords=""):
    stock={x["product_id"]:int(x["available_quantity"]) for x in check_stock()}; out=[]
    for x in get_products():
        if category and category.lower() not in x["category"].lower(): continue
        if budget is not None and float(x["price"] or 0)>budget: continue
        if stock.get(x["product_id"],0)<=0: continue
        if keywords and not any(w.lower() in str(x).lower() for w in keywords.split()): continue
        out.append({**x,"available_quantity":stock[x["product_id"]]})
    return out
def calculate_quote(items):
    lines=[]; total=0
    for i in items:
        price=get_price(i["product_id"])
        if price is None: raise ValueError("No verified catalogue price")
        qty=int(i["quantity"])
        if qty<1: raise ValueError("Quantity must be positive")
        line=round(price*qty,2); total+=line
        lines.append({**i,"unit_price":price,"line_total":line})
    return {"items":lines,"total_amount":round(total,2),"currency":"INR"}
def save_order(order):
    from models import CustomerOrder
    v=CustomerOrder.model_validate(order).model_dump()
    v["items"]=json.dumps([x for x in v["items"]],ensure_ascii=False)
    v["created_at"]=datetime.now().isoformat(timespec="seconds")
    saved=store("orders.csv").append_unique(v,"order_id")
    return {"saved":saved,"order_id":v["order_id"],"status":"SAVED" if saved else "ALREADY_EXISTS"}
def update_inventory(order):
    if order.get("status") != "APPROVED":
        raise PermissionError("Owner approval required")

    order_id = order["order_id"]

    # Check whether this order has already deducted stock.
    ledger = CSVStore(DATA_DIR / "inventory_deductions.csv")
    previous = ledger.read()

    if any(row.get("order_id") == order_id for row in previous):
        return {
            "updated": False,
            "reason": "Inventory already deducted for this order"
        }

    rows = store("inventory.csv").read()
    by = {x["product_id"]: x for x in rows}

    # Aggregate quantities by product.
    required = {}
    for item in order["items"]:
        pid = item["product_id"]
        required[pid] = required.get(pid, 0) + int(item["quantity"])

    # Validate every product before changing any stock.
    for pid, qty in required.items():
        if pid not in by:
            raise ValueError(f"Product {pid} missing from inventory")

        available = int(by[pid]["available_quantity"])

        if available < qty:
            raise ValueError(
                f"Insufficient stock for {pid}: "
                f"available {available}, required {qty}"
            )

    # Calculate all stock changes.
    changes = []
    for pid, qty in required.items():
        remaining = int(by[pid]["available_quantity"]) - qty
        by[pid]["available_quantity"] = str(remaining)

        changes.append({
            "product_id": pid,
            "deducted": qty,
            "remaining": remaining
        })

    # Save inventory, then record the deduction.
    store("inventory.csv").write(
        list(by.values()),
        ["product_id", "available_quantity", "reorder_level", "demo_record"]
    )

    ledger.append_unique({
        "order_id": order_id,
        "deducted_at": datetime.now().isoformat(timespec="seconds"),
        "items": json.dumps(changes)
    }, "order_id")

    return {
        "updated": True,
        "changes": changes
    }
def generate_invoice(order):
    if order.get("status")!="APPROVED": raise PermissionError("Owner approval required")
    invoice={"invoice_id":"INV-"+order["order_id"],"order_id":order["order_id"],
      "customer_name":order["customer_name"],"total_amount":order["total_amount"],
      "currency":"INR","created_at":datetime.now().isoformat(timespec="seconds")}
    store("invoices.csv").append_unique(invoice,"invoice_id"); return invoice
def get_low_stock():
    return [x for x in check_stock() if int(x["available_quantity"])<=int(x.get("reorder_level") or LOW_STOCK_THRESHOLD)]
def get_sales_report():
    rows=store("orders.csv").read()
    return {"approved_orders":sum(x.get("status")=="APPROVED" for x in rows),
      "recorded_revenue_inr":round(sum(float(x.get("total_amount") or 0) for x in rows if x.get("status")=="APPROVED"),2)}
def create_purchase_request(items):
    row={"request_id":"PR-"+uuid4().hex[:8],"items":json.dumps(items),"status":"DRAFT"}
    store("purchase_requests.csv").append_unique(row,"request_id"); return row
def init_knowledge_base():
    try:
        import chromadb
        c=chromadb.PersistentClient(path=str(CHROMA_DIR)).get_or_create_collection("sree_foam_faqs")
        faqs=store("faqs.csv").read()
        if faqs: c.upsert(ids=[str(i) for i in range(len(faqs))],documents=[f"Q:{x['question']} A:{x['answer']}" for x in faqs])
        return f"ChromaDB ready: {c.count()} FAQ records"
    except Exception as e: return f"CSV FAQ fallback active ({e})"

def get_order(order_id):
    """Retrieve an order using its exact order ID."""
    rows = store("orders.csv").read()

    for row in rows:
        if row.get("order_id", "").strip().upper() == order_id.strip().upper():
            if isinstance(row.get("items"), str):
                try:
                    row["items"] = json.loads(row["items"])
                except json.JSONDecodeError:
                    row["items"] = []
            return row

    return None


def get_invoice_by_order(order_id):
    """Find an invoice associated with an order."""
    rows = store("invoices.csv").read()

    for row in rows:
        if row.get("order_id", "").strip().upper() == order_id.strip().upper():
            return row

    return None


def get_all_orders():
    """Return order records for authorized business reporting."""
    return store("orders.csv").read()