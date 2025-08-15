"""
Configuration management for MTG Master Suite Backend.

Uses Pydantic Settings for environment variable management
and configuration validation.
"""

import os
from functools import lru_cache
from typing import Optional
from pydantic_settings import BaseSettings
from pydantic import Field

class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    # Application Configuration
    app_name: str = Field(default="MTG Master Suite", description="Application name")
    app_version: str = Field(default="0.1.0", description="Application version")
    
    # Server Configuration
    host: str = Field(default="127.0.0.1", description="Server host")
    port: int = Field(default=8000, description="Server port")
    debug: bool = Field(default=False, description="Debug mode")
    
    # Database Configuration
    database_url: str = Field(default="sqlite:///./data/mtg_master.db", description="Database URL")
    database_echo: bool = Field(default=False, description="Echo SQL queries")
    
    # API Keys
    openai_api_key: Optional[str] = Field(default=None, description="OpenAI API key")
    anthropic_api_key: Optional[str] = Field(default=None, description="Anthropic API key")
    scryfall_api_base: str = Field(default="https://api.scryfall.com", description="Scryfall API base URL")
    
    # AI Configuration
    default_llm_provider: str = Field(default="openai", description="Default LLM provider")
    max_tokens_per_request: int = Field(default=2000, description="Max tokens per AI request")
    conversation_history_limit: int = Field(default=50, description="Max conversation history")
    ai_response_timeout: int = Field(default=30, description="AI response timeout in seconds")
    
    # Cache Configuration
    cache_size: int = Field(default=1000, description="Cache size for cards")
    max_search_results: int = Field(default=500, description="Max search results")
    card_image_cache_size: int = Field(default=500, description="Card image cache size")
    
    # Background Tasks
    price_update_interval: int = Field(default=3600, description="Price update interval in seconds")
    database_backup_interval: int = Field(default=86400, description="Database backup interval in seconds")
    
    # Security
    secret_key: str = Field(default="dev-secret-key-change-in-production", description="Secret key for JWT")
    access_token_expire_minutes: int = Field(default=30, description="Access token expiration")
    
    class Config:
        env_file = ".env"
        case_sensitive = False
        extra = "ignore"

@lru_cache()
def get_settings() -> Settings:
    """Get cached application settings."""
    return Settings()

# Convenience function to check if AI is configured
def is_ai_configured() -> bool:
    """Check if any AI provider is configured."""
    settings = get_settings()
    return bool(settings.openai_api_key or settings.anthropic_api_key)

# Convenience function to get the active AI provider
def get_ai_provider() -> Optional[str]:
    """Get the configured AI provider."""
    settings = get_settings()
    
    if settings.default_llm_provider == "openai" and settings.openai_api_key:
        return "openai"
    elif settings.default_llm_provider == "anthropic" and settings.anthropic_api_key:
        return "anthropic"
    elif settings.openai_api_key:
        return "openai"
    elif settings.anthropic_api_key:
        return "anthropic"
    else:
        return None
