from pydantic_settings import BaseSettings
from typing import List


class Settings(BaseSettings):
    atproto_service_url: str = "https://bsky.social"
    lastfm_api_key: str
    lastfm_api_secret: str
    lastfm_redirect_uri: str
    jwt_secret_key: str
    jwt_algorithm: str = "HS256"
    jwt_expiration_hours: int = 24
    database_url: str = "sqlite:///./finalsky.db"
    cors_origins: str = "http://localhost:3000,http://localhost:5173"

    @property
    def cors_origins_list(self) -> List[str]:
        """Get CORS origins as a list from comma-separated string"""
        return [origin.strip() for origin in self.cors_origins.split(',') if origin.strip()]

    class Config:
        env_file = ".env"
        case_sensitive = False


settings = Settings()
