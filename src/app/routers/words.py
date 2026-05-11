from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List
from uuid import UUID

from app.database import get_db
from app.schemas.word import WordDraftResponse, WordCreateDraft, WordFinalize, WordResponse
from app.models.word import Word, WordStatus
from app.services.phonotactic import get_phonotactic_score
from app.services.semantic import SemanticChecker

router = APIRouter(prefix="/words", tags=["Words"])

async def check_fingerprint_rate_limit(fingerprint: str):
    # TODO: Implement Redis rate limiting logic (max N per 24h)
    pass

@router.post("/draft", response_model=WordDraftResponse)
async def draft_word(draft: WordCreateDraft, db: AsyncSession = Depends(get_db)):
    """Step 2 & 3: Compute Phonotactic score and check semantic overlaps"""
    score, corrections = await get_phonotactic_score(draft.word if draft.word else "")
    semantic = SemanticChecker()
    overlaps = await semantic.check_overlaps(draft.meaning, draft.motivation)
    
    return WordDraftResponse(
        word=draft.word or "",
        meaning=draft.meaning,
        motivation=draft.motivation,
        validity_score=score,
        suggested_corrections=corrections,
        semantic_overlaps=overlaps
    )

@router.post("/", response_model=WordResponse)
async def submit_word(
    word_in: WordFinalize, 
    fingerprint: str = "anon-device", 
    db: AsyncSession = Depends(get_db)
):
    """Step 5: Final Submission"""
    await check_fingerprint_rate_limit(fingerprint)
    
    # Calculate score again for safety
    score, _ = await get_phonotactic_score(word_in.word)
    
    new_word = Word(
        word=word_in.word,
        meaning=word_in.meaning,
        motivation=word_in.motivation,
        validity_score=score,
        status=WordStatus.PUBLISHED,
        fingerprint=fingerprint
    )
    db.add(new_word)
    await db.commit()
    await db.refresh(new_word)
    
    return new_word

@router.get("/", response_model=List[WordResponse])
async def list_words(db: AsyncSession = Depends(get_db)):
    # TODO: Implement basic query
    return []

@router.get("/{id}", response_model=WordResponse)
async def get_word(id: UUID, db: AsyncSession = Depends(get_db)):
    # TODO: Implement getter
    raise HTTPException(status_code=404, detail="Word not found")
