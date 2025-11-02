# Data Management & Storage Strategy - Long-term Dataset Building

**Purpose:** Define bagaimana mengelola output files (target_keywords.csv, serp_data.json, etc.) sebagai valuable dataset untuk masa depan

**Date:** Nov 1, 2025
**Version:** 1.0

---

## 📋 Overview: Data Output Structure

Setiap keyword yang diproses menghasilkan multiple output files:

```
Input: competitor1.com, competitor2.com, ... (5 domains)
  ↓
Keyword Discovery: raw_keywords.json (1000+ keywords)
  ↓
Deduplication: target_keywords.csv (50-100 unique, scored)
  ↓
SERP Scraping: serp_data/ (folder per keyword)
  ├─ machine_learning/serp_data.json
  ├─ deep_learning/serp_data.json
  ├─ neural_networks/serp_data.json
  └─ ... (per keyword)
  ↓
Tone Analysis: tone_profiles.json
  ↓
Topic Clustering: clusters.json
  ↓
Content Generation: articles/ (2-3 articles per keyword)
  ├─ article_1.md
  ├─ article_2.md
  └─ article_3.md
  ↓
Images: featured_images/ (per article)
  ├─ article_1.jpg
  ├─ article_2.jpg
  └─ article_3.jpg

TOTAL DATA PER KEYWORD: ~2-5 MB (including SERP data)
```

## 📄 Raw Keywords JSON schema (SERP-based)

This defines the provider-agnostic structure for Phase 1 output. MOZ-specific fields were removed.

- Location: data/raw/raw_keywords.json
- Record format: One JSON array, each element is a candidate keyword object
- Field definitions:
  - keyword: string
  - source_provider: string (serp_autosuggest, serp_related, serp_paa, top_terms)
  - signal_type: string (suggestion, related, question, term)
  - seed: string (e.g., competitor domain or topic seed)
  - seed_type: string (domain, topic, query)
  - lang: string (e.g., id, en)
  - region: string (e.g., ID, US)
  - collected_at: ISO-8601 string
  - serp_cache_key: string (cache key used for throttling/caching)
  - metadata: object (raw evidence for provenance; optional)
  - volume_estimate: number (optional, if you compute proxy/heuristic)
  - difficulty_estimate: number 0-100 (optional, if you compute proxy/heuristic)
  - intent_inferred: string (informational, commercial, transactional, navigational; optional)

Example:
```json
[
  {
    "keyword": "kursus machine learning terbaik",
    "source_provider": "serp_autosuggest",
    "signal_type": "suggestion",
    "seed": "competitor1.com",
    "seed_type": "domain",
    "lang": "id",
    "region": "ID",
    "collected_at": "2025-11-01T10:15:30.000Z",
    "serp_cache_key": "google:autosuggest:kursus machine learning",
    "metadata": {
      "suggestion_path": ["kursus machine learning", "kursus machine learning t"]
    },
    "volume_estimate": 1200,
    "difficulty_estimate": 38,
    "intent_inferred": "informational"
  },
  {
    "keyword": "belajar deep learning dari nol",
    "source_provider": "serp_paa",
    "signal_type": "question",
    "seed": "deep learning",
    "seed_type": "topic",
    "lang": "id",
    "region": "ID",
    "collected_at": "2025-11-01T10:16:02.000Z",
    "serp_cache_key": "google:paa:deep learning",
    "metadata": {
      "paa_parent": "Deep learning itu apa",
      "short_answer": "Deep learning adalah cabang machine learning..."
    },
    "intent_inferred": "informational"
  }
]
```

Downstream normalization (dedup → target_keywords.csv):
- Keep columns: keyword, intent_inferred, volume_estimate, difficulty_estimate, opportunity_score (if computed), source_providers (merged provenance)
- Sort by opportunity_score (desc), then intent proximity to business goals

Notes:
- Throttling/caching config belongs in .env (SERP_THROTTLE_MS, SEARCH_ENGINE)
- Avoid provider lock-in (fields remain provider-agnostic)
- Provenance is critical: keep enough evidence in metadata to audit signals later
---

## 🗂️ Data Storage Strategy

### Option 1: Database-Only (Recommended for Production)

**Approach:** Store ALL data in PostgreSQL/MySQL

