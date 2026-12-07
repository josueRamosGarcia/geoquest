from fastapi import APIRouter, Depends, Header
from typing import List, Optional
from uuid import uuid4
from datetime import datetime, timezone
from app.schemas.schemas import (
    GoogleAuthRequest, AuthResponse, UserResponse, UpdateUserRequest,
    CountryResponse, GameRequest, FinishGameRequest, GameResponse,
    DuelRequest, JoinDuelRequest, DuelResponse, RankingResponse,
    RankingUserResponse, AchievementResponse
)

router = APIRouter()

# --- Health ---
@router.get("/health", tags=["System"], summary="Health check")
def health_check():
    """Returns the status of PG/Mongo/AMQP (mocked for P0)"""
    return {"status": "ok", "postgres": "ok", "mongo": "ok", "amqp": "ok"}

# --- Auth ---
@router.post("/auth/google", response_model=AuthResponse, tags=["Auth"], summary="Authenticate with Google")
def auth_google(request: GoogleAuthRequest):
    """Exchanges a Google ID token for an API access token."""
    user = UserResponse(
        id=uuid4(), email="demo@example.com", display_name="Demo User",
        avatar_url="https://example.com/avatar.png", xp=100, level=2,
        created_at=datetime.now(timezone.utc)
    )
    return AuthResponse(access_token="mock_jwt_token", user=user)

# --- User ---
@router.get("/me", response_model=UserResponse, tags=["User"], summary="Get current user")
def get_me():
    return UserResponse(
        id=uuid4(), email="demo@example.com", display_name="Demo User",
        avatar_url="https://example.com/avatar.png", xp=100, level=2,
        created_at=datetime.now(timezone.utc)
    )

@router.patch("/me", response_model=UserResponse, tags=["User"], summary="Update current user")
def update_me(req: UpdateUserRequest):
    return UserResponse(
        id=uuid4(), email="demo@example.com", display_name=req.display_name or "Demo User",
        avatar_url="https://example.com/avatar.png", xp=100, level=2,
        created_at=datetime.now(timezone.utc)
    )

# --- Countries ---
@router.get("/countries", response_model=List[CountryResponse], tags=["Countries"], summary="Get all countries")
def get_countries(region: Optional[str] = None, tier: Optional[int] = None):
    return [
        CountryResponse(
            cca3="MEX", cca2="MX", name_en="Mexico", name_es="México",
            capital_en="Mexico City", region="Americas", subregion="North America",
            population=128932753, tier=1, flag_png="https://flagcdn.com/w320/mx.png"
        )
    ]

@router.post("/admin/countries/sync", tags=["Admin"], summary="Sync countries from REST API")
def sync_countries(x_admin_key: str = Header(...)):
    return {"message": "Sync triggered"}

# --- Games ---
@router.post("/games", response_model=GameResponse, tags=["Games"], summary="Create a new game")
def create_game(req: GameRequest):
    return GameResponse(
        id=uuid4(), user_id=uuid4(), mode=req.mode, tier=req.tier,
        status="active", score=None, correct_count=None, total_ms=None,
        questions=[], created_at=datetime.now(timezone.utc), finished_at=None
    )

@router.get("/games/{id}", response_model=GameResponse, tags=["Games"], summary="Get game status")
def get_game(id: str):
    return GameResponse(
        id=uuid4(), user_id=uuid4(), mode="FLAGS", tier=1,
        status="finished", score=500, correct_count=5, total_ms=25000,
        questions=[], created_at=datetime.now(timezone.utc), finished_at=datetime.now(timezone.utc),
        rewards_status="done", rewards={"xp_gained": 70, "new_level": 2, "achievements": []}
    )

@router.post("/games/{id}/finish", response_model=GameResponse, tags=["Games"], summary="Finish a game")
def finish_game(id: str, req: FinishGameRequest):
    return GameResponse(
        id=uuid4(), user_id=uuid4(), mode="FLAGS", tier=1,
        status="finished", score=800, correct_count=8, total_ms=20000,
        questions=[], created_at=datetime.now(timezone.utc), finished_at=datetime.now(timezone.utc),
        rewards_status="pending", rewards=None
    )

@router.get("/games", response_model=List[GameResponse], tags=["Games"], summary="Get game history")
def get_games():
    return []

# --- Daily ---
@router.get("/daily", response_model=GameResponse, tags=["Daily"], summary="Get daily game")
def get_daily():
    return GameResponse(
        id=uuid4(), user_id=uuid4(), mode="DAILY", tier=None,
        status="active", score=None, correct_count=None, total_ms=None,
        questions=[], created_at=datetime.now(timezone.utc), finished_at=None
    )

# --- Duels ---
@router.post("/duels", response_model=DuelResponse, tags=["Duels"], summary="Create a duel")
def create_duel(req: DuelRequest):
    return DuelResponse(
        id=uuid4(), invite_code="ABCDEF", creator_id=uuid4(), opponent_id=None,
        mode="DUEL", status="waiting", winner_id=None,
        created_at=datetime.now(timezone.utc), expires_at=datetime.now(timezone.utc)
    )

@router.post("/duels/join", response_model=DuelResponse, tags=["Duels"], summary="Join a duel")
def join_duel(req: JoinDuelRequest):
    return DuelResponse(
        id=uuid4(), invite_code=req.code, creator_id=uuid4(), opponent_id=uuid4(),
        mode="DUEL", status="active", winner_id=None,
        created_at=datetime.now(timezone.utc), expires_at=datetime.now(timezone.utc)
    )

@router.get("/duels", response_model=List[DuelResponse], tags=["Duels"], summary="Get duels")
def get_duels():
    return []

@router.get("/duels/{id}", response_model=DuelResponse, tags=["Duels"], summary="Get duel by ID")
def get_duel(id: str):
    return DuelResponse(
        id=uuid4(), invite_code="ABCDEF", creator_id=uuid4(), opponent_id=uuid4(),
        mode="DUEL", status="finished", winner_id=uuid4(),
        created_at=datetime.now(timezone.utc), expires_at=datetime.now(timezone.utc)
    )

@router.post("/duels/{id}/play", response_model=GameResponse, tags=["Duels"], summary="Play a duel")
def play_duel(id: str):
    return GameResponse(
        id=uuid4(), user_id=uuid4(), mode="DUEL", tier=None,
        status="active", score=None, correct_count=None, total_ms=None,
        questions=[], created_at=datetime.now(timezone.utc), finished_at=None
    )

# --- Ranking ---
@router.get("/ranking", response_model=RankingResponse, tags=["Ranking"], summary="Get ranking")
def get_ranking(scope: str = "global", limit: int = 50):
    me = RankingUserResponse(id=uuid4(), display_name="Demo User", avatar_url=None, xp=500, level=3)
    return RankingResponse(ranking=[me], me=me)

# --- Achievements / Review ---
@router.get("/achievements", response_model=List[AchievementResponse], tags=["Achievements"], summary="Get achievements")
def get_achievements():
    return [
        AchievementResponse(code="FIRST_GAME", name="First Game", description="Play your first game", unlocked_at=datetime.now(timezone.utc))
    ]

@router.get("/review/weakest", response_model=GameResponse, tags=["Review"], summary="Get review game")
def get_weakest():
    return GameResponse(
        id=uuid4(), user_id=uuid4(), mode="REVIEW", tier=None,
        status="active", score=None, correct_count=None, total_ms=None,
        questions=[], created_at=datetime.now(timezone.utc), finished_at=None
    )
