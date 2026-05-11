from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List

from app.database import get_db
from app.schemas.word import WordResponse

router = APIRouter(prefix="/discovery", tags=["Discovery"])

@router.get("/", response_model=List[WordResponse])
async def discover_words(db: AsyncSession = Depends(get_db)):
    # TODO: Implement basic discovery logic
    return []

@router.get("/trending", response_model=List[WordResponse])
async def trending_words(db: AsyncSession = Depends(get_db)):
    # TODO: Implement trending logic
    return []