```
Data Flow:
Files (temp) → Database → Archives

All data lives in 12 database tables:
├─ target_keywords
├─ serp_data (JSONB blob)
├─ tone_profiles
├─ topic_clusters
├─ generated_content
├─ featured_images (as URLs)
├─ wordpress_posts
├─ queue_jobs
└─ ... (11 total)
```

**Benefits:**
- ✅ Structured queries (find all ML articles, all featured images, etc.)
- ✅ Easy backups (single database backup)
- ✅ No file system management
- ✅ Scalable (easy to add more data)
- ✅ Real-time access

**Drawbacks:**
- ❌ Database storage cost
- ❌ Requires database administration

**Database Size Estimate:**
```
Per Keyword:
  - target_keywords: 1 KB
  - serp_data: 200-300 KB (full JSON-LD, top 10, PAA)
  - tone_profiles: 5 KB
  - topic_clusters: 10 KB
  - generated_content: 30-50 KB (articles)
  - featured_images: 1-2 KB (URL + metadata)

TOTAL: ~250-400 KB per keyword
100 keywords: ~25-40 MB (manageable)
1000 keywords: ~250-400 MB (still manageable)
```

---

### Option 2: Hybrid (Database + Archive Files)

**Approach:** Live data in database, archives on disk

```
Hot Data (Database):
├─ target_keywords (query frequently)
├─ generated_content (publish frequently)
├─ wordpress_posts (active content)
└─ queue_jobs (recent jobs only)

Cold Data (Archive Files):
├─ serp_data/ (archive after 6 months)
├─ tone_profiles/ (archive after 1 year)
├─ raw_keywords/ (archive after processing)
└─ featured_images/ (external storage: S3, Backblaze)
```

**Backup Strategy:**
```
Local: /data/archives/
├─ 2025-01/ (January archives)
├─ 2025-02/ (February archives)
└─ ...

Cloud: Backblaze B2 (primary)
├─ serp_data_backup/ (monthly)
├─ generated_content_backup/ (monthly)
└─ featured_images_backup/ (permanent)
```

**Benefits:**
- ✅ Fast queries (hot data in DB)
- ✅ Cost-effective (old data archived)
- ✅ Historical analysis (data never lost)
- ✅ Compliance (archive data retention)

**Costs:**
- Database: $10-50/month (managed PostgreSQL)
- Cloud storage: $0.005-0.015 per GB/month (S3)
  - 1000 keywords: ~500 MB = ~$2.50-7.50/month

---

### Option 3: File-Only (Simplest for MVP)

**Approach:** All data as JSON files on disk

```
Project Structure:
xterminator/
├─ data/
│  ├─ raw/
│  │  ├─ 2025-01/ (January batch)
│  │  │  ├─ raw_keywords.json
│  │  │  └─ competitor_analysis.json
│  │  ├─ 2025-02/
│  │  └─ ...
│  ├─ processed/
│  │  ├─ target_keywords.csv
│  │  ├─ serp_data/ (per keyword)
│  │  │  ├─ machine_learning.json
│  │  │  ├─ deep_learning.json
│  │  │  └─ ...
│  │  ├─ tone_profiles/
│  │  ├─ clusters/
│  │  └─ articles/
│  └─ images/
├─ database.db (SQLite for fast queries)
└─ archive/
   ├─ 2024-12/ (old data)
   └─ ...
```

**Benefits:**
- ✅ Simple (no database setup)
- ✅ Version control friendly (git)
- ✅ Portable (move entire folder)
- ✅ Free (local storage only)

**Drawbacks:**
- ❌ Slow queries (read from files)
- ❌ File system management
- ❌ Backup complexity

---

## 🎯 **Recommended: Hybrid Approach**

Kombinasi database + cloud archives untuk production:

