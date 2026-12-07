from fastapi import APIRouter, Depends, Header, HTTPException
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

from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.security import verify_google_token, create_access_token, get_current_user
from app.models.user import User

from app.models.country import Country
from app.core.config import settings

# --- Health ---
@router.get("/health", tags=["System"], summary="Health check")
def health_check():
    """Returns the status of PG/Mongo/AMQP (mocked for P0)"""
    return {"status": "ok", "postgres": "ok", "mongo": "ok", "amqp": "ok"}

# --- Auth ---
@router.post("/auth/google", response_model=AuthResponse, tags=["Auth"], summary="Authenticate with Google")
def auth_google(request: GoogleAuthRequest, db: Session = Depends(get_db)):
    """Exchanges a Google ID token for an API access token."""
    idinfo = verify_google_token(request.id_token)
    google_sub = idinfo['sub']
    email = idinfo['email']
    display_name = idinfo.get('name', 'User')
    avatar_url = idinfo.get('picture')

    user = db.query(User).filter(User.google_sub == google_sub).first()
    if not user:
        user = User(
            google_sub=google_sub,
            email=email,
            display_name=display_name,
            avatar_url=avatar_url
        )
        db.add(user)
        db.commit()
        db.refresh(user)

    access_token = create_access_token(data={"sub": str(user.id)})
    return AuthResponse(access_token=access_token, user=user)

# --- User ---
@router.get("/me", response_model=UserResponse, tags=["User"], summary="Get current user")
def get_me(current_user: User = Depends(get_current_user)):
    return current_user

