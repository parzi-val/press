import uuid
import enum
from sqlalchemy import Column, String, Float, Boolean, DateTime, func, Enum, Integer, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from app.database import Base

class WordStatus(enum.Enum):
    DRAFT = "draft"
    PUBLISHED = "published"
    REJECTED = "rejected"

class Word(Base):
    __tablename__ = "words"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    word = Column(String, index=True, nullable=False)
    meaning = Column(String, nullable=False)
    motivation = Column(String, nullable=False)
    validity_score = Column(Float, nullable=False, default=0.0)
    description_embedding_id = Column(String, nullable=True)
    status = Column(Enum(WordStatus), default=WordStatus.DRAFT)
    anonymous = Column(Boolean, default=True)
    fingerprint = Column(String, index=True, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class AdoptionDataPoint(Base):
    __tablename__ = "adoption_data"

    id = Column(Integer, primary_key=True, autoincrement=True)
    word_id = Column(UUID(as_uuid=True), ForeignKey("words.id"), nullable=False)
    source = Column(String, nullable=False)
    count = Column(Integer, nullable=False, default=0)
    recorded_at = Column(DateTime(timezone=True), server_default=func.now())
