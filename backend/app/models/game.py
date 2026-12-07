from sqlalchemy import Column, String, Integer, DateTime, func, ForeignKey, UniqueConstraint, Index, Date
from sqlalchemy.dialects.postgresql import UUID, JSONB
import uuid
from .base import Base

class Game(Base):
    __tablename__ = 'games'

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey('users.id'), nullable=False)
    mode = Column(String, nullable=False)
    tier = Column(Integer, nullable=True)
    questions = Column(JSONB, nullable=False, default=list)
    answers = Column(JSONB, nullable=True)
    status = Column(String, nullable=False) # pending, finished
    score = Column(Integer, nullable=True)
    correct_count = Column(Integer, nullable=True)
    total_ms = Column(Integer, nullable=True)
    daily_date = Column(Date, nullable=True)
    duel_id = Column(UUID(as_uuid=True), ForeignKey('duels.id'), nullable=True)
    rewards = Column(JSONB, nullable=True)
    rewards_status = Column(String, nullable=True) # pending, done
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    finished_at = Column(DateTime(timezone=True), nullable=True)

    __table_args__ = (
        UniqueConstraint('user_id', 'daily_date', name='uq_user_daily_date'),
        Index('ix_games_user_finished', 'user_id', 'finished_at'),
        Index('ix_games_score', 'score'),
    )
