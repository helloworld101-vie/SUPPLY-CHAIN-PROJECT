from typing import List
from datetime import date
from decimal import Decimal
import uuid as uuid_lib
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.core.database import get_db
from app.models.inventory import InventoryBatch
from app.models.stock_transaction import StockTransaction
from app.schemas.inventory import InventoryBatchResponse, InventoryBatchCreate

router = APIRouter()


@router.get("/batches", response_model=List[InventoryBatchResponse])
async def read_inventory_batches(
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(get_db)
):
    """Lấy danh sách lô hàng tồn kho, sắp xếp theo ngày hết hạn gần nhất."""
    result = await db.execute(
        select(InventoryBatch)
        .order_by(InventoryBatch.expiry_date.asc().nulls_last())
        .offset(skip)
        .limit(limit)
    )
    return result.scalars().all()


@router.post("/batches", response_model=InventoryBatchResponse, status_code=201)
async def create_inventory_batch(
    batch_in: InventoryBatchCreate,
    db: AsyncSession = Depends(get_db)
):
    """
    Nhập kho mới: tạo một lô hàng mới (batch) riêng biệt.
    Mỗi lần nhập là một lô độc lập (hỗ trợ FEFO).
    Tự động ghi giao dịch stock_in vào lịch sử.
    """
    # Sinh batch_code tự động nếu không truyền
    batch_code = batch_in.batch_code or f"BATCH-{date.today().strftime('%Y%m%d')}-{str(uuid_lib.uuid4())[:4].upper()}"

    batch = InventoryBatch(
        ingredient_id=batch_in.ingredient_id,
        batch_code=batch_code,
        quantity_received=batch_in.quantity_received,
        quantity_remaining=batch_in.quantity_received,  # Lúc nhập, còn = nhận
        unit_cost=batch_in.unit_cost,
        received_date=batch_in.received_date or date.today(),
        expiry_date=batch_in.expiry_date,
        storage_location=batch_in.storage_location,
    )
    db.add(batch)
    await db.flush()  # Lấy batch.id

    # Ghi lịch sử stock_in
    tx = StockTransaction(
        batch_id=batch.id,
        ingredient_id=batch_in.ingredient_id,
        transaction_type="stock_in",
        quantity=batch_in.quantity_received,
        reason=batch_in.notes or f"Nhập kho lô {batch_code}",
    )
    db.add(tx)
    await db.commit()
    await db.refresh(batch)
    return batch

