from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    APP_NAME: str = "FIRE Planning API"
    VERSION: str = "1.0.0"
    ALLOWED_ORIGINS: list[str] = ["*"]
    ANTHROPIC_API_KEY: str | None = None
    ANTHROPIC_MODEL: str = "claude-3-5-sonnet-20241022"

    class Config:
        env_file = ".env"


settings = Settings()