```python
class DataManagementStrategy:
    """
    Hybrid data management:
    - Live data → Database
    - Archive data → Cloud storage
    - Historical analysis → Both
    """

    def save_keyword_data(self, keyword: str, data: dict):
        """
        Save all keyword data: DB + Archives
        """

        # 1. Save to Database (hot data)
        self._save_to_database(
            target_keywords=data['target_keywords'],
            serp_data=data['serp_data'],
            tone_profile=data['tone_profile'],
            clusters=data['clusters'],
            articles=data['articles'],
            images=data['images']
        )

        # 2. Save to Local Archives (30-day retention)
        self._save_local_archive(
            folder=f"data/archives/{datetime.now().strftime('%Y-%m')}",
            keyword=keyword,
            data=data
        )

        # 3. Sync to Cloud (permanent archive)
        self._sync_to_cloud(
            s3_bucket="xterminator-data-archive",
            prefix=f"serp_data/{keyword}/",
            files=[
                data['serp_data.json'],
                data['tone_profile.json'],
                data['clusters.json']
            ]
        )

    def _save_to_database(self, **data):
        """
        Store in PostgreSQL for queries
        """
        db.target_keywords.insert(data['target_keywords'])
        db.serp_data.insert(data['serp_data'])
        db.tone_profiles.insert(data['tone_profile'])
        db.topic_clusters.insert(data['clusters'])
        db.generated_content.insert(data['articles'])
        db.featured_images.insert(data['images'])

    def _save_local_archive(self, folder: str, keyword: str, data: dict):
        """
        Archive on local disk (30 days)
        """
        import os
        os.makedirs(folder, exist_ok=True)

        # Save JSON files
        files = {
            f"{folder}/{keyword}_serp.json": data['serp_data'],
            f"{folder}/{keyword}_tone.json": data['tone_profile'],
            f"{folder}/{keyword}_clusters.json": data['clusters'],
            f"{folder}/{keyword}_articles.json": data['articles']
        }

        for filepath, file_data in files.items():
            with open(filepath, 'w') as f:
                json.dump(file_data, f, indent=2)

    def _sync_to_cloud(self, b2_bucket: str, prefix: str, files: list, key_id: str = None, app_key: str = None):
        """
        Archive to Backblaze B2 (primary)
        """
        # Dependencies: b2sdk (pip install b2sdk)
        from b2sdk.v2 import B2Api, InMemoryAccountInfo
        import os

        # Authorize to B2
        info = InMemoryAccountInfo()
        b2_api = B2Api(info)
        # Prefer env vars if not passed
        key_id = key_id or os.getenv("B2_KEY_ID")
        app_key = app_key or os.getenv("B2_APP_KEY")
        b2_api.authorize_account("production", key_id, app_key)

        bucket = b2_api.get_bucket_by_name(b2_bucket)

        # Upload each file preserving logical prefix
        for file_path in files:
            file_name = f"{prefix}{os.path.basename(file_path)}"
            bucket.upload_local_file(local_file=file_path, file_name=file_name)
```

---

## 💾 Database Schema for Data Management

### New Tables for Metadata

```sql
-- Track data lifecycle
CREATE TABLE data_management_logs (
    id SERIAL PRIMARY KEY,
    keyword_id INTEGER REFERENCES target_keywords(id),
    data_type VARCHAR(50),  -- serp, tone, cluster, article, image
    file_path VARCHAR(500),
    local_archive_path VARCHAR(500),
    cloud_archive_path VARCHAR(500),
    stored_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    archived_date TIMESTAMP,
    retention_days INTEGER DEFAULT 30,
    file_size_bytes INTEGER,
    INDEX idx_keyword_id (keyword_id),
    INDEX idx_data_type (data_type),
    INDEX idx_archived (archived_date)
);

-- Track dataset statistics
CREATE TABLE dataset_statistics (
    id SERIAL PRIMARY KEY,
    date_computed TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    total_keywords INTEGER,
    total_articles INTEGER,
    total_images INTEGER,
    database_size_mb DECIMAL(10, 2),
    archive_size_mb DECIMAL(10, 2),
    oldest_keyword_date TIMESTAMP,
    newest_keyword_date TIMESTAMP,
    average_serp_completeness DECIMAL(5, 2)
);
```

---

## 🔄 Data Lifecycle Management

### Timeline

```
Day 0: Data Collected
  ├─ Saved to Database (hot)
  └─ Saved to Local Archive

Day 1-30: Active Usage
  ├─ Database: Query for insights
  ├─ Local: Backup access
  └─ Cloud: Sync in background

Day 31-365: Cold Storage
  ├─ Database: Quarterly archive (keep last 12 months)
  ├─ Local: Delete (save space)
  └─ Cloud: Permanent storage

After 1 Year: Analysis Archive
  ├─ Database: Remove (query historical stats instead)
  └─ Cloud: Keep for historical analysis
```

### Cleanup Script

