"""SQLAlchemy ORM Models"""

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
