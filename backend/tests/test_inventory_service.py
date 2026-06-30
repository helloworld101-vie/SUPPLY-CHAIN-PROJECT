"""
Tests for the inventory_service.deduct_stock (FEFO logic).
"""
import uuid
from decimal import Decimal
from datetime import date, timedelta

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.ingredient import Ingredient, UnitType
from app.models.inventory import InventoryBatch
from app.models.stock_transaction import TransactionType
from app.services.inventory_service import deduct_stock, InsufficientStockException


async def test_fefo_deduct_stock(db_session: AsyncSession):
    """
    FEFO: First Expired, First Out.
    Given two batches, the one expiring sooner should be depleted first.
    """
    ingredient_id = uuid.uuid4()

    # Create ingredient
    ing = Ingredient(
        id=ingredient_id,
        sku="TEST01",
        name="Test Ingredient",
        unit=UnitType.kg,
        unit_cost=Decimal("10"),
        min_stock_level=Decimal("5")
    )
    db_session.add(ing)
    await db_session.flush()

    # Batch 1: expiring in 5 days (should be consumed first)
    batch1 = InventoryBatch(
        ingredient_id=ingredient_id,
        batch_code="BATCH001",
        quantity_received=Decimal("100"),
        quantity_remaining=Decimal("100"),
        unit_cost=Decimal("10"),
        expiry_date=date.today() + timedelta(days=5),
        received_date=date.today(),
    )
    # Batch 2: expiring in 15 days
    batch2 = InventoryBatch(
        ingredient_id=ingredient_id,
        batch_code="BATCH002",
        quantity_received=Decimal("100"),
        quantity_remaining=Decimal("100"),
        unit_cost=Decimal("10"),
        expiry_date=date.today() + timedelta(days=15),
        received_date=date.today(),
    )
    db_session.add_all([batch1, batch2])
    await db_session.flush()

    # Deduct 150kg -> should use all of batch1 (100kg) + 50kg from batch2
    transactions = await deduct_stock(
        db=db_session,
        ingredient_id=ingredient_id,
        quantity=Decimal("150"),
        transaction_type=TransactionType.stock_out
    )

    assert len(transactions) == 2
    assert batch1.quantity_remaining == Decimal("0")
    assert batch2.quantity_remaining == Decimal("50")
    assert transactions[0].quantity == Decimal("100")
    assert transactions[1].quantity == Decimal("50")


async def test_fefo_no_expiry_uses_received_date(db_session: AsyncSession):
    """
    FEFO fallback: if no expiry dates, use received_date (FIFO).
    """
    ingredient_id = uuid.uuid4()
    ing = Ingredient(
        id=ingredient_id,
        sku="TEST03",
        name="No Expiry Ingredient",
        unit=UnitType.kg,
        unit_cost=Decimal("5"),
        min_stock_level=Decimal("0")
    )
    db_session.add(ing)
    await db_session.flush()

    batch_old = InventoryBatch(
        ingredient_id=ingredient_id,
        batch_code="OLD",
        quantity_received=Decimal("50"),
        quantity_remaining=Decimal("50"),
        unit_cost=Decimal("5"),
        received_date=date.today() - timedelta(days=10),
    )
    batch_new = InventoryBatch(
        ingredient_id=ingredient_id,
        batch_code="NEW",
        quantity_received=Decimal("50"),
        quantity_remaining=Decimal("50"),
        unit_cost=Decimal("5"),
        received_date=date.today(),
    )
    db_session.add_all([batch_old, batch_new])
    await db_session.flush()

    transactions = await deduct_stock(
        db=db_session,
        ingredient_id=ingredient_id,
        quantity=Decimal("70"),
        transaction_type=TransactionType.stock_out
    )
    # Should deplete OLD batch first (received earlier)
    assert batch_old.quantity_remaining == Decimal("0")
    assert batch_new.quantity_remaining == Decimal("30")
    assert len(transactions) == 2


async def test_insufficient_stock_raises(db_session: AsyncSession):
    """InsufficientStockException should be raised when stock is not enough."""
    ingredient_id = uuid.uuid4()
    ing = Ingredient(
        id=ingredient_id,
        sku="TEST02",
        name="Test Ingredient 2",
        unit=UnitType.kg,
        unit_cost=Decimal("10"),
        min_stock_level=Decimal("0")
    )
    db_session.add(ing)

    batch = InventoryBatch(
        ingredient_id=ingredient_id,
        batch_code="BATCH003",
        quantity_received=Decimal("50"),
        quantity_remaining=Decimal("50"),
        unit_cost=Decimal("10"),
        received_date=date.today(),
    )
    db_session.add(batch)
    await db_session.flush()

    import pytest
    with pytest.raises(InsufficientStockException) as exc_info:
        await deduct_stock(
            db=db_session,
            ingredient_id=ingredient_id,
            quantity=Decimal("100"),
            transaction_type=TransactionType.stock_out
        )
    assert "Insufficient stock" in str(exc_info.value)


async def test_exact_quantity_deduction(db_session: AsyncSession):
    """Deducting exactly the available amount should work and leave 0 remaining."""
    ingredient_id = uuid.uuid4()
    ing = Ingredient(
        id=ingredient_id,
        sku="TEST04",
        name="Exact Test",
        unit=UnitType.kg,
        unit_cost=Decimal("10"),
        min_stock_level=Decimal("0")
    )
    db_session.add(ing)

    batch = InventoryBatch(
        ingredient_id=ingredient_id,
        batch_code="BATCH004",
        quantity_received=Decimal("75"),
        quantity_remaining=Decimal("75"),
        unit_cost=Decimal("10"),
        received_date=date.today(),
    )
    db_session.add(batch)
    await db_session.flush()

    transactions = await deduct_stock(
        db=db_session,
        ingredient_id=ingredient_id,
        quantity=Decimal("75"),
        transaction_type=TransactionType.waste,
        reason="Test exact deduction"
    )
    assert len(transactions) == 1
    assert batch.quantity_remaining == Decimal("0")
    assert transactions[0].reason == "Test exact deduction"
