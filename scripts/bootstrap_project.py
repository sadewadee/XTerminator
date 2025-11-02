"""
Project Bootstrap Script

Generates all required files and directories for the XHumans system
Run this to initialize the complete project structure
"""

import os
from pathlib import Path

# Project root
ROOT_DIR = Path(__file__).parent.parent

# File templates
FILES_TO_CREATE = {
    # Database
    "src/database/connection.py": '''"""Database connection and session management"""

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.ext.declarative import declarative_base
from src.config.settings import settings

# Create engine
engine = create_engine(
    settings.DATABASE_URL,
    connect_args={"check_same_thread": False} if "sqlite" in settings.DATABASE_URL else {},
    echo=settings.DEBUG,
)

# Session factory
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base class for models
Base = declarative_base()


def get_db() -> Session:
    """
    Get database session

    Usage:
        with get_db() as db:
            db.query(Model).all()
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    """Initialize database (create all tables)"""
    from src.database.models import Base
    Base.metadata.create_all(bind=engine)
    print("✅ Database initialized successfully")
''',

    "src/database/models.py": '''"""SQLAlchemy ORM Models"""

from datetime import datetime
from sqlalchemy import Column, Integer, String, Text, Float, DateTime, Boolean, JSON, ForeignKey
from sqlalchemy.orm import relationship
from src.database.connection import Base


class TargetKeyword(Base):
    """Target keywords from discovery phase"""
    __tablename__ = "target_keywords"

    id = Column(Integer, primary_key=True, index=True)
    keyword = Column(String(500), unique=True, index=True, nullable=False)
    source_provider = Column(String(50))  # serp_autosuggest, serp_related, serp_paa, top_terms
    signal_type = Column(String(50))  # suggestion, related, question, term
    seed = Column(String(500))  # Original seed (domain/topic)
    seed_type = Column(String(50))  # domain, topic, query

    monthly_volume = Column(Integer, default=0)
    keyword_difficulty = Column(Integer, default=0)
    intent = Column(String(50))  # commercial, informational, transactional, navigational
    opportunity_score = Column(Float, default=0.0)

    status = Column(String(20), default="pending")  # pending, processing, completed, failed
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    serp_data = relationship("SerpData", back_populates="keyword", cascade="all, delete-orphan")
    tone_profile = relationship("ToneProfile", back_populates="keyword", uselist=False, cascade="all, delete-orphan")
    generated_content = relationship("GeneratedContent", back_populates="keyword", cascade="all, delete-orphan")


class SerpData(Base):
    """SERP data collected for each keyword"""
    __tablename__ = "serp_data"

    id = Column(Integer, primary_key=True, index=True)
    keyword_id = Column(Integer, ForeignKey("target_keywords.id"), nullable=False)

    # SERP components (all stored as JSON)
    organic_results = Column(JSON)  # Top 10 organic results
    ai_overview = Column(Text)  # Google SGE/AI Overview
    paa_questions = Column(JSON)  # People Also Ask
    featured_snippet = Column(JSON)  # Featured snippet if exists
    knowledge_panel = Column(JSON)  # Knowledge panel if exists
    related_searches = Column(JSON)  # Related searches footer

    collected_at = Column(DateTime, default=datetime.utcnow)
    proxy_used = Column(String(200))  # Proxy used for scraping
    success = Column(Boolean, default=True)
    error_message = Column(Text)

    # Relationships
    keyword = relationship("TargetKeyword", back_populates="serp_data")
    schemas = relationship("SchemaMarkup", back_populates="serp_data", cascade="all, delete-orphan")


class ToneProfile(Base):
    """Tone profile extracted from top ranking articles"""
    __tablename__ = "tone_profiles"

    id = Column(Integer, primary_key=True, index=True)
    keyword_id = Column(Integer, ForeignKey("target_keywords.id"), unique=True, nullable=False)

    tone = Column(String(50))  # professional, conversational, casual, technical
    mood = Column(String(50))  # helpful, authoritative, friendly, serious
    atmosphere = Column(String(50))  # formal, informal, mixed
    formality_score = Column(Integer, default=50)  # 0-100
    readability_level = Column(String(50))  # beginner, intermediate, advanced
    language_style = Column(String(200))  # descriptive text

    # Tone markers (JSON)
    tone_markers = Column(JSON)  # {passive_voice_percent, contractions, academic_markers, etc}

    analyzed_urls = Column(JSON)  # Top 3 URLs analyzed
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    keyword = relationship("TargetKeyword", back_populates="tone_profile")


class GeneratedContent(Base):
    """Generated article content"""
    __tablename__ = "generated_content"

    id = Column(Integer, primary_key=True, index=True)
    keyword_id = Column(Integer, ForeignKey("target_keywords.id"), nullable=False)

    title = Column(String(500), nullable=False)
    slug = Column(String(500))
    content = Column(Text, nullable=False)  # HTML content
    excerpt = Column(Text)
    meta_description = Column(String(160))

    word_count = Column(Integer, default=0)
    cluster_id = Column(Integer)  # For multi-article clustering
    cluster_info = Column(JSON)  # Cluster metadata

    # E-E-A-T signals
    citations_count = Column(Integer, default=0)
    has_author_bio = Column(Boolean, default=False)
    has_case_study = Column(Boolean, default=False)
    has_faq = Column(Boolean, default=False)

    ai_provider = Column(String(50))  # gemini, openai, anthropic
    generation_cost = Column(Float, default=0.0)

    status = Column(String(20), default="draft")  # draft, ready, published
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    keyword = relationship("TargetKeyword", back_populates="generated_content")
    images = relationship("FeaturedImage", back_populates="content", cascade="all, delete-orphan")
    wordpress_post = relationship("WordPressPost", back_populates="content", uselist=False, cascade="all, delete-orphan")


class FeaturedImage(Base):
    """Generated featured images"""
    __tablename__ = "featured_images"

    id = Column(Integer, primary_key=True, index=True)
    content_id = Column(Integer, ForeignKey("generated_content.id"), nullable=False)

    image_url = Column(String(500))
    image_base64 = Column(Text)  # Base64 encoded image
    prompt = Column(Text)  # Image generation prompt

    width = Column(Integer, default=1200)
    height = Column(Integer, default=675)
    format = Column(String(10), default="jpg")  # jpg, png, webp

    provider = Column(String(50))  # gemini, dalle, midjourney
    generation_cost = Column(Float, default=0.0)

    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    content = relationship("GeneratedContent", back_populates="images")


class SchemaMarkup(Base):
    """Schema markup data"""
    __tablename__ = "schema_markups"

    id = Column(Integer, primary_key=True, index=True)
    serp_data_id = Column(Integer, ForeignKey("serp_data.id"), nullable=False)

    url = Column(String(500))
    schema_type = Column(String(100))  # Article, FAQPage, HowTo, etc
    schema_json = Column(JSON)  # Complete JSON-LD
    completeness_score = Column(Float, default=0.0)  # 0-100

    has_article_schema = Column(Boolean, default=False)
    has_author_schema = Column(Boolean, default=False)
    has_organization_schema = Column(Boolean, default=False)
    has_faq_schema = Column(Boolean, default=False)
    has_breadcrumb_schema = Column(Boolean, default=False)

    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    serp_data = relationship("SerpData", back_populates="schemas")


class WordPressPost(Base):
    """Published WordPress posts"""
    __tablename__ = "wordpress_posts"

    id = Column(Integer, primary_key=True, index=True)
    content_id = Column(Integer, ForeignKey("generated_content.id"), unique=True, nullable=False)

    post_id = Column(Integer)  # WordPress post ID
    post_url = Column(String(500))
    featured_media_id = Column(Integer)  # WordPress media ID

    status = Column(String(20), default="draft")  # draft, published, scheduled
    published_at = Column(DateTime)
    scheduled_for = Column(DateTime)

    category_ids = Column(JSON)  # [1, 2, 3]
    tag_ids = Column(JSON)  # [10, 15, 20]

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    content = relationship("GeneratedContent", back_populates="wordpress_post")
''',

    "src/utils/__init__.py": '''"""Utility modules"""

from src.utils.logger import get_logger
from src.utils.decorators import retry, rate_limit, async_retry
from src.utils.validators import validate_url, validate_keyword

__all__ = [
    "get_logger",
    "retry",
    "rate_limit",
    "async_retry",
    "validate_url",
    "validate_keyword",
]
''',

    "src/utils/logger.py": '''"""Custom logger utilities"""

from loguru import logger

def get_logger(name: str):
    """Get logger instance for module"""
    return logger.bind(module=name)
''',

    "src/utils/decorators.py": '''"""Useful decorators for async operations"""

import asyncio
import functools
import time
from typing import Callable, Any
from loguru import logger


def async_retry(max_retries: int = 3, delay: float = 1.0, backoff: float = 2.0):
    """
    Retry decorator for async functions

    Args:
        max_retries: Maximum number of retry attempts
        delay: Initial delay between retries (seconds)
        backoff: Multiplier for delay on each retry
    """
    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        async def wrapper(*args, **kwargs) -> Any:
            current_delay = delay
            last_exception = None

            for attempt in range(max_retries):
                try:
                    return await func(*args, **kwargs)
                except Exception as e:
                    last_exception = e
                    if attempt < max_retries - 1:
                        logger.warning(
                            f"{func.__name__} failed (attempt {attempt + 1}/{max_retries}): {str(e)}. "
                            f"Retrying in {current_delay}s..."
                        )
                        await asyncio.sleep(current_delay)
                        current_delay *= backoff
                    else:
                        logger.error(
                            f"{func.__name__} failed after {max_retries} attempts: {str(e)}"
                        )

            raise last_exception

        return wrapper
    return decorator


def retry(max_retries: int = 3, delay: float = 1.0):
    """Retry decorator for sync functions"""
    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args, **kwargs) -> Any:
            last_exception = None

            for attempt in range(max_retries):
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    last_exception = e
                    if attempt < max_retries - 1:
                        logger.warning(f"{func.__name__} failed, retrying in {delay}s...")
                        time.sleep(delay)

            raise last_exception

        return wrapper
    return decorator


def rate_limit(calls: int = 10, period: float = 1.0):
    """
    Rate limiting decorator

    Args:
        calls: Number of calls allowed
        period: Time period in seconds
    """
    def decorator(func: Callable) -> Callable:
        call_times = []

        @functools.wraps(func)
        async def wrapper(*args, **kwargs) -> Any:
            nonlocal call_times

            now = time.time()
            # Remove old calls outside the period
            call_times = [t for t in call_times if now - t < period]

            if len(call_times) >= calls:
                # Wait until we can make another call
                sleep_time = period - (now - call_times[0])
                if sleep_time > 0:
                    await asyncio.sleep(sleep_time)
                    call_times = call_times[1:]

            call_times.append(time.time())
            return await func(*args, **kwargs)

        return wrapper
    return decorator
''',

    "src/utils/validators.py": '''"""Data validation utilities"""

import re
from typing import Optional
from urllib.parse import urlparse


def validate_url(url: str) -> bool:
    """Validate URL format"""
    try:
        result = urlparse(url)
        return all([result.scheme, result.netloc])
    except:
        return False


def validate_keyword(keyword: str) -> bool:
    """Validate keyword format"""
    if not keyword or len(keyword.strip()) == 0:
        return False
    if len(keyword) > 500:
        return False
    return True


def sanitize_filename(filename: str) -> str:
    """Sanitize filename to remove invalid characters"""
    # Remove invalid characters
    filename = re.sub(r'[<>:"/\\|?*]', '', filename)
    # Replace spaces with hyphens
    filename = filename.replace(' ', '-')
    # Lowercase
    filename = filename.lower()
    return filename
''',
}


def create_files():
    """Create all template files"""
    print("🚀 Bootstrapping XHumans project...")
    print()

    created_count = 0
    for file_path, content in FILES_TO_CREATE.items():
        full_path = ROOT_DIR / file_path

        # Create parent directories
        full_path.parent.mkdir(parents=True, exist_ok=True)

        # Write file
        with open(full_path, 'w', encoding='utf-8') as f:
            f.write(content)

        print(f"✅ Created: {file_path}")
        created_count += 1

    print()
    print(f"✅ Successfully created {created_count} files!")
    print()
    print("Next steps:")
    print("1. Copy .env.example to .env and configure your API keys")
    print("2. Run: python scripts/init_db.py (to create database)")
    print("3. Run: python src/main.py (to start the system)")
    print()


if __name__ == "__main__":
    create_files()
