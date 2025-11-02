# Complete Database Schema - GEO + E-E-A-T Pipeline

**Status:** Production-Ready
**Date:** Nov 1, 2025
**Version:** 1.0
**Database:** PostgreSQL (recommended) or MySQL

---

## 📊 Schema Overview

```
┌─────────────────────────┐
│  COMPETITOR_DOMAINS     │
│  (Input: domains)       │
└────────────┬────────────┘
             │
             ├─────────┬──────────┐
             ↓         ↓          ↓
    ┌────────────────────────┐
    │  RAW_KEYWORDS          │
    │  (Phase 1 output)      │
    └────────────┬───────────┘
                 │
                 ↓
    ┌────────────────────────────┐
    │  TARGET_KEYWORDS (scored)  │
    │  (Phase 2 output)          │
    └────────────┬───────────────┘
                 │
        ┌────────┴─────────────────────┬──────────────┬──────────────┐
        ↓                              ↓              ↓              ↓
    ┌────────────┐         ┌──────────────────┐  ┌──────────────┐  ┌──────────┐
    │ SERP_DATA  │         │ TONE_PROFILES    │  │ GENERATED_   │  │ FEATURED │
    │ (Phase 2)  │         │ (Phase 3)        │  │ CONTENT      │  │ IMAGES   │
    │            │         │                  │  │ (Phase 4)    │  │ (Phase 5)│
    └────────────┘         └──────────────────┘  └──────────────┘  └──────────┘
        │                          │                     │               │
        └──────────────┬───────────┴─────────────────────┴───────────────┘
                       │
                       ↓
            ┌──────────────────────┐
            │  SCHEMA_MARKUP       │
            │  (Phase 6 output)    │
            └──────────┬───────────┘
                       │
                       ↓
            ┌──────────────────────┐
            │  PUBLISHING_QUEUE    │
            │  (Phase 7 output)    │
            └──────────┬───────────┘
                       │
                       ↓
            ┌──────────────────────┐
            │  WORDPRESS_POSTS     │
            │  (Phase 8 output)    │
            └──────────────────────┘

            ┌──────────────────────┐
            │  QUEUE_JOBS          │
            │  (Monitoring)        │
            └──────────────────────┘
```

---

## 🗂️ Table Definitions

### 1. COMPETITOR_DOMAINS
**Purpose:** Track competitor domains for keyword extraction

```sql
CREATE TABLE competitor_domains (
    id SERIAL PRIMARY KEY,
    domain VARCHAR(255) NOT NULL UNIQUE,
    industry VARCHAR(100),
    country_code VARCHAR(2) DEFAULT 'US',
    added_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    status VARCHAR(20) DEFAULT 'active',  -- active, inactive, paused
    notes TEXT,
    INDEX idx_domain (domain),
    INDEX idx_status (status)
);
```

**Columns:**
- `id` - Primary key
- `domain` - Competitor domain (unique)
- `industry` - Industry classification (optional)
- `country_code` - Country code for search targeting (ISO 3166-1 alpha-2)
- `added_date` - When domain was added
- `last_updated` - Last time keywords were extracted
- `status` - Track active/inactive domains
- `notes` - Custom notes

**Example:**
```json
{
  "domain": "competitor1.com",
  "industry": "Technology",
  "country_code": "US",
  "status": "active"
}
```

---

### 2. RAW_KEYWORDS
**Purpose:** Raw keywords discovered from SERP signals before processing

```sql
CREATE TABLE raw_keywords (
    id SERIAL PRIMARY KEY,
    domain_id INTEGER NOT NULL REFERENCES competitor_domains(id) ON DELETE CASCADE,
    keyword VARCHAR(500) NOT NULL,
    volume INTEGER,
    difficulty INTEGER,
    source_provider VARCHAR(50),  -- serp_autosuggest, related_searches, paa, top_terms
    signal_type VARCHAR(30),      -- intent, term_frequency, question
    extracted_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_domain_id (domain_id),
    INDEX idx_keyword (keyword),
    UNIQUE(domain_id, keyword)
);
```

