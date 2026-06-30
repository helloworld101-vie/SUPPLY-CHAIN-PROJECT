from typing import List, Optional
import uuid
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload

from app.core.database import get_db
from app.models.ingredient import Ingredient
from app.schemas.ingredient import (
    IngredientWithDetailsResponse,
    IngredientCreate,
    IngredientUpdate,
    IngredientResponse,
)
from sqlalchemy import text

router = APIRouter()

@router.get("/migrate", include_in_schema=False)
async def migrate_db(db: AsyncSession = Depends(get_db)):
    try:
        await db.execute(text("ALTER TABLE ingredients ADD COLUMN is_deleted BOOLEAN NOT NULL DEFAULT FALSE;"))
        await db.commit()
        return {"status": "success", "message": "Column added"}
    except Exception as e:
        return {"status": "info", "message": str(e)}

@router.get("/", response_model=List[IngredientWithDetailsResponse])
async def read_ingredients(
    skip: int = 0,
    limit: int = 100,
    search: Optional[str] = Query(None, description="Tìm theo tên hoặc SKU"),
    db: AsyncSession = Depends(get_db)
):
    """Lấy danh sách nguyên liệu kèm theo danh mục và nhà cung cấp. Hỗ trợ tìm kiếm."""
    query = (
        select(Ingredient)
        .options(
            selectinload(Ingredient.category),
            selectinload(Ingredient.supplier)
        )
        .filter(Ingredient.is_deleted == False)
        .order_by(Ingredient.name)
    )
    if search:
        pattern = f"%{search.lower()}%"
        from sqlalchemy import func
        query = query.where(
            (func.lower(Ingredient.name).like(pattern)) |
            (func.lower(Ingredient.sku).like(pattern))
        )
    query = query.offset(skip).limit(limit)
    result = await db.execute(query)
    return result.scalars().all()


@router.get("/{ingredient_id}", response_model=IngredientWithDetailsResponse)
async def read_ingredient(ingredient_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    """Lấy chi tiết một nguyên liệu."""
    result = await db.execute(
        select(Ingredient)
        .options(
            selectinload(Ingredient.category),
            selectinload(Ingredient.supplier)
        )
        .filter(Ingredient.id == ingredient_id, Ingredient.is_deleted == False)
    )
    ingredient = result.scalar_one_or_none()
    if not ingredient:
        raise HTTPException(status_code=404, detail="Nguyên liệu không tồn tại")
    return ingredient


@router.post("/", response_model=IngredientResponse, status_code=201)
async def create_ingredient(ingredient_in: IngredientCreate, db: AsyncSession = Depends(get_db)):
    """Thêm nguyên liệu mới."""
    # Check SKU uniqueness
    existing = await db.execute(select(Ingredient).filter(Ingredient.sku == ingredient_in.sku, Ingredient.is_deleted == False))
    if existing.scalar_one_or_none():
        raise HTTPException(status_code=409, detail=f"SKU '{ingredient_in.sku}' đã tồn tại")

    db_ingredient = Ingredient(**ingredient_in.model_dump())
    db.add(db_ingredient)
    await db.commit()
    await db.refresh(db_ingredient)
    return db_ingredient


@router.put("/{ingredient_id}", response_model=IngredientResponse)
async def update_ingredient(
    ingredient_id: uuid.UUID,
    ingredient_update: IngredientUpdate,
    db: AsyncSession = Depends(get_db)
):
    """Cập nhật thông tin nguyên liệu."""
    result = await db.execute(select(Ingredient).filter(Ingredient.id == ingredient_id, Ingredient.is_deleted == False))
    ingredient = result.scalar_one_or_none()
    if not ingredient:
        raise HTTPException(status_code=404, detail="Nguyên liệu không tồn tại")

    update_data = ingredient_update.model_dump(exclude_unset=True)
    # Check SKU uniqueness if changing
    if "sku" in update_data and update_data["sku"] != ingredient.sku:
        existing = await db.execute(select(Ingredient).filter(Ingredient.sku == update_data["sku"], Ingredient.is_deleted == False))
        if existing.scalar_one_or_none():
            raise HTTPException(status_code=409, detail=f"SKU '{update_data['sku']}' đã tồn tại")

    for field, value in update_data.items():
        setattr(ingredient, field, value)

    await db.commit()
    await db.refresh(ingredient)
    return ingredient


@router.delete("/{ingredient_id}", status_code=204)
async def delete_ingredient(ingredient_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    """Xóa mềm nguyên liệu (is_deleted = True)."""
    result = await db.execute(select(Ingredient).filter(Ingredient.id == ingredient_id, Ingredient.is_deleted == False))
    ingredient = result.scalar_one_or_none()
    if not ingredient:
        raise HTTPException(status_code=404, detail="Nguyên liệu không tồn tại")
    ingredient.is_deleted = True
    await db.commit()
