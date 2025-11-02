# Implementation Roadmap - 12 Week MVP Launch

**Status:** Ready to Execute
**Duration:** 12 weeks
**Cost:** ~$100-150 (development + MVP launch)
**Complexity:** Medium (9 phases, modular architecture)

---

## 🎯 Sequential Implementation Strategy

### Phase Overview

```
Week 1-2:   Project Setup & Database
Week 3-4:   Phase 1-2 (Keyword Discovery & Deduplication)
Week 5-6:   Phase 3-4 (SERP Scraping & Tone Detection)
Week 7-8:   Phase 5-6 (Topic Clustering & Content Generation)
Week 9-10:  Phase 7-8 (Image Generation & Schema Analysis)
Week 11-12: Phase 9 (WordPress Publishing & QA)
```

---

## 📁 Project Structure

```
xhumans/
├── README.md (GitHub entry point)
├── .gitignore
├── .env.example
├── requirements.txt
├── setup.py
│
├── config/
│   ├── __init__.py
│   ├── settings.py (environment config)
│   ├── database.py (SQLAlchemy setup)
│   └── logging.py (logging configuration)
│
├── src/
│   ├── __init__.py
│   │
│   ├── database/
│   │   ├── __init__.py
│   │   ├── models.py (SQLAlchemy ORM models)
│   │   ├── migrations.py (database setup)
│   │   └── utils.py (database helpers)
│   │
│   ├── phase1_keywords/
│   │   ├── __init__.py
│   │   ├── keyword_discovery.py (SERP-based discovery)
│   │   ├── discovery_pipeline.py (collection & merge logic)
│   │   └── test_discovery.py (unit tests)
│   │
│   ├── phase2_dedup/
│   │   ├── __init__.py
│   │   ├── deduplicator.py (dedup logic)
│   │   ├── opportunity_scorer.py (scoring formula)
│   │   └── test_dedup.py
│   │
│   ├── phase3_serp/
│   │   ├── __init__.py
│   │   ├── serp_collector.py (CamoufoxBrowser scraper)
│   │   ├── proxy_manager.py (proxy rotation)
│   │   └── test_serp.py
│   │
│   ├── phase4_tone/
│   │   ├── __init__.py
│   │   ├── tone_analyzer.py (SERP-based tone detection)
│   │   ├── tone_consistency.py (validation)
│   │   └── test_tone.py
│   │
│   ├── phase5_clustering/
│   │   ├── __init__.py
│   │   ├── topic_clusterer.py (clustering algorithm)
│   │   ├── article_generator.py (title generation)
│   │   └── test_clustering.py
│   │
│   ├── phase6_content/
│   │   ├── __init__.py
│   │   ├── content_generator.py (AI content generation)
│   │   ├── prompt_builder.py (dynamic prompts)
│   │   ├── content_balancer.py (human+engine optimization)
│   │   └── test_content.py
│   │
│   ├── phase7_image/
│   │   ├── __init__.py
│   │   ├── image_generator.py (Gemini Image Flash)
│   │   ├── prompt_engineer.py (image prompts)
│   │   └── test_image.py
│   │
│   ├── phase8_schema/
│   │   ├── __init__.py
│   │   ├── schema_scraper.py (extract schema from SERP)
│   │   ├── schema_analyzer.py (analyze patterns)
│   │   └── test_schema.py
│   │
│   ├── phase9_wordpress/
│   │   ├── __init__.py
│   │   ├── wp_publisher.py (WordPress REST API)
│   │   ├── wp_validator.py (post validation)
│   │   ├── scheduler.py (APScheduler integration)
│   │   └── test_wordpress.py
│   │
│   └── utils/
│       ├── __init__.py
│       ├── logger.py (structured logging)
│       ├── errors.py (custom exceptions)
│       ├── decorators.py (retry, timeout, cache)
│       └── validators.py (data validation)
│
├── tests/
│   ├── __init__.py
│   ├── conftest.py (pytest fixtures)
│   ├── unit/ (unit tests per phase)
│   ├── integration/ (cross-phase tests)
│   └── e2e/ (end-to-end tests)
│
├── scripts/
│   ├── init_db.py (initialize database)
│   ├── run_discovery.py (CLI for Keyword Discovery)
│   ├── run_pipeline.py (CLI for full pipeline)
│   ├── run_tests.py (test runner)
│   └── deploy.py (deployment script)
│
├── docs/
│   ├── API.md (API documentation)
│   ├── DATABASE.md (schema docs)
│   ├── DEPLOYMENT.md (deployment guide)
│   └── TROUBLESHOOTING.md (common issues)
│
└── .github/
    ├── workflows/
    │   ├── ci.yml (CI/CD pipeline)
    │   └── deploy.yml (auto-deployment)
    └── ISSUE_TEMPLATE/
        ├── bug_report.md
        └── feature_request.md
```

