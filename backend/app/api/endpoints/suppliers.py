from typing import List
import uuid
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.core.database import get_db
from app.models.supplier import Supplier
from app.schemas.supplier import SupplierResponse, SupplierCreate, SupplierUpdate

router = APIRouter()


@router.get("/", response_model=List[SupplierResponse])
async def read_suppliers(skip: int = 0, limit: int = 100, db: AsyncSession = Depends(get_db)):
    """Lấy danh sách nhà cung cấp."""
    result = await db.execute(
        select(Supplier)
        .order_by(Supplier.name)
        .offset(skip)
        .limit(limit)
    )
    return result.scalars().all()


@router.get("/{supplier_id}", response_model=SupplierResponse)
async def read_supplier(supplier_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    """Lấy chi tiết một nhà cung cấp."""
    result = await db.execute(select(Supplier).filter(Supplier.id == supplier_id))
    supplier = result.scalar_one_or_none()
    if not supplier:
        raise HTTPException(status_code=404, detail="Nhà cung cấp không tồn tại")
    return supplier


@router.post("/", response_model=SupplierResponse, status_code=201)
async def create_supplier(supplier_in: SupplierCreate, db: AsyncSession = Depends(get_db)):
    """Thêm nhà cung cấp mới."""
    db_supplier = Supplier(**supplier_in.model_dump())
    db.add(db_supplier)
    await db.commit()
    await db.refresh(db_supplier)
    return db_supplier


@router.put("/{supplier_id}", response_model=SupplierResponse)
async def update_supplier(
    supplier_id: uuid.UUID,
    supplier_update: SupplierUpdate,
    db: AsyncSession = Depends(get_db)
):
    """Cập nhật toàn bộ thông tin nhà cung cấp."""
    result = await db.execute(select(Supplier).filter(Supplier.id == supplier_id))
    supplier = result.scalar_one_or_none()
    if not supplier:
        raise HTTPException(status_code=404, detail="Nhà cung cấp không tồn tại")

    update_data = supplier_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(supplier, field, value)

    await db.commit()
    await db.refresh(supplier)
    return supplier


@router.patch("/{supplier_id}", response_model=SupplierResponse)
async def partial_update_supplier(
    supplier_id: uuid.UUID,
    supplier_update: SupplierUpdate,
    db: AsyncSession = Depends(get_db)
):
    """Cập nhật một phần thông tin nhà cung cấp (partial update)."""
    result = await db.execute(select(Supplier).filter(Supplier.id == supplier_id))
    supplier = result.scalar_one_or_none()
    if not supplier:
        raise HTTPException(status_code=404, detail="Nhà cung cấp không tồn tại")

    update_data = supplier_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(supplier, field, value)

    await db.commit()
    await db.refresh(supplier)
    return supplier


@router.delete("/{supplier_id}", status_code=204)
async def delete_supplier(supplier_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    """Vô hiệu hóa nhà cung cấp (soft delete)."""
    result = await db.execute(select(Supplier).filter(Supplier.id == supplier_id))
    supplier = result.scalar_one_or_none()
    if not supplier:
        raise HTTPException(status_code=404, detail="Nhà cung cấp không tồn tại")
    supplier.is_active = False
    await db.commit()
