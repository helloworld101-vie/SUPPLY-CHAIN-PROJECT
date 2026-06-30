from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import asc, nullslast
from decimal import Decimal
from typing import Optional
from app.models.inventory import InventoryBatch
from app.models.stock_transaction import StockTransaction, TransactionType
import uuid


class InsufficientStockException(Exception):
    """Raised when stock quantity is insufficient to fulfill the requested deduction."""
    pass


async def deduct_stock(
    db: AsyncSession,
    ingredient_id: uuid.UUID,
    quantity: Decimal,
    transaction_type: TransactionType,
    performed_by: Optional[uuid.UUID] = None,
    reason: Optional[str] = None
):
    """
    Deducts stock from inventory using FEFO (First Expired, First Out) logic.
    Batches with the nearest expiry date are consumed first.
    Batches with no expiry date are ordered by received_date (FIFO fallback).

    Args:
        db: Async database session
        ingredient_id: UUID of the ingredient to deduct
        quantity: Total quantity to deduct
        transaction_type: Type of transaction (stock_out, waste, etc.)
        performed_by: Optional user UUID who performed the action
        reason: Optional reason for the deduction

    Returns:
        List of StockTransaction records created

    Raises:
        InsufficientStockException: When available stock < requested quantity
    """
    stmt = (
        select(InventoryBatch)
        .where(
            InventoryBatch.ingredient_id == ingredient_id,
            InventoryBatch.quantity_remaining > 0
        )
        .order_by(
            # FEFO: batches expiring soonest first, null expiry goes last (FIFO among those)
            nullslast(asc(InventoryBatch.expiry_date)),
            asc(InventoryBatch.received_date)
        )
    )
    result = await db.execute(stmt)
    batches = result.scalars().all()

    total_remaining = sum(batch.quantity_remaining for batch in batches)
    if total_remaining < quantity:
        raise InsufficientStockException(
            f"Insufficient stock. Required: {quantity}, Available: {total_remaining}"
        )

    remaining_to_deduct = quantity
    transactions = []

    for batch in batches:
        if remaining_to_deduct <= 0:
            break

        deduct_amount = min(batch.quantity_remaining, remaining_to_deduct)
        batch.quantity_remaining -= deduct_amount
        remaining_to_deduct -= deduct_amount

        transaction = StockTransaction(
            batch_id=batch.id,
            ingredient_id=ingredient_id,
            transaction_type=transaction_type,
            quantity=deduct_amount,
            reason=reason,
            performed_by=performed_by,
        )
        db.add(transaction)
        transactions.append(transaction)

    await db.flush()
    return transactions