---

## 📅 Week-by-Week Execution Plan

### **WEEK 1-2: Project Setup & Database Foundation**

**Goals:**
- ✅ Setup development environment
- ✅ Create SQLite database locally
- ✅ Implement ORM models (SQLAlchemy)
- ✅ Create GitHub repo with CI/CD

**Deliverables:**

```python
# config/settings.py
class Config:
    ENV = "development"
    DATABASE_URL = "sqlite:///xhumans.db"
    LOG_LEVEL = "INFO"

class ProductionConfig(Config):
    ENV = "production"
    DATABASE_URL = os.getenv("DATABASE_URL")  # Supabase

# src/database/models.py
class TargetKeyword(Base):
    __tablename__ = "target_keywords"
    id: int = Column(Integer, primary_key=True)
    keyword: str = Column(String(500), unique=True)
    volume: int = Column(Integer)
    difficulty: int = Column(Integer)
    opportunity_score: float = Column(Float)
    status: str = Column(String(20), default="pending")
    created_date: datetime = Column(DateTime, default=datetime.now)

class SerpData(Base):
    __tablename__ = "serp_data"
    id: int = Column(Integer, primary_key=True)
    keyword_id: int = Column(Integer, ForeignKey("target_keywords.id"))
    data: dict = Column(JSON)  # All SERP data as JSON
    collected_date: datetime = Column(DateTime, default=datetime.now)

# Create more models: GeneratedContent, FeaturedImages, WordPressPosts
```

**Testing:**
```bash
pytest tests/unit/test_database.py -v
# Test: Create/read/update/delete operations
# Test: Relationships between tables
```

**Deliverables:**
- ✅ GitHub repo initialized
- ✅ SQLite database schema created
- ✅ CI/CD pipeline configured (GitHub Actions)
- ✅ Development environment documented

**Risks & Mitigations:**
- Risk: Database schema changes → Mitigation: Use Alembic for migrations
- Risk: API keys exposed → Mitigation: Use .env.example template

---

### **WEEK 3-4: Phase 1 & 2 (Keyword Discovery & Deduplication)**

**Goals:**
- ✅ Implement SERP-based Keyword Discovery module
- ✅ Discover keywords from competitor domains/pages
- ✅ Implement deduplication & (optional) opportunity proxy scoring
- ✅ Export target_keywords.csv

**Implementation:**

