import uuid
from sqlalchemy import Column, String, Numeric, Boolean, DateTime, Integer, ForeignKey, Enum, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.core.database import Base
import enum

class UnitType(str, enum.Enum):
    kg = "kg"
    g = "g"
    l = "l"
    ml = "ml"
    piece = "piece"
    box = "box"
    pack = "pack"

class IngredientCategory(Base):
    __tablename__ = "ingredient_categories"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(100), nullable=False, unique=True)
    description = Column(Text)

class Ingredient(Base):
    __tablename__ = "ingredients"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    sku = Column(String(50), unique=True, nullable=False)
    name = Column(String(200), nullable=False)
    category_id = Column(UUID(as_uuid=True), ForeignKey("ingredient_categories.id"))
    default_supplier_id = Column(UUID(as_uuid=True), ForeignKey("suppliers.id"))
    unit = Column(Enum(UnitType, name="unit_type"), nullable=False)
    unit_cost = Column(Numeric(12,2), nullable=False, default=0)
    min_stock_level = Column(Numeric(12,2), nullable=False, default=0)
    max_stock_level = Column(Numeric(12,2))
    shelf_life_days = Column(Integer)
    is_perishable = Column(Boolean, nullable=False, default=True)
    is_active = Column(Boolean, nullable=False, default=True)
    is_deleted = Column(Boolean, nullable=False, default=False)
    created_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())
    updated_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now(), onupdate=func.now())

    category = relationship("IngredientCategory", backref="ingredients")
    supplier = relationship("Supplier", backref="ingredients")
