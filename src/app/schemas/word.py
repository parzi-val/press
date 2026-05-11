from pydantic import BaseModel, Field
from typing import Optional, List
from uuid import UUID
from datetime import datetime
from app.models.word import WordStatus

class WordBase(BaseModel):
    word: str
    meaning: str
    motivation: str

class WordCreateDraft(BaseModel):
    word: Optional[str] = None
    meaning: str
    motivation: str

class WordDraftResponse(WordBase):
    validity_score: float
    suggested_corrections: List[str] = []
    semantic_overlaps: List[str] = []
    
class WordFinalize(BaseModel):
    word: str
    meaning: str
    motivation: str
    proceed_with_warnings: bool = False

class WordResponse(WordBase):
    id: UUID
    validity_score: float
    status: WordStatus
    anonymous: bool
    created_at: datetime
    
    class Config:
        from_attributes = True

class AdoptionDataResponse(BaseModel):
    word_id: UUID
    source: str
    count: int
    recorded_at: datetime
    
    class Config:
        from_attributes = True