**Columns:**
- `id` - Primary key
- `domain_id` - Foreign key to competitor_domains
- `keyword` - Candidate keyword
- `volume` - Estimated monthly search volume (optional)
- `difficulty` - Estimated keyword difficulty (optional)
- `source_provider` - Discovery source (autosuggest, related, paa, top_terms)
- `signal_type` - Signal type (intent, term_frequency, question)
- `extracted_date` - When discovery was executed

**Example:**
```json
{
  "domain_id": 1,
  "keyword": "machine learning tutorial",
  "volume": 950,
  "difficulty": 38,
  "source_provider": "serp_autosuggest",
  "signal_type": "suggestion"
}
```

---

### 3. TARGET_KEYWORDS
**Purpose:** Processed & ranked keywords ready for content generation

```sql
CREATE TABLE target_keywords (
    id SERIAL PRIMARY KEY,
    keyword VARCHAR(500) NOT NULL UNIQUE,
    volume INTEGER NOT NULL,
    difficulty INTEGER NOT NULL,
    opportunity_score DECIMAL(10, 2) NOT NULL,
    intent VARCHAR(30),  -- informational, commercial, transactional, navigational
    intent_weight DECIMAL(3, 2),
    status VARCHAR(20) DEFAULT 'pending',  -- pending, processing, completed, failed
    phase_status VARCHAR(50) DEFAULT 'phase1_keywords',
    created_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    completed_date TIMESTAMP,
    INDEX idx_opportunity (opportunity_score DESC),
    INDEX idx_status (status),
    INDEX idx_phase_status (phase_status),
    INDEX idx_keyword (keyword)
);
```

**Columns:**
- `id` - Primary key
- `keyword` - The target keyword (unique)
- `volume` - Search volume
- `difficulty` - Keyword difficulty
- `opportunity_score` - `(Volume / (Difficulty + 1)) × Intent_Weight`
- `intent` - Detected search intent
- `intent_weight` - Weight multiplier (1.0-1.5)
- `status` - Overall processing status
- `phase_status` - Current phase (phase1_keywords, phase2_serp, phase3_tone, phase4_content, phase5_image, phase6_schema, phase7_queue, phase8_published)
- `created_date` - When added to target list
- `completed_date` - When article published

**Example:**
```json
{
  "keyword": "machine learning tutorial",
  "volume": 950,
  "difficulty": 38,
  "opportunity_score": 21.3,
  "intent": "informational",
  "status": "processing",
  "phase_status": "phase4_content"
}
```

---

### 4. SERP_DATA
**Purpose:** Store SERP data collected for each keyword

```sql
CREATE TABLE serp_data (
    id SERIAL PRIMARY KEY,
    keyword_id INTEGER NOT NULL REFERENCES target_keywords(id) ON DELETE CASCADE,
    ai_overview TEXT,
    ai_overview_source VARCHAR(255),
    top_10_results JSONB NOT NULL,  -- Array of {position, title, url, snippet, domain}
    paa_questions JSONB NOT NULL,   -- Array of {position, question}
    paa_answers JSONB,               -- Array of {position, answer}
    featured_snippet TEXT,
    featured_snippet_type VARCHAR(50),  -- table, list, paragraph
    knowledge_panel JSONB,
    collected_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    success BOOLEAN DEFAULT TRUE,
    error_message TEXT,
    INDEX idx_keyword_id (keyword_id),
    INDEX idx_collected_date (collected_date)
);
```

**Columns:**
- `id` - Primary key
- `keyword_id` - Foreign key to target_keywords
- `ai_overview` - AI-generated answer from Google SGE
- `ai_overview_source` - Source domain for AI overview
- `top_10_results` - JSON array of top 10 organic results
- `paa_questions` - JSON array of People Also Ask questions
- `paa_answers` - JSON array of PAA answers (if collected)
- `featured_snippet` - Featured snippet text (position 0)
- `featured_snippet_type` - Type: table, list, paragraph
- `knowledge_panel` - Knowledge panel data (if present)
- `collected_date` - When SERP was collected
- `success` - Whether collection succeeded
- `error_message` - Error details if failed

