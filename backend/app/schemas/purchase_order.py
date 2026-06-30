from pydantic import BaseModel, computed_field
import uuid
from typing import Optional, List
from decimal import Decimal
from datetime import datetime, date


class PurchaseOrderItemBase(BaseModel):
    ingredient_id: uuid.UUID
    quantity_ordered: Decimal
    quantity_received: Decimal = Decimal('0.0')
    unit_price: Decimal


class PurchaseOrderItemResponse(PurchaseOrderItemBase):
    id: uuid.UUID
    purchase_order_id: uuid.UUID

    @computed_field  # type: ignore[misc]
    @property
    def subtotal(self) -> Decimal:
        return self.quantity_ordered * self.unit_price

    model_config = {"from_attributes": True}


class PurchaseOrderCreate(BaseModel):
    po_number: str
    supplier_id: uuid.UUID
    expected_delivery_date: Optional[date] = None
    notes: Optional[str] = None
    items: List[PurchaseOrderItemBase] = []


class PurchaseOrderBase(BaseModel):
    po_number: str
    supplier_id: uuid.UUID
    status: str = 'draft'
    order_date: date
    expected_delivery_date: Optional[date] = None
    actual_delivery_date: Optional[date] = None
    total_amount: Decimal
    created_by: Optional[uuid.UUID] = None
    approved_by: Optional[uuid.UUID] = None
    notes: Optional[str] = None


class PurchaseOrderResponse(PurchaseOrderBase):
    id: uuid.UUID
    created_at: datetime
    updated_at: datetime
    items: List[PurchaseOrderItemResponse] = []
    supplier_name: Optional[str] = None

    @classmethod
    def model_validate(cls, obj, **kwargs):
        instance = super().model_validate(obj, **kwargs)
        if hasattr(obj, 'supplier') and obj.supplier:
            instance.supplier_name = obj.supplier.name
        return instance

    model_config = {"from_attributes": True}


class PurchaseOrderUpdate(BaseModel):
    status: Optional[str] = None
    expected_delivery_date: Optional[date] = None
    actual_delivery_date: Optional[date] = None
    notes: Optional[str] = None
    approved_by: Optional[uuid.UUID] = None
