
import uuid
import logging

from config import CHECKPOINT_DIR, LOG_DIR
from graphs import build_day7_graph, build_day8_graph, open_checkpointer
from tools import init_knowledge_base
from langgraph.types import Command


BUSINESS_NAME = "SREE FOAM AGENCIES"


def print_order_summary(order):
    print("\n" + "=" * 45)
    print("          ORDER APPROVAL REQUEST")
    print("=" * 45)
    print(f"Order ID       : {order.get('order_id', '-')}")
    print(f"Customer       : {order.get('customer_name', '-')}")
    print(f"Phone          : {order.get('customer_phone', '-')}")
    print("-" * 45)

    for item in order.get("items", []):
        print(f"Product        : {item.get('product_name', '-')}")
        print(f"Product ID     : {item.get('product_id', '-')}")
        print(f"Quantity       : {item.get('quantity', 0)}")
        print(f"Unit price     : Rs. {float(item.get('unit_price', 0)):,.2f}")
        print("-" * 45)

    print(f"TOTAL AMOUNT   : Rs. {float(order.get('total_amount', 0)):,.2f}")
    print("=" * 45)


def print_invoice(invoice, order):
    print("\n")
    print("=" * 50)
    print(f"             {BUSINESS_NAME}")
    print("              SALES INVOICE")
    print("=" * 50)

    print(f"Invoice Number : {invoice.get('invoice_id', '-')}")
    print(f"Order Number   : {invoice.get('order_id', '-')}")
    print(f"Date           : {invoice.get('created_at', '-')}")
    print("-" * 50)

    print("CUSTOMER DETAILS")
    print(f"Name           : {order.get('customer_name', '-')}")
    print(f"Phone          : {order.get('customer_phone', '-')}")
    print("-" * 50)

    print("PRODUCT DETAILS")

    for item in order.get("items", []):
        quantity = int(item.get("quantity", 0))
        price = float(item.get("unit_price", 0))
        amount = quantity * price

        print(f"\nProduct        : {item.get('product_name', '-')}")
        print(f"Product ID     : {item.get('product_id', '-')}")
        print(f"Quantity       : {quantity}")
        print(f"Unit Price     : Rs. {price:,.2f}")
        print(f"Amount         : Rs. {amount:,.2f}")

    print("-" * 50)
    print(
        f"TOTAL AMOUNT   : Rs. "
        f"{float(invoice.get('total_amount', 0)):,.2f}"
    )
    print("=" * 50)
    print("Thank you for choosing Sree Foam Agencies!")
    print("We appreciate your business.")
    print("=" * 50)


def main():
    LOG_DIR.mkdir(exist_ok=True)

    logging.basicConfig(
        filename=LOG_DIR / "team.log",
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(message)s"
    )

    print("\n" + "=" * 55)
    print(f"       WELCOME TO {BUSINESS_NAME}")
    print("=" * 55)
    print("Your AI-powered business assistant is ready.")
    print("Customer assistance | Sales | Inventory | Marketing")
    print("=" * 55)

    mode = input("\nChoose 1 = Day 7, 2 = Day 8: ").strip()

    if mode not in ("1", "2"):
        print("Invalid selection. Please run the application again.")
        return

    conn, saver = open_checkpointer(
        str(CHECKPOINT_DIR / "workflows.sqlite")
    )

    graph = (
        build_day7_graph(saver)
        if mode == "1"
        else build_day8_graph(saver)
    )

    print("\nKnowledge base:", init_knowledge_base())
    print("\nAssistant is ready. Type 'exit' to quit.")

    try:
        while True:
            msg = input("\nYou: ").strip()

            if msg.lower() == "exit":
                print(f"\nThank you for using {BUSINESS_NAME}.")
                break

            if not msg:
                continue

            tid = "thread-" + uuid.uuid4().hex

            cfg = {
                "configurable": {"thread_id": tid},
                "recursion_limit": 15
            }

            logging.info(
                "Request received thread_id=%s",
                tid
            )

            result = graph.invoke(
                {
                    "message": msg,
                    "customer_details": {},
                    "approved": None,
                    "done": [],
                    "thread_id": tid
                },
                config=cfg
            )

            # Handle owner approval interrupts.
            while result.get("__interrupt__"):

                for item in result["__interrupt__"]:
                    val = getattr(item, "value", {})
                    order = dict(val.get("order", {}))

                    if not order:
                        continue

                    # Collect customer details before owner approval.
                    print("\nCUSTOMER DETAILS REQUIRED")
                    print("Please enter the customer's information.")

                    name = input("Customer name: ").strip()
                    while not name:
                        print("Customer name cannot be empty.")
                        name = input("Customer name: ").strip()

                    phone = input("Customer phone number: ").strip()
                    while not phone:
                        print("Phone number cannot be empty.")
                        phone = input("Customer phone number: ").strip()

                    order["customer_name"] = name
                    order["customer_phone"] = phone

                    # Display a readable order summary.
                    print_order_summary(order)

                    answer = input(
                        "\nDo you approve this order? [yes/no]: "
                    ).strip().lower()

                    while answer not in ("yes", "y", "no", "n"):
                        answer = input(
                            "Please enter yes or no: "
                        ).strip().lower()

                    approved = answer in ("yes", "y")
                    rejection_reason = ""

                    if not approved:
                        rejection_reason = input(
                            "\nEnter the reason for rejection: "
                        ).strip()

                        if not rejection_reason:
                            rejection_reason = (
                                "The requested order cannot be "
                                "fulfilled at this time."
                            )

                    logging.info(
                        "Owner approval thread_id=%s approved=%s",
                        tid,
                        approved
                    )

                    # Update the order and resume the approval node.
                    result = graph.invoke(
                        Command(
                            update={
                                "order": order,
                                "rejection_reason": rejection_reason
                            },
                            resume={
                                "approved": approved,
                                "rejection_reason": rejection_reason
                            }
                        ),
                        config=cfg
                    )

            # Display the customer-friendly response.
            print("\n" + "-" * 50)
            print("SREE FOAM AGENCIES - ASSISTANT")
            print("-" * 50)
            print(result.get("reply", "Request completed."))

            # Display a formatted invoice if the order was approved.
            if result.get("invoice"):
                order = result.get("order", {})
                print_invoice(result["invoice"], order)

            if result.get("marketing_post"):
                print("\nMarketing draft prepared.")
                print("Owner review is required before publication.")

            print("-" * 50)

    finally:
        conn.close()


if __name__ == "__main__":
    main()
