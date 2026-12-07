from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.routers import router

app = FastAPI(
    title="GeoQuest API",
    description="API para GeoQuest: Juego de trivia geográfica con aprendizaje adaptativo y duelos.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # Should be loaded from CORS_ORIGINS env in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router)
