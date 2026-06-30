from typing import List
import uuid
from datetime import date
from decimal import Decimal
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload

from app.core.database import get_db
from app.models.purchase_order import PurchaseOrder, PurchaseOrderItem, POStatus
from app.models.ingredient import Ingredient
from app.models.supplier import Supplier
from app.schemas.purchase_order import PurchaseOrderResponse, PurchaseOrderCreate, PurchaseOrderUpdate

router = APIRouter()


@router.get("/", response_model=List[PurchaseOrderResponse])
async def read_purchase_orders(
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(get_db)
):
    """Lấy danh sách đơn hàng kèm theo các mặt hàng và nhà cung cấp."""
    result = await db.execute(
        select(PurchaseOrder)
        .options(
            selectinload(PurchaseOrder.items),
            selectinload(PurchaseOrder.supplier),
        )
        .order_by(PurchaseOrder.created_at.desc())
        .offset(skip)
        .limit(limit)
    )
    return result.scalars().all()


@router.get("/{po_id}", response_model=PurchaseOrderResponse)
async def read_purchase_order(po_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    """Lấy chi tiết một đơn hàng."""
    result = await db.execute(
        select(PurchaseOrder)
        .options(selectinload(PurchaseOrder.items))
        .filter(PurchaseOrder.id == po_id)
    )
    po = result.scalar_one_or_none()
    if not po:
        raise HTTPException(status_code=404, detail="Đơn hàng không tồn tại")
    return po


@router.post("/", response_model=PurchaseOrderResponse, status_code=201)
async def create_purchase_order(
    po_in: PurchaseOrderCreate,
    db: AsyncSession = Depends(get_db)
):
    """Tạo đơn hàng mới kèm theo các mặt hàng."""
    # Calculate total amount
    total_amount = sum(item.quantity_ordered * item.unit_price for item in po_in.items)

    po = PurchaseOrder(
        po_number=po_in.po_number,
        supplier_id=po_in.supplier_id,
        order_date=date.today(),
        expected_delivery_date=po_in.expected_delivery_date,
        notes=po_in.notes,
        total_amount=total_amount,
        status=POStatus.draft,
    )
    db.add(po)
    await db.flush()  # Get the PO id

    for item_data in po_in.items:
        item = PurchaseOrderItem(
            purchase_order_id=po.id,
            ingredient_id=item_data.ingredient_id,
            quantity_ordered=item_data.quantity_ordered,
            quantity_received=Decimal('0'),
            unit_price=item_data.unit_price,
        )
        db.add(item)

    await db.commit()
    await db.refresh(po)

    # Reload with items
    result = await db.execute(
        select(PurchaseOrder)
        .options(selectinload(PurchaseOrder.items))
        .filter(PurchaseOrder.id == po.id)
    )
    return result.scalar_one()


@router.patch("/{po_id}", response_model=PurchaseOrderResponse)
async def update_purchase_order(
    po_id: uuid.UUID,
    po_update: PurchaseOrderUpdate,
    db: AsyncSession = Depends(get_db)
):
    """Cập nhật trạng thái hoặc thông tin đơn hàng."""
    result = await db.execute(
        select(PurchaseOrder)
        .options(selectinload(PurchaseOrder.items))
        .filter(PurchaseOrder.id == po_id)
    )
    po = result.scalar_one_or_none()
    if not po:
        raise HTTPException(status_code=404, detail="Đơn hàng không tồn tại")

    update_data = po_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(po, field, value)

    await db.commit()
    await db.refresh(po)
    return po
