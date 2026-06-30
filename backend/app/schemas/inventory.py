from pydantic import BaseModel
import uuid
from typing import Optional, List
from decimal import Decimal
from datetime import datetime, date

class StockTransactionBase(BaseModel):
    batch_id: uuid.UUID
    ingredient_id: uuid.UUID
    transaction_type: str
    quantity: Decimal
    reason: Optional[str] = None
    performed_by: Optional[uuid.UUID] = None
    new_quantity: Optional[Decimal] = None  # Chỉ dùng cho adjustment: set số lượng mới

class StockTransactionResponse(StockTransactionBase):
    id: uuid.UUID
    transaction_date: datetime

    model_config = {"from_attributes": True}

class InventoryBatchCreate(BaseModel):
    ingredient_id: uuid.UUID
    batch_code: Optional[str] = None       # Tự sinh nếu để trống
    quantity_received: Decimal
    unit_cost: Decimal
    received_date: Optional[date] = None   # Mặc định hôm nay
    expiry_date: Optional[date] = None
    storage_location: Optional[str] = None
    notes: Optional[str] = None            # Ghi vào lý do stock_in

class InventoryBatchBase(BaseModel):
    ingredient_id: uuid.UUID
    purchase_order_item_id: Optional[uuid.UUID] = None
    batch_code: str
    quantity_received: Decimal
    quantity_remaining: Decimal
    unit_cost: Decimal
    received_date: date
    expiry_date: Optional[date] = None
    storage_location: Optional[str] = None

class InventoryBatchResponse(InventoryBatchBase):
    id: uuid.UUID
    created_at: datetime

    model_config = {"from_attributes": True}