```python
class DataCleanupManager:
    """
    Automatically manage data lifecycle
    """

    def cleanup_old_data(self, retention_days: int = 30):
        """
        Archive old data, delete local copies
        """

        from datetime import datetime, timedelta

        cutoff_date = datetime.now() - timedelta(days=retention_days)

        # Find old data
        old_data = db.data_management_logs.filter(
            stored_date < cutoff_date,
            archived_date = None
        )

        for record in old_data:
            # Archive to cloud if not already
            if not record.cloud_archive_path:
                self._upload_to_cloud(record.file_path)

            # Delete local copy
            if os.path.exists(record.file_path):
                os.remove(record.file_path)

            # Mark as archived
            db.data_management_logs.update(
                id=record.id,
                archived_date=datetime.now()
            )

    def _upload_to_cloud(self, file_path: str):
        """Upload to S3/Backblaze"""
        # Implementation here
        pass
```

---

## 📊 Dataset Usage & Analysis

### Valuable Insights from Collected Data

```python
class DatasetAnalyzer:
    """
    Extract insights from collected data
    """

    def analyze_serp_trends(self):
        """
        Analyze SERP patterns across all keywords
        """

        queries = {
            # Which topics rank best?
            "top_ranking_topics": """
                SELECT topic_name, COUNT(*) as count, AVG(ranking_position) as avg_rank
                FROM serp_data
                GROUP BY topic_name
                ORDER BY avg_rank ASC
            """,

            # Which schema types help ranking?
            "best_performing_schemas": """
                SELECT schema_type, COUNT(*) as count, AVG(completeness_score) as avg_completeness
                FROM serp_schema_markup
                GROUP BY schema_type
                ORDER BY avg_completeness DESC
            """,

            # Tone patterns in top 10
            "winning_tones": """
                SELECT tone, mood, COUNT(*) as count
                FROM tone_profiles tp
                JOIN serp_data sd ON tp.keyword_id = sd.keyword_id
                WHERE sd.ranking_position <= 3
                GROUP BY tone, mood
            """,

            # Content length patterns
            "optimal_word_count": """
                SELECT
                    CASE
                        WHEN word_count < 1000 THEN '< 1K'
                        WHEN word_count < 2000 THEN '1-2K'
                        WHEN word_count < 3000 THEN '2-3K'
                        ELSE '> 3K'
                    END as word_range,
                    COUNT(*) as count,
                    AVG(ranking_position) as avg_rank
                FROM generated_content gc
                JOIN serp_data sd ON gc.keyword_id = sd.keyword_id
                GROUP BY word_range
                ORDER BY avg_rank ASC
            """
        }

        results = {}
        for query_name, query in queries.items():
            results[query_name] = db.execute(query)

        return results

    def generate_dataset_report(self):
        """
        Generate comprehensive dataset report
        """

        report = {
            "metadata": {
                "total_keywords": db.target_keywords.count(),
                "total_articles": db.generated_content.count(),
                "total_images": db.featured_images.count(),
                "date_range": {
                    "oldest": db.target_keywords.min('created_date'),
                    "newest": db.target_keywords.max('created_date')
                }
            },

            "serp_insights": self.analyze_serp_trends(),

            "content_patterns": {
                "avg_article_length": db.generated_content.avg('word_count'),
                "avg_paa_coverage": db.generated_content.avg('paa_coverage'),
                "schema_coverage": self._schema_coverage(),
            },

            "performance_metrics": {
                "avg_tone_match": self._avg_tone_consistency(),
                "avg_serp_completeness": self._avg_serp_quality(),
                "image_generation_success": self._image_success_rate()
            }
        }

        return report
```

---

## 🔐 Data Security & Privacy

### Security Considerations

```python
class DataSecurityManager:
    """
    Ensure collected data is secure
    """

    def encrypt_sensitive_data(self):
        """
        Encrypt API keys, credentials in storage
        """
        # Store API keys in .env, not in database
        # Encrypt SERP data if contains sensitive info
        pass

    def backup_strategy(self):
        """
        Regular backups to prevent data loss
        """
        # Daily: Local backup
        # Weekly: S3 backup
        # Monthly: Glacier archive (long-term)
        pass

    def access_control(self):
        """
        Limit who can access what data
        """
        # API endpoints require authentication
        # Database queries restricted by role
        # Cloud storage with IAM permissions
        pass
```

---

## 💰 Cost Breakdown (12 Months)

