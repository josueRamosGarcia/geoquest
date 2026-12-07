from pydantic import BaseModel, ConfigDict
from typing import List, Optional, Any, Dict
from uuid import UUID
from datetime import datetime

class GoogleAuthRequest(BaseModel):
    id_token: str

class UserResponse(BaseModel):
    id: UUID
    email: str
    display_name: str
    avatar_url: Optional[str] = None
    xp: int
    level: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)

class AuthResponse(BaseModel):
    access_token: str
    user: UserResponse

class UpdateUserRequest(BaseModel):
    display_name: Optional[str] = None

class CountryResponse(BaseModel):
    cca3: str
    cca2: str
    name_en: str
    name_es: str
    capital_en: Optional[str] = None
    region: str
    subregion: str
    population: int
    tier: int
    flag_png: str

class GameRequest(BaseModel):
    mode: str
    tier: Optional[int] = None
    region: Optional[str] = None

class GameAnswerRequest(BaseModel):
    index: int
    selected: int
    elapsed_ms: int

class FinishGameRequest(BaseModel):
    answers: List[GameAnswerRequest]

class GameResponse(BaseModel):
    id: UUID
    user_id: UUID
    mode: str
    tier: Optional[int]
    status: str
    score: Optional[int]
    correct_count: Optional[int]
    total_ms: Optional[int]
    questions: Any
    created_at: datetime
    finished_at: Optional[datetime]
    rewards_status: Optional[str] = None
    rewards: Optional[Dict[str, Any]] = None

class DuelRequest(BaseModel):
    tier: int

class JoinDuelRequest(BaseModel):
    code: str

class DuelResponse(BaseModel):
    id: UUID
    invite_code: str
    creator_id: UUID
    opponent_id: Optional[UUID]
    mode: str
    status: str
    winner_id: Optional[UUID]
    created_at: datetime
    expires_at: datetime

class RankingUserResponse(BaseModel):
    id: UUID
    display_name: str
    avatar_url: Optional[str]
    xp: int
    level: int

class RankingResponse(BaseModel):
    ranking: List[RankingUserResponse]
    me: RankingUserResponse

class AchievementResponse(BaseModel):
    code: str
    name: str
    description: str
    unlocked_at: Optional[datetime] = None
