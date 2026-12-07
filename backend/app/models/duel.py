from sqlalchemy import Column, String, DateTime, func, ForeignKey
from sqlalchemy.dialects.postgresql import UUID, JSONB
import uuid
from .base import Base

class Duel(Base):
    __tablename__ = 'duels'

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    invite_code = Column(String(6), unique=True, nullable=False)
    creator_id = Column(UUID(as_uuid=True), ForeignKey('users.id'), nullable=False)
    opponent_id = Column(UUID(as_uuid=True), ForeignKey('users.id'), nullable=True)
    mode = Column(String, nullable=False)
    questions = Column(JSONB, nullable=False, default=list)
    status = Column(String, nullable=False) # waiting, active, finished, expired
    winner_id = Column(UUID(as_uuid=True), ForeignKey('users.id'), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    expires_at = Column(DateTime(timezone=True), nullable=False)