**Top 10 Results JSON Example:**
```json
[
  {
    "position": 1,
    "title": "Machine Learning: Definition, Techniques & Examples",
    "url": "https://www.simplilearn.com/machine-learning-article",
    "snippet": "Machine learning is a subset of AI that enables systems...",
    "domain": "simplilearn.com"
  },
  ...
]
```

**PAA Questions JSON Example:**
```json
[
  {
    "position": 1,
    "question": "What is machine learning used for?"
  },
  {
    "position": 2,
    "question": "How does machine learning work?"
  },
  ...
]
```

---

### 5. TONE_PROFILES
**Purpose:** Store detected tone profile for each keyword

```sql
CREATE TABLE tone_profiles (
    id SERIAL PRIMARY KEY,
    keyword_id INTEGER NOT NULL REFERENCES target_keywords(id) ON DELETE CASCADE UNIQUE,
    tone VARCHAR(50),  -- professional, casual, friendly, academic, authoritative
    formality_score INTEGER,  -- 0-100
    mood VARCHAR(50),  -- helpful, authoritative, creative, informative, persuasive
    atmosphere VARCHAR(50),  -- formal, informal, inspiring, serious, playful
    readability_level VARCHAR(20),  -- easy, intermediate, advanced
    passive_voice_percent DECIMAL(5, 2),
    contractions_used BOOLEAN,
    academic_markers_score INTEGER,  -- 0-100
    personal_pronouns_percent DECIMAL(5, 2),
    avg_sentence_length INTEGER,
    top_3_articles JSONB,  -- {url, tone_data}
    detected_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_keyword_id (keyword_id)
);
```

**Columns:**
- `id` - Primary key
- `keyword_id` - Foreign key to target_keywords
- `tone` - Main tone classification
- `formality_score` - 0 (very casual) to 100 (very formal)
- `mood` - Emotional tone of content
- `atmosphere` - Overall content atmosphere
- `readability_level` - Target audience level
- `passive_voice_percent` - % of sentences in passive voice
- `contractions_used` - Whether contractions are used
- `academic_markers_score` - Score for academic language
- `personal_pronouns_percent` - % of personal pronouns
- `avg_sentence_length` - Average words per sentence
- `top_3_articles` - Analysis of top 3 ranking articles
- `detected_date` - When tone was detected

**Example:**
```json
{
  "tone": "professional",
  "formality_score": 72,
  "mood": "helpful",
  "atmosphere": "formal",
  "readability_level": "intermediate",
  "passive_voice_percent": 25.5,
  "contractions_used": false,
  "academic_markers_score": 68,
  "personal_pronouns_percent": 8.2
}
```

---

### 6. GENERATED_CONTENT
**Purpose:** Store generated articles

```sql
CREATE TABLE generated_content (
    id SERIAL PRIMARY KEY,
    keyword_id INTEGER NOT NULL REFERENCES target_keywords(id) ON DELETE CASCADE UNIQUE,
    title VARCHAR(500) NOT NULL,
    meta_description VARCHAR(160),
    slug VARCHAR(500),
    excerpt TEXT,
    body TEXT NOT NULL,
    word_count INTEGER,
    reading_time_minutes INTEGER,
    ai_provider VARCHAR(50),  -- gemini, chatgpt, openrouter
    generation_cost DECIMAL(6, 4),
    generated_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    sections JSONB,  -- {heading, content, word_count}
    headings_used JSONB,  -- Array of all H2/H3 headings
    paa_coverage INTEGER,  -- % of PAA questions answered
    serp_topics_covered INTEGER,  -- % of top 10 topics covered
    INDEX idx_keyword_id (keyword_id),
    INDEX idx_generated_date (generated_date)
);
```

