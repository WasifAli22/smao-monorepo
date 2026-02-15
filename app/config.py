"""
SMAO - FastAPI Application Configuration
"""

from pydantic_settings import BaseSettings
from pydantic import Field
from functools import lru_cache
from typing import List, Optional


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    # App
    app_name: str = "SMAO"
    debug: bool = False
    secret_key: str = Field(default="change-me-in-production")
    
    # Database
    database_url: str = Field(
        default="postgresql+asyncpg://smao:smao@localhost:5432/smao"
    )
    
    # Redis
    redis_url: str = Field(default="redis://localhost:6379/0")
    
    # AI Services (FREE options first!)
    groq_api_key: str = Field(default="")  # FREE - Llama 3.3
    gemini_api_key: str = Field(default="")  # FREE tier
    anthropic_api_key: str = Field(default="")  # Paid
    openai_api_key: str = Field(default="")  # Paid
    replicate_api_token: str = Field(default="")  # Paid (images)
    
    # Twitter
    twitter_api_key: str = Field(default="")
    twitter_api_secret: str = Field(default="")
    twitter_access_token: str = Field(default="")
    twitter_access_secret: str = Field(default="")
    twitter_bearer_token: str = Field(default="")
    
    # LinkedIn
    linkedin_client_id: str = Field(default="")
    linkedin_client_secret: str = Field(default="")
    linkedin_access_token: str = Field(default="")
    linkedin_person_id: str = Field(default="")
    
    # Telegram
    telegram_bot_token: str = Field(default="")
    telegram_admin_ids: str = Field(default="")
    
    @property
    def admin_ids(self) -> List[int]:
        """Parse comma-separated admin IDs into list."""
        if not self.telegram_admin_ids:
            return []
        return [int(id.strip()) for id in self.telegram_admin_ids.split(",") if id.strip()]
    
    @property
    def has_ai_provider(self) -> bool:
        """Check if any AI provider is configured."""
        return bool(
            self.groq_api_key or 
            self.gemini_api_key or 
            self.anthropic_api_key or 
            self.openai_api_key
        )
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        extra = "ignore"  # Ignore extra env vars


@lru_cache()
def get_settings() -> Settings:
    """Cached settings instance."""
    return Settings()
