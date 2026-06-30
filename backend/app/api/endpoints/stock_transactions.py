from typing import List
from decimal import Decimal
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.core.database import get_db
from app.models.stock_transaction import StockTransaction
from app.models.inventory import InventoryBatch
from app.schemas.inventory import StockTransactionResponse, StockTransactionBase

router = APIRouter()


@router.get("/", response_model=List[StockTransactionResponse])
async def read_stock_transactions(
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(get_db)
):
    """Lấy danh sách giao dịch kho, mới nhất trước."""
    result = await db.execute(
        select(StockTransaction)
        .order_by(StockTransaction.transaction_date.desc())
        .offset(skip)
        .limit(limit)
    )
    return result.scalars().all()


@router.post("/", response_model=StockTransactionResponse, status_code=201)
async def create_stock_transaction(
    tx_in: StockTransactionBase,
    db: AsyncSession = Depends(get_db)
):
    """
    Tạo giao dịch kho và cập nhật số lượng lô hàng.
    - adjustment: dùng new_quantity để set trực tiếp và tính độ chênh lệch.
    - stock_out / waste / transfer: trừ quantity_remaining
    """
    result = await db.execute(select(InventoryBatch).filter(InventoryBatch.id == tx_in.batch_id))
    batch = result.scalar_one_or_none()
    if not batch:
        raise HTTPException(status_code=404, detail="Lô hàng không tồn tại")

    if tx_in.transaction_type == "adjustment":
        if tx_in.new_quantity is None:
            raise HTTPException(status_code=400, detail="Vui lòng cung cấp số lượng mới (new_quantity)")
        new_qty = Decimal(str(tx_in.new_quantity))
        if new_qty < 0:
            raise HTTPException(status_code=400, detail="Số lượng mới không được âm")
        
        delta = new_qty - batch.quantity_remaining
        batch.quantity_remaining = new_qty
        qty_to_record = delta
    else:
        qty = Decimal(str(tx_in.quantity))
        if qty <= 0:
            raise HTTPException(status_code=400, detail="Số lượng phải lớn hơn 0")

        if tx_in.transaction_type in ("stock_out", "waste", "transfer"):
            if batch.quantity_remaining < qty:
                raise HTTPException(
                    status_code=400,
                    detail=f"Số lượng xuất ({qty}) vượt quá tồn kho ({batch.quantity_remaining})"
                )
            batch.quantity_remaining -= qty
        qty_to_record = qty

    tx = StockTransaction(
        batch_id=tx_in.batch_id,
        ingredient_id=tx_in.ingredient_id,
        transaction_type=tx_in.transaction_type,
        quantity=qty_to_record,
        reason=tx_in.reason,
        performed_by=tx_in.performed_by,
    )
    db.add(tx)
    await db.commit()
    await db.refresh(tx)
    return tx

