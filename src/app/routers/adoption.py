from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List
from uuid import UUID

from app.database import get_db
from app.schemas.word import AdoptionDataResponse
from app.services.adoption import get_mock_adoption_data

router = APIRouter(prefix="/adoption", tags=["Adoption"])

@router.get("/{word_id}", response_model=List[AdoptionDataResponse])
async def word_adoption(word_id: UUID, db: AsyncSession = Depends(get_db)):
    # Fetch stub data
    data = await get_mock_adoption_data(word_id)
    return data
