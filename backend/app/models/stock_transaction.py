import uuid
from sqlalchemy import Column, Numeric, DateTime, ForeignKey, Enum, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func
from app.core.database import Base
import enum

class TransactionType(str, enum.Enum):
    stock_in = "stock_in"
    stock_out = "stock_out"
    adjustment = "adjustment"
    waste = "waste"
    transfer = "transfer"

class StockTransaction(Base):
    __tablename__ = "stock_transactions"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    batch_id = Column(UUID(as_uuid=True), ForeignKey("inventory_batches.id"), nullable=False)
    ingredient_id = Column(UUID(as_uuid=True), ForeignKey("ingredients.id"), nullable=False)
    transaction_type = Column(Enum(TransactionType, name="transaction_type"), nullable=False)
    quantity = Column(Numeric(12,2), nullable=False)
    reason = Column(Text)
    performed_by = Column(UUID(as_uuid=True), ForeignKey("users.id"))
    transaction_date = Column(DateTime(timezone=True), nullable=False, server_default=func.now())