**Columns:**
- `id` - Primary key
- `keyword_id` - Foreign key to target_keywords
- `title` - Article title (SEO-optimized)
- `meta_description` - Meta description (< 160 chars)
- `slug` - URL slug
- `excerpt` - Article excerpt for WordPress
- `body` - Full article content (HTML or Markdown)
- `word_count` - Total words in article
- `reading_time_minutes` - Estimated reading time
- `ai_provider` - Which AI provider was used
- `generation_cost` - Cost in USD
- `generated_date` - When content was generated
- `sections` - JSON array of article sections
- `headings_used` - All H2/H3 headings
- `paa_coverage` - % of PAA questions answered
- `serp_topics_covered` - % of top 10 articles' topics covered

**Example:**
```json
{
  "title": "Machine Learning Tutorial: A Beginner's Guide (2025)",
  "meta_description": "Learn machine learning from scratch with our comprehensive guide. Covers basics, types, applications & tools.",
  "word_count": 2847,
  "ai_provider": "gemini",
  "generation_cost": 0.0234,
  "paa_coverage": 87.5,
  "serp_topics_covered": 92
}
```

---

### 7. FEATURED_IMAGES
**Purpose:** Track AI-generated featured images

```sql
CREATE TABLE featured_images (
    id SERIAL PRIMARY KEY,
    keyword_id INTEGER NOT NULL REFERENCES target_keywords(id) ON DELETE CASCADE UNIQUE,
    prompt_used TEXT NOT NULL,
    image_url VARCHAR(500),
    image_local_path VARCHAR(500),
    image_size VARCHAR(20),  -- 1200x675
    generation_time_seconds DECIMAL(5, 2),
    ai_provider VARCHAR(50),  -- banana_ai, etc
    generation_cost DECIMAL(6, 4),
    generated_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    quality_score INTEGER,  -- 1-10 manual rating
    INDEX idx_keyword_id (keyword_id),
    INDEX idx_generated_date (generated_date)
);
```

**Columns:**
- `id` - Primary key
- `keyword_id` - Foreign key to target_keywords
- `prompt_used` - The prompt sent to Banana AI
- `image_url` - CDN/hosted URL of generated image
- `image_local_path` - Local file path
- `image_size` - Resolution (1200x675px)
- `generation_time_seconds` - How long to generate
- `ai_provider` - Image generation provider
- `generation_cost` - Cost in USD
- `generated_date` - When generated
- `quality_score` - Manual quality rating 1-10

**Example:**
```json
{
  "prompt_used": "Create a professional infographic-style image for 'Machine Learning Tutorial'...",
  "image_url": "https://cdn.example.com/images/ml-tutorial-1.jpg",
  "generation_time_seconds": 12.5,
  "generation_cost": 0.01
}
```

---

### 8. SCHEMA_MARKUP
**Purpose:** Store generated schema markup

```sql
CREATE TABLE schema_markup (
    id SERIAL PRIMARY KEY,
    keyword_id INTEGER NOT NULL REFERENCES target_keywords(id) ON DELETE CASCADE UNIQUE,
    article_schema JSONB,  -- Article schema
    news_article_schema JSONB,  -- NewsArticle schema (if applicable)
    author_schema JSONB,  -- Author schema
    organization_schema JSONB,  -- Organization schema
    breadcrumb_schema JSONB,  -- Breadcrumb navigation
    faq_schema JSONB,  -- FAQPage schema (from PAA)
    scholarly_article_schema JSONB,  -- ScholarlyArticle schema (if applicable)
    validation_status VARCHAR(20) DEFAULT 'pending',  -- pending, valid, invalid
    validation_errors JSONB,
    created_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_keyword_id (keyword_id)
);
```

**Columns:**
- `id` - Primary key
- `keyword_id` - Foreign key to target_keywords
- `article_schema` - Main Article schema.org markup
- `news_article_schema` - NewsArticle schema (if news)
- `author_schema` - Author/creator information
- `organization_schema` - Site/publisher information
- `breadcrumb_schema` - Navigation breadcrumbs
- `faq_schema` - FAQ from PAA questions
- `scholarly_article_schema` - Academic article schema (if applicable)
- `validation_status` - Schema validation result
- `validation_errors` - Any validation errors
- `created_date` - When schema was generated