```python
# src/phase1_keywords/keyword_discovery.py
import asyncio
from typing import List, Dict

class KeywordDiscovery:
    """
    Provider-agnostic SERP Keyword Discovery:
    - Autosuggest
    - Related Searches
    - People Also Ask (PAA)
    - Top-N page term extraction
    """

    def __init__(self, throttle_ms: int = 500, search_engine: str = "google"):
        self.throttle_ms = throttle_ms
        self.search_engine = search_engine

    async def autosuggest(self, seed: str) -> List[Dict]:
        # Return: [{'keyword': '...', 'source_provider': 'serp_autosuggest', 'signal_type': 'suggestion'}]
        ...

    async def related_searches(self, seed: str) -> List[Dict]:
        # Scrape related searches from SERP footer
        ...

    async def paa_questions(self, seed: str) -> List[Dict]:
        # Return PAA questions with optional short answers
        ...

    async def extract_terms_from_top_pages(self, seed: str, top_n: int = 10) -> List[Dict]:
        # Extract frequent terms from titles/H1/H2 via TF-IDF/bigrams
        ...

    async def collect(self, seed: str) -> List[Dict]:
        # Merge signals, dedup by 'keyword', and annotate provenance
        ...

async def discover_from_seeds(seeds: List[str], throttle_ms: int = 500) -> List[Dict]:
    kd = KeywordDiscovery(throttle_ms=throttle_ms)
    all_candidates: List[Dict] = []
    for seed in seeds:
        candidates = await kd.collect(seed)
        all_candidates.extend(candidates)
    # Optional: global dedup/normalize here
    return all_candidates

# src/phase2_dedup/deduplicator.py
class Deduplicator:
    def deduplicate(self, keywords: List[Dict]) -> List[Dict]:
        """
        Remove duplicates, keep highest volume
        """
        seen = {}
        for kw in keywords:
            if kw['keyword'] not in seen:
                seen[kw['keyword']] = kw
            else:
                # Keep highest volume
                if kw['volume'] > seen[kw['keyword']]['volume']:
                    seen[kw['keyword']] = kw

        return list(seen.values())

class OpportunityScorer:
    def score(self, keywords: List[Dict]) -> List[Dict]:
        """
        Score: (Volume / (Difficulty + 1)) × Intent_Weight
        """
        intent_weights = {
            'commercial': 1.5,
            'transactional': 1.4,
            'informational': 1.0,
            'navigational': 0.8
        }

        scored = []
        for kw in keywords:
            intent = self._detect_intent(kw['keyword'])
            weight = intent_weights.get(intent, 1.0)

            score = (kw['volume'] / (kw['difficulty'] + 1)) * weight

            kw['opportunity_score'] = score
            kw['intent'] = intent
            scored.append(kw)

        # Sort by opportunity score (descending)
        return sorted(scored, key=lambda x: x['opportunity_score'], reverse=True)
```

**Testing:**
```python
# tests/unit/test_discovery.py
@pytest.mark.asyncio
async def test_discovery():
    candidates = await discovery.discover("example.com")
    assert len(candidates) > 0
    assert 'keyword' in candidates[0]
    assert 'volume' in candidates[0] or 'intent_inferred' in candidates[0]

def test_deduplication():
    dedup = Deduplicator()
    keywords = [
        {'keyword': 'ml', 'volume': 1000},
        {'keyword': 'ml', 'volume': 500}  # Lower volume
    ]
    result = dedup.deduplicate(keywords)
    assert len(result) == 1
    assert result[0]['volume'] == 1000

def test_opportunity_scoring():
    scorer = OpportunityScorer()
    keywords = [
        {'keyword': 'machine learning', 'volume': 1000, 'difficulty': 50}
    ]
    scored = scorer.score(keywords)
    assert scored[0]['opportunity_score'] > 0
```

**Deliverables:**
- ✅ Keyword Discovery module working
- ✅ Discovered 100 test keywords
- ✅ Deduplication working
- ✅ Opportunity scoring implemented
- ✅ target_keywords.csv exported

---

### **WEEK 5-6: Phase 3 & 4 (SERP Scraping & Tone Detection)**

**Implementation:**

```python
# src/phase3_serp/serp_collector.py
class CamoufoxSerpCollector:
    async def collect_serp_data(self, keyword: str) -> Dict:
        """
        Scrape SERP using CamoufoxBrowser
        """
        browser = await launch(
            fingerprint={
                "screen": {"width": 1920, "height": 1080},
                "timezone": "America/New_York",
                "language": "en-US"
            },
            headless=True
        )

        try:
            page = await browser.new_page()
            await page.goto(f"https://www.google.com/search?q={keyword}")

            # Extract top 10 results
            organic = await self._extract_organic(page)

            # Extract PAA
            paa = await self._extract_paa(page)

            # Extract AI Overview
            ai_overview = await self._extract_ai_overview(page)

            return {
                'keyword': keyword,
                'organic_results': organic,
                'paa_questions': paa,
                'ai_overview': ai_overview,
                'collected_at': datetime.now().isoformat()
            }
        finally:
            await browser.close()

# src/phase4_tone/tone_analyzer.py
class ToneAnalyzer:
    async def analyze_tone(self, serp_data: Dict) -> Dict:
        """
        Analyze tone from top 3 ranking articles
        """
        tone_signals = {
            'formality_score': 0,
            'passive_voice_percent': 0,
            'contractions_used': False,
            'academic_markers': 0
        }

        # Analyze each of top 3 results
        for result in serp_data['organic_results'][:3]:
            url = result['url']
            text = await self._fetch_article_text(url)

            # Calculate metrics
            formality = self._calculate_formality(text)
            passive = self._calculate_passive_voice(text)
            contractions = self._has_contractions(text)
            academic = self._count_academic_markers(text)

            tone_signals['formality_score'] += formality
            tone_signals['passive_voice_percent'] += passive
            tone_signals['academic_markers'] += academic
            if contractions:
                tone_signals['contractions_used'] = True

        # Average
        tone_signals['formality_score'] /= 3

        # Classify tone
        tone = self._classify_tone(tone_signals)

        return tone_signals | {'tone': tone}
```

