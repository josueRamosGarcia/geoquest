from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    DATABASE_URL: str
    MONGODB_URI: str
    MONGODB_DB: str
    AMQP_URL: str
    JWT_SECRET: str
    JWT_EXPIRE_MIN: int = 1440
    GOOGLE_WEB_CLIENT_ID: str
    ADMIN_KEY: str
    CORS_ORIGINS: str
    ENV: str = "development"

    model_config = SettingsConfigDict(env_file=".env")

settings = Settings()
