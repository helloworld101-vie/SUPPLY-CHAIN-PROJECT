import uuid
from sqlalchemy import Column, String, Numeric, Date, DateTime, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func
from app.core.database import Base

class InventoryBatch(Base):
    __tablename__ = "inventory_batches"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    ingredient_id = Column(UUID(as_uuid=True), ForeignKey("ingredients.id"), nullable=False)
    purchase_order_item_id = Column(UUID(as_uuid=True), ForeignKey("purchase_order_items.id"))
    batch_code = Column(String(50), nullable=False)
    quantity_received = Column(Numeric(12,2), nullable=False)
    quantity_remaining = Column(Numeric(12,2), nullable=False)
    unit_cost = Column(Numeric(12,2), nullable=False)
    received_date = Column(Date, nullable=False, server_default=func.current_date())
    expiry_date = Column(Date)
    storage_location = Column(String(100))
    created_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())
