import uuid
from sqlalchemy import Column, String, Numeric, Date, DateTime, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func
from app.core.database import Base

class DemandForecast(Base):
    __tablename__ = "demand_forecasts"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    ingredient_id = Column(UUID(as_uuid=True), ForeignKey("ingredients.id"), nullable=False)
    forecast_date = Column(Date, nullable=False)
    forecast_period = Column(String(20), nullable=False, default='weekly')
    predicted_quantity = Column(Numeric(12,2), nullable=False)
    actual_quantity = Column(Numeric(12,2))
    method = Column(String(50), default='moving_average')
    created_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())