@router.patch("/me", response_model=UserResponse, tags=["User"], summary="Update current user")
def update_me(req: UpdateUserRequest, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    if req.display_name:
        current_user.display_name = req.display_name
    db.commit()
    db.refresh(current_user)
    return current_user

# --- Countries ---
@router.get("/countries", response_model=List[CountryResponse], tags=["Countries"], summary="Get all countries")
def get_countries(region: Optional[str] = None, tier: Optional[int] = None, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    query = db.query(Country)
    if region:
        query = query.filter(Country.region == region)
    if tier:
        query = query.filter(Country.tier == tier)
    return query.all()

@router.post("/admin/countries/sync", tags=["Admin"], summary="Sync countries from REST API")
def sync_countries(x_admin_key: str = Header(...), db: Session = Depends(get_db)):
    if x_admin_key != settings.ADMIN_KEY:
        raise HTTPException(status_code=403, detail="Invalid admin key")

    import sys
    import os
    scripts_dir = os.path.join(os.path.dirname(__file__), "../../scripts")
    sys.path.append(scripts_dir)
    try:
        from sync_countries import fetch_and_sync_countries
        # the script has its own db session, let's just run it or we should refactor it.
        # to avoid complexity, we can just call it via sub-process or import it.
        import subprocess
        subprocess.run(["python", os.path.join(scripts_dir, "sync_countries.py")], check=True)
        return {"message": "Sync triggered successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Sync failed: {str(e)}")

# --- Games ---
@router.post("/games", response_model=GameResponse, tags=["Games"], summary="Create a new game")
def create_game(req: GameRequest, current_user: User = Depends(get_current_user)):
    return GameResponse(
        id=uuid4(), user_id=current_user.id, mode=req.mode, tier=req.tier,
        status="active", score=None, correct_count=None, total_ms=None,
        questions=[], created_at=datetime.now(timezone.utc), finished_at=None
    )

@router.get("/games/{id}", response_model=GameResponse, tags=["Games"], summary="Get game status")
def get_game(id: str, current_user: User = Depends(get_current_user)):
    return GameResponse(
        id=uuid4(), user_id=current_user.id, mode="FLAGS", tier=1,
        status="finished", score=500, correct_count=5, total_ms=25000,
        questions=[], created_at=datetime.now(timezone.utc), finished_at=datetime.now(timezone.utc),
        rewards_status="done", rewards={"xp_gained": 70, "new_level": 2, "achievements": []}
    )

@router.post("/games/{id}/finish", response_model=GameResponse, tags=["Games"], summary="Finish a game")
def finish_game(id: str, req: FinishGameRequest, current_user: User = Depends(get_current_user)):
    return GameResponse(
        id=uuid4(), user_id=current_user.id, mode="FLAGS", tier=1,
        status="finished", score=800, correct_count=8, total_ms=20000,
        questions=[], created_at=datetime.now(timezone.utc), finished_at=datetime.now(timezone.utc),
        rewards_status="pending", rewards=None
    )

@router.get("/games", response_model=List[GameResponse], tags=["Games"], summary="Get game history")
def get_games(current_user: User = Depends(get_current_user)):
    return []

# --- Daily ---
@router.get("/daily", response_model=GameResponse, tags=["Daily"], summary="Get daily game")
def get_daily(current_user: User = Depends(get_current_user)):
    return GameResponse(
        id=uuid4(), user_id=current_user.id, mode="DAILY", tier=None,
        status="active", score=None, correct_count=None, total_ms=None,
        questions=[], created_at=datetime.now(timezone.utc), finished_at=None
    )

# --- Duels ---
@router.post("/duels", response_model=DuelResponse, tags=["Duels"], summary="Create a duel")
def create_duel(req: DuelRequest, current_user: User = Depends(get_current_user)):
    return DuelResponse(
        id=uuid4(), invite_code="ABCDEF", creator_id=current_user.id, opponent_id=None,
        mode="DUEL", status="waiting", winner_id=None,
        created_at=datetime.now(timezone.utc), expires_at=datetime.now(timezone.utc)
    )

@router.post("/duels/join", response_model=DuelResponse, tags=["Duels"], summary="Join a duel")
def join_duel(req: JoinDuelRequest, current_user: User = Depends(get_current_user)):
    return DuelResponse(
        id=uuid4(), invite_code=req.code, creator_id=uuid4(), opponent_id=current_user.id,
        mode="DUEL", status="active", winner_id=None,
        created_at=datetime.now(timezone.utc), expires_at=datetime.now(timezone.utc)
    )

@router.get("/duels", response_model=List[DuelResponse], tags=["Duels"], summary="Get duels")
def get_duels(current_user: User = Depends(get_current_user)):
    return []

@router.get("/duels/{id}", response_model=DuelResponse, tags=["Duels"], summary="Get duel by ID")
def get_duel(id: str, current_user: User = Depends(get_current_user)):
    return DuelResponse(
        id=uuid4(), invite_code="ABCDEF", creator_id=uuid4(), opponent_id=current_user.id,
        mode="DUEL", status="finished", winner_id=uuid4(),
        created_at=datetime.now(timezone.utc), expires_at=datetime.now(timezone.utc)
    )

@router.post("/duels/{id}/play", response_model=GameResponse, tags=["Duels"], summary="Play a duel")
def play_duel(id: str, current_user: User = Depends(get_current_user)):
    return GameResponse(
        id=uuid4(), user_id=current_user.id, mode="DUEL", tier=None,
        status="active", score=None, correct_count=None, total_ms=None,
        questions=[], created_at=datetime.now(timezone.utc), finished_at=None
    )

# --- Ranking ---
@router.get("/ranking", response_model=RankingResponse, tags=["Ranking"], summary="Get ranking")
def get_ranking(scope: str = "global", limit: int = 50, current_user: User = Depends(get_current_user)):
    me = RankingUserResponse(id=current_user.id, display_name=current_user.display_name, avatar_url=current_user.avatar_url, xp=current_user.xp, level=current_user.level)
    return RankingResponse(ranking=[me], me=me)

# --- Achievements / Review ---
@router.get("/achievements", response_model=List[AchievementResponse], tags=["Achievements"], summary="Get achievements")
def get_achievements(current_user: User = Depends(get_current_user)):
    return [
        AchievementResponse(code="FIRST_GAME", name="First Game", description="Play your first game", unlocked_at=datetime.now(timezone.utc))
    ]

@router.get("/review/weakest", response_model=GameResponse, tags=["Review"], summary="Get review game")
def get_weakest(current_user: User = Depends(get_current_user)):
    return GameResponse(
        id=uuid4(), user_id=current_user.id, mode="REVIEW", tier=None,
        status="active", score=None, correct_count=None, total_ms=None,
        questions=[], created_at=datetime.now(timezone.utc), finished_at=None
    )
