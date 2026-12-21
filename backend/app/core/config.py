from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")
    cors_origins: list[str] = ["http://localhost:3000"]
    database_url: str = ""
    direct_database_url: str = ""
    jwt_secret: str = ""
    redis_url: str = ""
    auth_ip_per_minute: int = Field(default=30, ge=1, le=120)
    auth_identity_per_minute: int = Field(default=8, ge=1, le=60)