**Article Schema Example:**
```json
{
  "@context": "https://schema.org",
  "@type": "Article",
  "headline": "Machine Learning Tutorial: A Beginner's Guide",
  "description": "Learn machine learning...",
  "author": {
    "@type": "Person",
    "name": "Expert Author",
    "url": "https://yoursite.com/author/expert"
  },
  "datePublished": "2025-11-01T00:00:00Z",
  "image": "https://yoursite.com/images/ml-tutorial.jpg",
  "wordCount": 2847
}
```

---

### 9. PUBLISHING_QUEUE
**Purpose:** Track articles in publishing queue (one per day)

```sql
CREATE TABLE publishing_queue (
    id SERIAL PRIMARY KEY,
    keyword_id INTEGER NOT NULL REFERENCES target_keywords(id) ON DELETE CASCADE UNIQUE,
    scheduled_publish_time TIMESTAMP,
    actual_publish_time TIMESTAMP,
    status VARCHAR(20) DEFAULT 'pending',  -- pending, queued, publishing, published, failed
    retry_count INTEGER DEFAULT 0,
    max_retries INTEGER DEFAULT 3,
    error_message TEXT,
    wordpress_post_id INTEGER,
    queue_position INTEGER,
    created_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_status (status),
    INDEX idx_scheduled_publish_time (scheduled_publish_time),
    INDEX idx_queue_position (queue_position),
    UNIQUE(scheduled_publish_time)  -- Only 1 article per time slot
);
```

**Columns:**
- `id` - Primary key
- `keyword_id` - Foreign key to target_keywords
- `scheduled_publish_time` - Scheduled publication time (9 AM daily)
- `actual_publish_time` - When actually published
- `status` - Current status in queue
- `retry_count` - Number of retry attempts
- `max_retries` - Maximum retries before failure
- `error_message` - If failed, the error
- `wordpress_post_id` - Post ID after publishing
- `queue_position` - Position in queue (1st, 2nd, etc.)
- `created_date` - When added to queue

**Example:**
```json
{
  "scheduled_publish_time": "2025-11-02 09:00:00",
  "status": "pending",
  "queue_position": 1,
  "retry_count": 0
}
```

---

### 10. WORDPRESS_POSTS
**Purpose:** Link generated articles to WordPress posts

```sql
CREATE TABLE wordpress_posts (
    id SERIAL PRIMARY KEY,
    keyword_id INTEGER NOT NULL REFERENCES target_keywords(id) ON DELETE CASCADE UNIQUE,
    wordpress_post_id BIGINT NOT NULL UNIQUE,
    wordpress_url VARCHAR(500) NOT NULL,
    wordpress_edit_url VARCHAR(500),
    title VARCHAR(500),
    status VARCHAR(20),  -- publish, draft, scheduled
    published_date TIMESTAMP,
    categories JSONB,  -- Array of category names/IDs
    tags JSONB,  -- Array of tag names
    featured_image_id BIGINT,
    featured_image_url VARCHAR(500),
    view_count INTEGER DEFAULT 0,
    likes_count INTEGER DEFAULT 0,
    comments_count INTEGER DEFAULT 0,
    last_sync_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_keyword_id (keyword_id),
    INDEX idx_wordpress_post_id (wordpress_post_id),
    INDEX idx_published_date (published_date)
);
```

**Columns:**
- `id` - Primary key
- `keyword_id` - Foreign key to target_keywords
- `wordpress_post_id` - WordPress post ID
- `wordpress_url` - Full post URL
- `wordpress_edit_url` - Edit URL for admin
- `title` - Post title
- `status` - WordPress post status
- `published_date` - Publication date
- `categories` - Associated categories
- `tags` - Associated tags
- `featured_image_id` - Featured image ID
- `featured_image_url` - Featured image URL
- `view_count` - Page views (synced from WordPress)
- `likes_count` - Likes/reactions
- `comments_count` - Comment count
- `last_sync_date` - Last sync with WordPress

