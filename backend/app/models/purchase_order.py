import uuid
from sqlalchemy import Column, String, Numeric, Date, DateTime, ForeignKey, Enum, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.core.database import Base
import enum

class POStatus(str, enum.Enum):
    draft = "draft"
    submitted = "submitted"
    approved = "approved"
    partially_received = "partially_received"
    received = "received"
    cancelled = "cancelled"

class PurchaseOrder(Base):
    __tablename__ = "purchase_orders"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    po_number = Column(String(50), unique=True, nullable=False)
    supplier_id = Column(UUID(as_uuid=True), ForeignKey("suppliers.id"), nullable=False)
    status = Column(Enum(POStatus, name="po_status"), nullable=False, default=POStatus.draft)
    order_date = Column(Date, nullable=False, server_default=func.current_date())
    expected_delivery_date = Column(Date)
    actual_delivery_date = Column(Date)
    total_amount = Column(Numeric(14,2), nullable=False, default=0)
    created_by = Column(UUID(as_uuid=True), ForeignKey("users.id"))
    approved_by = Column(UUID(as_uuid=True), ForeignKey("users.id"))
    notes = Column(Text)
    created_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())
    updated_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now(), onupdate=func.now())
    
    items = relationship("PurchaseOrderItem", back_populates="purchase_order")
    supplier = relationship("Supplier", foreign_keys=[supplier_id], lazy="noload")

class PurchaseOrderItem(Base):
    __tablename__ = "purchase_order_items"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    purchase_order_id = Column(UUID(as_uuid=True), ForeignKey("purchase_orders.id", ondelete="CASCADE"), nullable=False)
    ingredient_id = Column(UUID(as_uuid=True), ForeignKey("ingredients.id"), nullable=False)
    quantity_ordered = Column(Numeric(12,2), nullable=False)
    quantity_received = Column(Numeric(12,2), nullable=False, default=0)
    unit_price = Column(Numeric(12,2), nullable=False)
    
    purchase_order = relationship("PurchaseOrder", back_populates="items")
