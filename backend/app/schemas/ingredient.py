from pydantic import BaseModel
import uuid
from typing import Optional
from decimal import Decimal
from datetime import datetime
from app.models.ingredient import UnitType

class IngredientBase(BaseModel):
    sku: str
    name: str
    category_id: Optional[uuid.UUID] = None
    default_supplier_id: Optional[uuid.UUID] = None
    unit: UnitType
    unit_cost: Decimal
    min_stock_level: Decimal
    max_stock_level: Optional[Decimal] = None
    shelf_life_days: Optional[int] = None
    is_perishable: bool = True
    is_active: bool = True

class IngredientCreate(IngredientBase):
    pass

class IngredientUpdate(BaseModel):
    sku: Optional[str] = None
    name: Optional[str] = None
    category_id: Optional[uuid.UUID] = None
    default_supplier_id: Optional[uuid.UUID] = None
    unit: Optional[UnitType] = None
    unit_cost: Optional[Decimal] = None
    min_stock_level: Optional[Decimal] = None
    max_stock_level: Optional[Decimal] = None
    shelf_life_days: Optional[int] = None
    is_perishable: Optional[bool] = None
    is_active: Optional[bool] = None

class IngredientResponse(IngredientBase):
    id: uuid.UUID
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}

class IngredientCategoryResponse(BaseModel):
    id: uuid.UUID
    name: str

    model_config = {"from_attributes": True}

class SupplierSimpleResponse(BaseModel):
    id: uuid.UUID
    name: str

    model_config = {"from_attributes": True}

class IngredientWithDetailsResponse(IngredientResponse):
    category: Optional[IngredientCategoryResponse] = None
    supplier: Optional[SupplierSimpleResponse] = None

    model_config = {"from_attributes": True}
