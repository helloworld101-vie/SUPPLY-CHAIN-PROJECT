from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import func, and_
from pydantic import BaseModel
from typing import Optional
from datetime import date, timedelta

from app.core.database import get_db
from app.models.ingredient import Ingredient
from app.models.inventory import InventoryBatch
from app.models.purchase_order import PurchaseOrder, POStatus

router = APIRouter()


class DashboardStats(BaseModel):
    total_ingredients: int
    low_stock_count: int
    expiring_soon_count: int
    pending_orders_count: int


@router.get("/stats", response_model=DashboardStats)
async def get_dashboard_stats(db: AsyncSession = Depends(get_db)):
    """
    Returns key KPI stats for the dashboard.
    - total_ingredients: count of active ingredients
    - low_stock_count: ingredients where total quantity_remaining < min_stock_level
    - expiring_soon_count: batches expiring within 7 days
    - pending_orders_count: POs with status 'submitted' or 'approved'
    """
    # Total active ingredients
    total_result = await db.execute(
        select(func.count(Ingredient.id)).where(Ingredient.is_active == True)
    )
    total_ingredients = total_result.scalar_one()

    # Low stock: sum quantity_remaining per ingredient and compare against min_stock_level
    # We use a subquery to get per-ingredient remaining stock
    subq = (
        select(
            InventoryBatch.ingredient_id,
            func.sum(InventoryBatch.quantity_remaining).label("total_remaining")
        )
        .where(InventoryBatch.quantity_remaining > 0)
        .group_by(InventoryBatch.ingredient_id)
        .subquery()
    )
    low_stock_result = await db.execute(
        select(func.count(Ingredient.id))
        .outerjoin(subq, Ingredient.id == subq.c.ingredient_id)
        .where(
            Ingredient.is_active == True,
            (func.coalesce(subq.c.total_remaining, 0) < Ingredient.min_stock_level)
        )
    )
    low_stock_count = low_stock_result.scalar_one()

    # Expiring soon: batches with expiry_date within next 7 days and quantity_remaining > 0
    today = date.today()
    expiry_threshold = today + timedelta(days=7)
    expiring_result = await db.execute(
        select(func.count(InventoryBatch.id)).where(
            and_(
                InventoryBatch.expiry_date.isnot(None),
                InventoryBatch.expiry_date >= today,
                InventoryBatch.expiry_date <= expiry_threshold,
                InventoryBatch.quantity_remaining > 0,
            )
        )
    )
    expiring_soon_count = expiring_result.scalar_one()

    # Pending purchase orders
    pending_result = await db.execute(
        select(func.count(PurchaseOrder.id)).where(
            PurchaseOrder.status.in_(["submitted", "approved"])
        )
    )
    pending_orders_count = pending_result.scalar_one()

    return DashboardStats(
        total_ingredients=total_ingredients,
        low_stock_count=low_stock_count,
        expiring_soon_count=expiring_soon_count,
        pending_orders_count=pending_orders_count,
    )
