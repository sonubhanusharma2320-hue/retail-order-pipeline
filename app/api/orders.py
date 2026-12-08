from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from typing import Literal
from uuid import uuid4

from app.core.events import EventType, OrderEvent
from app.core.publisher import publish_event
from app.locales.translator import get_message


router = APIRouter(prefix="/orders", tags=["Orders"])


class OrderRequest(BaseModel):
    customer_id: str
    items: list[dict]
    total_amount: float = Field(gt=0)
    language: Literal["en", "hi", "gu"] = "en"


@router.post("/")
def create_order(order: OrderRequest):
    event = OrderEvent(
        order_id=f"ORD-{uuid4().hex[:8].upper()}",
        event_type=EventType.ORDER_CREATED,
        payload=order.model_dump()
    )

    try:
        publish_event(event)
    except Exception as exc:
        raise HTTPException(
            status_code=503,
            detail="Unable to publish order event"
        ) from exc

    return {
        "message": get_message("order_created", order.language),
        "order_id": event.order_id,
        "event_id": str(event.event_id),
        "language": order.language
    }