**Example:**
```json
{
  "wordpress_post_id": 12345,
  "wordpress_url": "https://yoursite.com/machine-learning-tutorial/",
  "status": "publish",
  "published_date": "2025-11-02 09:00:00",
  "categories": ["Technology", "Machine Learning"],
  "tags": ["ML", "AI", "Tutorial"]
}
```

---

### 11. QUEUE_JOBS
**Purpose:** Track all queue jobs for monitoring & debugging

```sql
CREATE TABLE queue_jobs (
    id SERIAL PRIMARY KEY,
    job_id VARCHAR(100) UNIQUE NOT NULL,
    keyword_id INTEGER REFERENCES target_keywords(id) ON DELETE SET NULL,
    queue_name VARCHAR(50),  -- keywords, dedup, serp, tone, content, image, wordpress
    phase VARCHAR(50),  -- phase1_keywords, phase2_serp, etc
    job_function VARCHAR(255),  -- Function name executed
    status VARCHAR(20) DEFAULT 'queued',  -- queued, running, completed, failed
    started_at TIMESTAMP,
    completed_at TIMESTAMP,
    execution_time_seconds DECIMAL(7, 2),
    result TEXT,  -- Job result/output
    error_message TEXT,  -- If failed
    retry_count INTEGER DEFAULT 0,
    worker_name VARCHAR(100),  -- Which worker executed
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_job_id (job_id),
    INDEX idx_status (status),
    INDEX idx_queue_name (queue_name),
    INDEX idx_keyword_id (keyword_id),
    INDEX idx_created_at (created_at),
    INDEX idx_completed_at (completed_at)
);
```

**Columns:**
- `id` - Primary key
- `job_id` - RQ job ID (unique identifier)
- `keyword_id` - Foreign key to target_keywords (if applicable)
- `queue_name` - Which queue executed this job
- `phase` - Which pipeline phase
- `job_function` - Function name
- `status` - Current job status
- `started_at` - When execution started
- `completed_at` - When execution completed
- `execution_time_seconds` - How long job took
- `result` - Job result (JSON)
- `error_message` - If failed
- `retry_count` - Number of retries
- `worker_name` - Which RQ worker processed it
- `created_at` - When job was enqueued

**Example:**
```json
{
  "job_id": "abc123def456",
  "queue_name": "content",
  "phase": "phase4_content",
  "status": "completed",
  "execution_time_seconds": 15.23,
  "worker_name": "worker_1"
}
```

---

## 🔗 Relationships Map

```sql
-- Foreign Key Relationships:
competitor_domains
    ↓
raw_keywords (domain_id)

target_keywords (unique by keyword)
    ├─→ serp_data (keyword_id)
    ├─→ tone_profiles (keyword_id)
    ├─→ generated_content (keyword_id)
    ├─→ featured_images (keyword_id)
    ├─→ schema_markup (keyword_id)
    ├─→ publishing_queue (keyword_id)
    ├─→ wordpress_posts (keyword_id)
    └─→ queue_jobs (keyword_id)
```

---

## 📈 Indexing Strategy

**High-volume queries:**
- `target_keywords` by `opportunity_score`, `status`, `phase_status`
- `serp_data` by `keyword_id`, `collected_date`
- `queue_jobs` by `status`, `queue_name`, `created_at`
- `publishing_queue` by `scheduled_publish_time`, `status`

**Performance optimizations:**
- JSONB columns indexed with GIN indexes (PostgreSQL)
- Partitioning by date for large tables (serp_data, generated_content, queue_jobs)

---

## 🚀 Implementation

### PostgreSQL Setup

