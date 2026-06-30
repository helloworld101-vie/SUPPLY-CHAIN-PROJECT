from typing import List
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.core.database import get_db
from app.models.ingredient import IngredientCategory
from app.schemas.ingredient import IngredientCategoryResponse

router = APIRouter()

@router.get("/", response_model=List[IngredientCategoryResponse])
async def read_categories(skip: int = 0, limit: int = 100, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(IngredientCategory).offset(skip).limit(limit))
    return result.scalars().all()