**Deliverables:**
- ✅ SERP scraping with CamoufoxBrowser working
- ✅ Proxy rotation implemented
- ✅ Tone detection working
- ✅ 50 keywords with SERP data & tone

---

### **WEEK 7-8: Phase 5 & 6 (Topic Clustering & Content Generation)**

**Implementation:**

```python
# src/phase5_clustering/topic_clusterer.py
class TopicClusterer:
    def cluster(self, serp_data: Dict) -> Dict:
        """
        Identify natural topic clusters (2-3 articles per keyword)
        """
        topics = self._extract_topics_from_serp(serp_data['organic_results'])
        paa = serp_data['paa_questions']

        # Score topics
        topic_scores = {}
        for topic_name, items in topics.items():
            score = sum(1/item.get('position', 10) for item in items)
            topic_scores[topic_name] = {
                'score': score,
                'importance': 'critical' if score > 3 else 'important'
            }

        # Group into clusters
        clusters = []
        current = {'topics': [], 'estimated_words': 0}

        for topic_name, score_data in sorted(
            topic_scores.items(),
            key=lambda x: x[1]['score'],
            reverse=True
        ):
            topic_words = 500 + (100 * len(topics[topic_name]))

            if current['estimated_words'] + topic_words > 2500:
                if current['topics']:
                    clusters.append(current)
                current = {'topics': [], 'estimated_words': 0}

            current['topics'].append({
                'name': topic_name,
                'items': topics[topic_name],
                'words': topic_words
            })
            current['estimated_words'] += topic_words

        if current['topics']:
            clusters.append(current)

        return {
            'keyword': serp_data['keyword'],
            'clusters': clusters,
            'total_articles': len(clusters)
        }

# src/phase6_content/content_generator.py
class ContentGenerator:
    async def generate(self, keyword: str, serp_data: Dict, tone: Dict) -> List[Dict]:
        """
        Generate 2-3 articles per keyword
        """
        clusters = self.clusterer.cluster(serp_data)
        articles = []

        for cluster_idx, cluster in enumerate(clusters['clusters']):
            # Build prompt
            prompt = self.prompt_builder.build(
                keyword=keyword,
                cluster=cluster,
                tone=tone,
                serp_data=serp_data
            )

            # Generate content
            response = await self.ai_client.generate(
                prompt=prompt,
                temperature=0.7,
                max_tokens=2500
            )

            articles.append({
                'cluster_id': cluster_idx,
                'keyword': keyword,
                'title': response.get('title'),
                'body': response.get('body'),
                'word_count': len(response.get('body', '').split())
            })

        return articles
```

**Deliverables:**
- ✅ Topic clustering working
- ✅ Content generation for multiple articles
- ✅ 50 keywords → 100-150 articles generated

---

### **WEEK 9-10: Phase 7 & 8 (Image Generation & Schema Analysis)**

**Implementation:**