```sql
-- Create database
CREATE DATABASE geo_eeat_pipeline;

-- Connect to database
\c geo_eeat_pipeline

-- Create all tables (use above SQL definitions)

-- Create indexes
CREATE INDEX idx_target_keywords_opportunity ON target_keywords(opportunity_score DESC);
CREATE INDEX idx_target_keywords_status ON target_keywords(status);
CREATE INDEX idx_serp_data_keyword ON serp_data(keyword_id);
CREATE INDEX idx_queue_jobs_status ON queue_jobs(status);
CREATE INDEX idx_publishing_queue_time ON publishing_queue(scheduled_publish_time);

-- Enable JSON extensions
CREATE EXTENSION IF NOT EXISTS jsonb_ops;
```

### Python ORM (SQLAlchemy)

```python
from sqlalchemy import create_engine, Column, Integer, String, DateTime, Text, DECIMAL, Boolean, ForeignKey, Index
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from datetime import datetime

Base = declarative_base()

class CompetitorDomain(Base):
    __tablename__ = 'competitor_domains'

    id = Column(Integer, primary_key=True)
    domain = Column(String(255), unique=True, nullable=False)
    industry = Column(String(100))
    country_code = Column(String(2), default='US')
    added_date = Column(DateTime, default=datetime.utcnow)
    status = Column(String(20), default='active')

    raw_keywords = relationship("RawKeyword", back_populates="domain")

# ... Define remaining models similarly

# Create engine
engine = create_engine('postgresql://user:password@localhost/geo_eeat_pipeline')
Base.metadata.create_all(engine)
```

---

## 📊 Data Flow Example

```
1. User inputs: competitor1.com, competitor2.com
   → competitor_domains table

2. Keyword Discovery collects candidate keywords
   → raw_keywords table (500+ raw keywords)

3. Deduplication & scoring
   → target_keywords table (50-100 unique, scored)

4. SERP collection (async)
   → serp_data table (AI Overview, Top 10, PAA, etc.)

5. Tone detection (async)
   → tone_profiles table (formality, mood, atmosphere)

6. Content generation (async)
   → generated_content table (full article)

7. Image generation (async)
   → featured_images table (AI image)

8. Schema markup
   → schema_markup table (6 schema types)

9. Queue job tracking
   → queue_jobs table (all job history)

10. Publish queue
    → publishing_queue table (1 per day at 9 AM)

11. WordPress publishing
    → wordpress_posts table (published post link)
```

---

## 🎯 Query Examples

**Get next article to publish:**
```sql
SELECT tk.*, pq.scheduled_publish_time
FROM target_keywords tk
JOIN publishing_queue pq ON tk.id = pq.keyword_id
WHERE pq.status = 'pending'
  AND pq.scheduled_publish_time <= NOW()
ORDER BY pq.queue_position
LIMIT 1;
```

**Get articles with their complete data:**
```sql
SELECT
    tk.keyword,
    gc.title,
    gc.word_count,
    tp.tone,
    fi.image_url,
    wp.wordpress_url
FROM target_keywords tk
LEFT JOIN generated_content gc ON tk.id = gc.keyword_id
LEFT JOIN tone_profiles tp ON tk.id = tp.keyword_id
LEFT JOIN featured_images fi ON tk.id = fi.keyword_id
LEFT JOIN wordpress_posts wp ON tk.id = wp.keyword_id
WHERE tk.status = 'completed';
```

**Get processing queue status:**
```sql
SELECT
    queue_name,
    status,
    COUNT(*) as job_count,
    AVG(execution_time_seconds) as avg_time
FROM queue_jobs
WHERE created_at >= NOW() - INTERVAL '24 hours'
GROUP BY queue_name, status;
```

---

## 🔒 Data Retention Policy

- **Competitor domains:** Keep indefinitely
- **Raw keywords:** Keep 3 months
- **SERP data:** Keep 6 months (for historical analysis)
- **Generated content:** Keep indefinitely
- **Queue jobs:** Keep 30 days
- **Tone profiles:** Keep 1 year

---

*Production-Ready Database Schema*
*Status: Ready for implementation*
