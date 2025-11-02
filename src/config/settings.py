"""
Global Settings Management

Clean, environment-based configuration with validation
"""

import os
from typing import Optional, List
from pathlib import Path
from dotenv import load_dotenv

try:
    from pydantic_settings import BaseSettings
    from pydantic import Field, field_validator
except ImportError:
    from pydantic import BaseSettings, Field, validator as field_validator


# Load environment variables
load_dotenv()


class Settings(BaseSettings):
    """
    Application settings with environment variable support

    All settings can be overridden via .env file
    """

    # ==========================================
    # ENVIRONMENT
    # ==========================================
    ENV: str = Field(default="development", env="ENV")
    DEBUG: bool = Field(default=True, env="DEBUG")
    LOG_LEVEL: str = Field(default="INFO", env="LOG_LEVEL")

    # ==========================================
    # DATABASE
    # ==========================================
    DATABASE_URL: str = Field(
        default="sqlite:///xhumans.db",
        env="DATABASE_URL"
    )

    # ==========================================
    # REDIS QUEUE
    # ==========================================
    REDIS_URL: str = Field(
        default="redis://localhost:6379",
        env="REDIS_URL"
    )
    REDIS_DB: int = Field(default=0, env="REDIS_DB")

    # ==========================================
    # SERP DISCOVERY
    # ==========================================
    SERP_THROTTLE_MS: int = Field(default=500, env="SERP_THROTTLE_MS")
    SEARCH_ENGINE: str = Field(default="google", env="SEARCH_ENGINE")
    USER_AGENT: str = Field(
        default="Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36",
        env="USER_AGENT"
    )

    # ==========================================
    # PROXY ROTATION
    # ==========================================
    PROXY_ENABLED: bool = Field(default=True, env="PROXY_ENABLED")
    PROXY_PROVIDER: str = Field(default="brightdata", env="PROXY_PROVIDER")

    # Bright Data configuration
    BRIGHTDATA_USERNAME: Optional[str] = Field(default=None, env="BRIGHTDATA_USERNAME")
    BRIGHTDATA_PASSWORD: Optional[str] = Field(default=None, env="BRIGHTDATA_PASSWORD")
    BRIGHTDATA_HOST: str = Field(default="brd.superproxy.io", env="BRIGHTDATA_HOST")
    BRIGHTDATA_PORT: int = Field(default=22225, env="BRIGHTDATA_PORT")

    # Fallback proxies
    FREE_PROXY_LIST_URL: str = Field(
        default="https://www.proxy-list.download/api/v1/get?type=http",
        env="FREE_PROXY_LIST_URL"
    )
    PROXY_ROTATION_STRATEGY: str = Field(default="round_robin", env="PROXY_ROTATION_STRATEGY")
    PROXY_MAX_RETRIES: int = Field(default=3, env="PROXY_MAX_RETRIES")
    PROXY_TIMEOUT: int = Field(default=10, env="PROXY_TIMEOUT")

    # ==========================================
    # AI SERVICE ROUTER
    # ==========================================
    AI_PROVIDER: str = Field(default="gemini", env="AI_PROVIDER")
    AI_FALLBACK_ENABLED: bool = Field(default=True, env="AI_FALLBACK_ENABLED")
    AI_FALLBACK_PROVIDERS: List[str] = Field(default_factory=lambda: ["openai", "anthropic"], env="AI_FALLBACK_PROVIDERS")

    # Gemini
    GEMINI_API_KEY: Optional[str] = Field(default=None, env="GEMINI_API_KEY")
    GEMINI_MODEL: str = Field(default="gemini-1.5-flash", env="GEMINI_MODEL")
    GEMINI_TEMPERATURE: float = Field(default=0.7, env="GEMINI_TEMPERATURE")
    GEMINI_MAX_TOKENS: int = Field(default=2500, env="GEMINI_MAX_TOKENS")

    # OpenAI
    OPENAI_API_KEY: Optional[str] = Field(default=None, env="OPENAI_API_KEY")
    OPENAI_MODEL: str = Field(default="gpt-4-turbo-preview", env="OPENAI_MODEL")
    OPENAI_TEMPERATURE: float = Field(default=0.7, env="OPENAI_TEMPERATURE")
    OPENAI_MAX_TOKENS: int = Field(default=2500, env="OPENAI_MAX_TOKENS")

    # Anthropic
    ANTHROPIC_API_KEY: Optional[str] = Field(default=None, env="ANTHROPIC_API_KEY")
    ANTHROPIC_MODEL: str = Field(default="claude-3-sonnet-20240229", env="ANTHROPIC_MODEL")
    ANTHROPIC_TEMPERATURE: float = Field(default=0.7, env="ANTHROPIC_TEMPERATURE")
    ANTHROPIC_MAX_TOKENS: int = Field(default=2500, env="ANTHROPIC_MAX_TOKENS")

    # ==========================================
    # IMAGE GENERATION
    # ==========================================
    IMAGE_PROVIDER: str = Field(default="gemini", env="IMAGE_PROVIDER")
    GEMINI_IMAGE_MODEL: str = Field(default="imagen-3.0-generate-001", env="GEMINI_IMAGE_MODEL")
    IMAGE_SIZE: str = Field(default="1200x675", env="IMAGE_SIZE")
    IMAGE_QUALITY: str = Field(default="hd", env="IMAGE_QUALITY")

    # ==========================================
    # WORDPRESS
    # ==========================================
    WORDPRESS_SITE_URL: Optional[str] = Field(default=None, env="WORDPRESS_SITE_URL")
    WORDPRESS_USERNAME: Optional[str] = Field(default=None, env="WORDPRESS_USERNAME")
    WORDPRESS_APP_PASSWORD: Optional[str] = Field(default=None, env="WORDPRESS_APP_PASSWORD")
    WORDPRESS_CATEGORY_ID: int = Field(default=1, env="WORDPRESS_CATEGORY_ID")
    WORDPRESS_DEFAULT_STATUS: str = Field(default="draft", env="WORDPRESS_DEFAULT_STATUS")
    WORDPRESS_AUTO_PUBLISH: bool = Field(default=False, env="WORDPRESS_AUTO_PUBLISH")

    # ==========================================
    # SCHEDULING
    # ==========================================
    PUBLISHING_ENABLED: bool = Field(default=True, env="PUBLISHING_ENABLED")
    PUBLISHING_HOUR: int = Field(default=9, env="PUBLISHING_HOUR")
    PUBLISHING_MINUTE: int = Field(default=0, env="PUBLISHING_MINUTE")
    PUBLISHING_TIMEZONE: str = Field(default="Asia/Makassar", env="PUBLISHING_TIMEZONE")
    ARTICLES_PER_DAY: int = Field(default=1, env="ARTICLES_PER_DAY")

    # ==========================================
    # PERFORMANCE
    # ==========================================
    WORKERS_DISCOVERY: int = Field(default=2, env="WORKERS_DISCOVERY")
    WORKERS_SERP: int = Field(default=3, env="WORKERS_SERP")
    WORKERS_TONE: int = Field(default=2, env="WORKERS_TONE")
    WORKERS_CONTENT: int = Field(default=2, env="WORKERS_CONTENT")
    WORKERS_IMAGE: int = Field(default=2, env="WORKERS_IMAGE")
    WORKERS_PUBLISH: int = Field(default=1, env="WORKERS_PUBLISH")

    TIMEOUT_DISCOVERY: int = Field(default=600, env="TIMEOUT_DISCOVERY")
    TIMEOUT_SERP: int = Field(default=300, env="TIMEOUT_SERP")
    TIMEOUT_TONE: int = Field(default=120, env="TIMEOUT_TONE")
    TIMEOUT_CONTENT: int = Field(default=180, env="TIMEOUT_CONTENT")
    TIMEOUT_IMAGE: int = Field(default=120, env="TIMEOUT_IMAGE")
    TIMEOUT_PUBLISH: int = Field(default=60, env="TIMEOUT_PUBLISH")

    RATE_LIMIT_SERP: int = Field(default=10, env="RATE_LIMIT_SERP")
    RATE_LIMIT_AI: int = Field(default=20, env="RATE_LIMIT_AI")
    RATE_LIMIT_IMAGE: int = Field(default=5, env="RATE_LIMIT_IMAGE")

    # ==========================================
    # FEATURE FLAGS
    # ==========================================
    ENABLE_SCHEMA_SCRAPING: bool = Field(default=True, env="ENABLE_SCHEMA_SCRAPING")
    ENABLE_TONE_DETECTION: bool = Field(default=True, env="ENABLE_TONE_DETECTION")
    ENABLE_IMAGE_GENERATION: bool = Field(default=True, env="ENABLE_IMAGE_GENERATION")
    ENABLE_AUTO_PUBLISHING: bool = Field(default=False, env="ENABLE_AUTO_PUBLISHING")
    ENABLE_CLUSTERING: bool = Field(default=True, env="ENABLE_CLUSTERING")

    # ==========================================
    # MONITORING
    # ==========================================
    SENTRY_DSN: Optional[str] = Field(default=None, env="SENTRY_DSN")
    ENABLE_METRICS: bool = Field(default=True, env="ENABLE_METRICS")
    METRICS_PORT: int = Field(default=9090, env="METRICS_PORT")

    @field_validator("AI_FALLBACK_PROVIDERS", mode='before')
    @classmethod
    def parse_fallback_providers(cls, v):
        """Parse comma-separated fallback providers"""
        if isinstance(v, str):
            return [p.strip() for p in v.split(",") if p.strip()]
        return v

    @property
    def is_production(self) -> bool:
        """Check if running in production"""
        return self.ENV.lower() == "production"

    @property
    def is_development(self) -> bool:
        """Check if running in development"""
        return self.ENV.lower() == "development"

    def get_proxy_url(self) -> Optional[str]:
        """
        Get configured proxy URL for Bright Data

        Returns:
            Formatted proxy URL or None if not configured
        """
        if not self.PROXY_ENABLED:
            return None

        if self.PROXY_PROVIDER == "brightdata":
            if self.BRIGHTDATA_USERNAME and self.BRIGHTDATA_PASSWORD:
                return (
                    f"http://{self.BRIGHTDATA_USERNAME}:{self.BRIGHTDATA_PASSWORD}"
                    f"@{self.BRIGHTDATA_HOST}:{self.BRIGHTDATA_PORT}"
                )

        return None

    def get_ai_fallback_order(self) -> List[str]:
        """
        Get ordered list of AI providers (primary + fallbacks)

        Returns:
            List of provider names in order of preference
        """
        providers = [self.AI_PROVIDER]

        if self.AI_FALLBACK_ENABLED and self.AI_FALLBACK_PROVIDERS:
            fallbacks = (
                self.AI_FALLBACK_PROVIDERS
                if isinstance(self.AI_FALLBACK_PROVIDERS, list)
                else self.AI_FALLBACK_PROVIDERS.split(",")
            )
            providers.extend([p.strip() for p in fallbacks if p.strip()])

        return providers

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False


# Global settings instance
settings = Settings()
