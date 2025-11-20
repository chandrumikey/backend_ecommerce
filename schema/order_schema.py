from pydantic import BaseModel
from datetime import datetime
from typing import Optional
from enum import Enum

class OrderStatus(str, Enum):
    pending = "pending"
    confirmed = "confirmed"
    shipped = "shipped"
    delivered = "delivered"
    cancelled = "cancelled"

class OrderBase(BaseModel):
    total_amount: float
    status: Optional[OrderStatus] = OrderStatus.pending

class OrderCreate(OrderBase):
    pass

class OrderResponse(OrderBase):
    id: int
    user_id: int
    total_amount: float
    status: OrderStatus
    created_at: datetime
    updated_at: datetime

 
    class Config:
        from_attributes = True 