```python
# src/phase7_image/image_generator.py
class GeminiImageFlashGenerator:
    async def generate(self, article: Dict) -> Dict:
        """
        Generate image using Gemini Image Flash
        """
        prompt = self.prompt_engineer.build(article)

        # Call Gemini Image Flash
        response = await self.gemini_client.generate_image(
            prompt=prompt,
            size="1200x675",
            quality="hd"
        )

        # Convert to base64
        image_base64 = base64.b64encode(response).decode()

        # Upload to WordPress
        upload_result = await self.wp_uploader.upload(
            image_base64=image_base64,
            title=article['title'],
            alt_text=f"Featured image for {article['title']}"
        )

        return {
            'media_id': upload_result['media_id'],
            'image_url': upload_result['url'],
            'cost': 0.0009
        }

# src/phase8_schema/schema_scraper.py
class SchemaScraper:
    async def scrape_schemas(self, serp_data: Dict) -> Dict:
        """
        Extract schema markup from top 10 results
        """
        schemas = []

        for result in serp_data['organic_results']:
            url = result['url']

            # Launch browser
            browser = await launch()
            page = await browser.new_page()
            await page.goto(url)

            # Extract JSON-LD
            json_ld = await page.evaluate("""
                () => {
                    const scripts = Array.from(document.querySelectorAll('script[type="application/ld+json"]'));
                    return scripts.map(s => JSON.parse(s.textContent));
                }
            """)

            schemas.append({
                'url': url,
                'schemas': json_ld,
                'completeness': self._analyze_completeness(json_ld)
            })

            await browser.close()

        return {
            'keyword': serp_data['keyword'],
            'schemas': schemas,
            'recommendations': self._recommend_schemas(schemas)
        }
```

**Deliverables:**
- ✅ Image generation working
- ✅ 100-150 images generated
- ✅ Schema scraping & analysis complete

---

### **WEEK 11-12: Phase 9 (WordPress Publishing & QA)**

**Implementation:**

```python
# src/phase9_wordpress/wp_publisher.py
class WordPressPublisher:
    async def publish(self, article: Dict, image: Dict) -> Dict:
        """
        Publish article to WordPress
        """
        # Create post
        post_data = {
            'title': article['title'],
            'content': article['body'],
            'status': 'draft',  # Draft first for review
            'featured_media': image['media_id']
        }

        response = await self.wp_client.create_post(post_data)

        return {
            'post_id': response['id'],
            'url': response['link'],
            'status': 'draft'
        }

# src/phase9_wordpress/scheduler.py
class PublishingScheduler:
    def __init__(self):
        self.scheduler = AsyncIOScheduler()

    def schedule_daily_publish(self):
        """
        Publish 1 article/day at 9 AM
        """
        self.scheduler.add_job(
            self._publish_next_article,
            'cron',
            hour=9,
            minute=0,
            id='daily_publish'
        )
        self.scheduler.start()

    async def _publish_next_article(self):
        # Get next pending article
        article = await self.db.query(GeneratedContent).filter(
            status='pending'
        ).first()

        if article:
            # Publish
            result = await self.publisher.publish(article)

            # Mark as published
            article.status = 'published'
            article.wordpress_post_id = result['post_id']
            await self.db.commit()
```

**Testing:**

```python
# tests/integration/test_full_pipeline.py
@pytest.mark.asyncio
async def test_full_pipeline_e2e():
    """Test complete pipeline: keyword → article → published"""

    # 1. Discover keywords
    candidates = await discovery.discover("example.com")
    assert len(candidates) > 0

    # 2. Save to database
    db.target_keywords.insert({'keyword': candidates[0]['keyword']})

    # 3. Scrape SERP
    serp = await scraper.collect_serp_data(candidates[0]['keyword'])
    assert 'organic_results' in serp

    # 4. Detect tone
    tone = await analyzer.analyze_tone(serp)
    assert 'tone' in tone

    # 5. Cluster topics
    clusters = clusterer.cluster(serp)
    assert len(clusters['clusters']) > 0

    # 6. Generate content
    articles = await generator.generate(
        keywords[0]['keyword'],
        serp,
        tone
    )
    assert len(articles) > 0

    # 7. Generate images
    for article in articles:
        image = await image_gen.generate(article)
        assert 'media_id' in image

    # 8. Publish
    for article in articles:
        result = await publisher.publish(article)
        assert 'post_id' in result
```

**Deliverables:**
- ✅ All 9 phases integrated
- ✅ 100+ articles published to WordPress
- ✅ Full MVP tested & working
- ✅ Performance benchmarks met

---

## 🚀 Execution Checklist

### **Critical Path:**

