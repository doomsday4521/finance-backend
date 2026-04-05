from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    APP_NAME: str = "Finance Dashboard API"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = True
    DATABASE_URL: str = "sqlite:///./finance.db"
    RATE_LIMIT: str = "10/minute"

    class Config:
        env_file = ".env"

settings = Settings()