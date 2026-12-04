from typing import TypedDict, Any
from pydantic import BaseModel, Field
class OrderItem(BaseModel):
    product_id:str; product_name:str; quantity:int=Field(gt=0)
    unit_price:float=Field(ge=0); specifications:dict[str,Any]={}
class CustomerOrder(BaseModel):
    order_id:str; customer_name:str; customer_phone:str=""
    items:list[OrderItem]; customer_requirements:str=""
    total_amount:float=Field(ge=0); status:str="PENDING_APPROVAL"
class SupervisorDecision(BaseModel):
    next:str; reason:str

class TeamState(TypedDict, total=False):
    message: str
    reply: str
    customer_details: dict
    product_details: list
    product_quote: dict
    order: dict
    approved: bool | None
    invoice: dict
    inventory_status: dict
    marketing_post: str
    operations_result: dict
    done: list[str]
    next: str
    reason: str
    error: str
    thread_id: str

    # Intelligent AI fields
    intent: str
    intent_data: dict[str, Any]
    conversation_history: list[dict[str, Any]]
    clarification_pending: bool

    # Approval fields
    approval_required: bool
    approval_decision: str
    rejection_reason: str

    # Access verification — must be set by a real authentication flow.
    customer_verified: bool
    owner_authenticated: bool