```
Week 1-2:  Database setup (BLOCKING for all phases)
Week 3-4:  Discovery + Dedup (BLOCKING for SERP phase)
Week 5-6:  SERP + Tone (BLOCKING for clustering)
Week 7-8:  Clustering + Content (depends on SERP)
Week 9-10: Images + Schema (can run parallel with content)
Week 11-12: Publishing + QA (final integration)
```

### **Parallel Tracks:**

```
Track 1 (Core):
  Week 1-2 → Week 3-4 → Week 5-6 → Week 7-8 → Week 11-12

Track 2 (Support):
  Week 7-8 (Images) can run parallel with Week 7-8 (Content)
  Week 9-10 (Schema) can run parallel with Week 9-10 (Content)
```

---

## 🔍 Testing Strategy

### **Unit Tests:**
```
✅ Keyword Discovery module
✅ Deduplication logic
✅ Scoring algorithm
✅ Database ORM operations
✅ Tone detection
✅ Topic clustering
✅ Content generation (mock Gemini)
✅ Image generation (mock Gemini)
```

### **Integration Tests:**
```
✅ Discovery → Database flow
✅ SERP → Tone → Clustering flow
✅ Content → Images → WordPress flow
```

### **E2E Tests:**
```
✅ Full pipeline: keyword → published article
✅ Multiple keywords in parallel
✅ Error recovery & retries
```

### **Performance Tests:**
```
✅ SERP scraping: < 5s per keyword
✅ Content generation: < 3m per article
✅ Image generation: < 30s per image
✅ Database queries: < 1ms per query
```

---

## 📊 Success Criteria

```
Week 2:   ✅ Database operational
Week 4:   ✅ 100 keywords discovered
Week 6:   ✅ 100 keywords with SERP data
Week 8:   ✅ 150 articles generated
Week 10:  ✅ 150 articles with images
Week 12:  ✅ 50 articles published to WordPress
```

**Performance Targets:**
- Cost: < $150 for MVP
- Time per article: < 5 minutes (queue processing)
- Success rate: > 95%
- Database size: < 500 MB

---

## 🛠️ Tools & Technologies

```
Framework:        FastAPI (async Python)
Database (Dev):   SQLite
Database (Prod):  Supabase (PostgreSQL)
ORM:              SQLAlchemy
SERP Scraping:    CamoufoxBrowser + Playwright
Content Gen:      Gemini API
Images:           Gemini Image Flash
WordPress:        REST API
Scheduling:       APScheduler
Queue:            Redis RQ (optional, can add later)
Testing:          pytest
CI/CD:            GitHub Actions
```

## 🧩 Modular Architecture & Extension Points

Extension points (contracts + adapters):
- Discovery: IDiscoveryProvider (SERP-based default; ganti dengan provider lain jika perlu)
- SERP: ISerpCollector (default Camoufox; bisa tambah Playwright-vanilla atau headless-chrome)
- Tone: IToneAnalyzer (algoritma alternatif/ML dapat di-plug-in)
- Content: IContentGenerator (Gemini/ChatGPT/OpenRouter sebagai adapters)
- Image: IImageGenerator (Gemini Image Flash atau provider lain)
- Queue/Orchestrator: tetap agnostik terhadap implementasi modul (job payload pakai schema stabil)

Factories & DI:
- factories.py menyediakan get_*() untuk tiap kontrak
- pipeline/bootstrap.py melakukan wiring berdasarkan .env (tanpa hard-coding)

Integrasi lintas proyek:
- Reuse contracts + factories + pipeline/bootstrap
- Tambahkan adapters baru di folder providers/collectors/
- Pastikan output schema antar fase tetap sama → minim friksi integrasi

Deliverables tambahan (modularity):
- [ ] Define semua contracts per modul
- [ ] Implement factories.py dan pipeline/bootstrap.py
- [ ] Tuliskan Adapter Guide (1 halaman) untuk menambah provider baru
- [ ] Unit tests untuk DI (swap provider via env)

---


## 🎯 Next Immediate Steps

1. Create GitHub repo
2. Setup development environment
3. Create requirements.txt
4. Write database models
5. Implement Keyword Discovery module
6. Begin Week 1-2 tasks

Ready to execute? Create GitHub repo and start coding!