### Option 1: Database Only
```
PostgreSQL Managed (AWS RDS):
- Small instance: $15-30/month
- 12 months: $180-360
- Backups included

Per GB over limit: $0.10-0.20/GB
- 1000 keywords (~400 MB): No overage
```

### Option 2: Hybrid (Recommended)
```
PostgreSQL Managed:
- Small instance: $15-30/month
- 12 months: $180-360

Cloud Storage (S3/Backblaze):
- 1 TB storage: ~$6-15/month
- 12 months: $72-180

Bandwidth: ~$10-30/month
12 months: $120-360

TOTAL: $372-900/year (~$31-75/month)
```

### Option 3: File Only
```
Local Storage: ~$0/month (you own hardware)
But requires:
- Manual backups
- System administration
- Storage management
```

---

## 🎯 Recommendation: Build Your Dataset!

### Why Collect & Store Everything?

```
✅ Future Training Data
   - Train custom ML models
   - Understand industry patterns
   - Predict ranking factors

✅ Competitive Advantage
   - Know what competitors do
   - Identify ranking patterns
   - Learn tone/structure correlations

✅ Content Repurposing
   - Use SERP data for future articles
   - Reuse images, tone profiles
   - Faster content generation (lookup vs scrape)

✅ Continuous Improvement
   - Track what worked/what didn't
   - A/B test different strategies
   - Measure improvement over time

✅ Valuable Asset
   - Dataset worth $$ to others
   - Historical content archive
   - Domain expertise captured
```

### Example: Using Collected Data

```python
# After collecting data for 6 months:

# 1. Find best-performing topic structure
best_structure = analyzer.find_optimal_article_structure()

# 2. Know which tones rank best
winning_tone = analyzer.find_winning_tone(industry='tech')

# 3. Predict ranking potential
prediction = model.predict_ranking(
    keyword='new keyword',
    using_historical_data=True  # From your dataset
)

# 4. Generate better content
content = generator.generate(
    keyword=keyword,
    tone=winning_tone,
    structure=best_structure,
    serp_data=collected_serp_data  # Reuse, don't re-scrape
)
```

---

## 📋 Implementation Checklist

### Phase 0: Setup

- [ ] Decide storage strategy (Hybrid recommended)
- [ ] Create Backblaze B2 account & bucket
- [ ] Setup PostgreSQL database
- [ ] Create data_management_logs table
- [ ] Create dataset_statistics table

### Phase 1: Data Collection

- [ ] Save all keyword data to database
- [ ] Archive JSON files locally (30 days)
- [ ] Sync to cloud (permanent)
- [ ] Log all file operations

### Phase 2: Data Management

- [ ] Setup automated cleanup (delete local after 30 days)
- [ ] Setup automated archival (cloud backup)
- [ ] Monitor storage usage (monthly)
- [ ] Generate dataset reports (quarterly)

### Phase 3: Data Analysis

- [ ] Analyze SERP trends (after 100 keywords)
- [ ] Identify winning patterns (after 6 months)
- [ ] Train predictive models (after 12 months)
- [ ] Share insights (optional)

---

## 📊 Sample Dataset Report

```json
{
  "dataset_summary": {
    "total_keywords": 250,
    "total_articles": 600,
    "total_images": 600,
    "collection_period": "6 months",
    "storage_used": "150 GB"
  },

  "insights": {
    "average_article_length": 2450,
    "average_paa_coverage": 87.5,
    "winning_tone": "professional_friendly",
    "optimal_word_count": "2000-2500",
    "best_performing_schema": "Article + BreadcrumbList",
    "avg_ranking_position": 3.2
  },

  "recommendations": [
    "Topics with 2-3 focused articles rank better (avg position 2.1 vs 3.5)",
    "Professional+friendly tone works best (87% appear in top 10)",
    "Articles with 85%+ PAA coverage rank in top 3",
    "Schema completeness correlates with ranking (r=0.78)"
  ]
}
```

---

## 🚀 Next Steps

1. **Choose storage strategy** (recommend Hybrid)
2. **Setup database + cloud storage** (2 hours)
3. **Start collecting data** (automatic in pipeline)
4. **Monitor monthly** (check storage usage)
5. **Analyze after 6 months** (extract insights)
6. **Use insights** (improve future content)

---

*Data Management Strategy - Building Long-term Assets*
*Collect, Store, Analyze, Improve*
