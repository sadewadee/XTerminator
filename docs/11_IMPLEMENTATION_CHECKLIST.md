## Claude Implementation Status Update (Nov 1, 2025)

Summary
- Audited implemented modules and mapped to documentation expectations using path:line citations.
- Status reflects current code presence and TODOs. Items not found in the repository are labeled “not found in repo”.

Phase Status Overview
- Phase 0: Environment Setup → in progress
  - Implemented: [Settings](src/config/settings.py:18), [logging setup](src/config/logging_config.py:13), [DB engine/session](src/database/connection.py:9)
  - Pending: Redis install/run, environment variable verification, external API key validations

- Phase 1: Keyword Discovery (SERP-based) → in progress
  - Implemented: [KeywordDiscovery](src/phase1_keywords/discovery.py:14) with methods for autosuggest, related, PAA, top terms
  - TODO: parsing stubs → [_parse_autosuggest()](src/phase1_keywords/discovery.py:178), [_parse_related_searches()](src/phase1_keywords/discovery.py:183), [_parse_paa()](src/phase1_keywords/discovery.py:188), [_extract_top_terms()](src/phase1_keywords/discovery.py:193)
  - Note: Implemented as discovery.py (docs reference keyword_discovery.py)

- Phase 2: Deduplication & Opportunity Scoring → in progress
  - Implemented: [Deduplicator.deduplicate_and_score()](src/phase2_dedup/deduplicator.py:22), [_calculate_score()](src/phase2_dedup/deduplicator.py:53)
  - Formula aligns with docs: (Volume / (Difficulty + 1)) × Intent_Weight
  - Pending: Data validation CSV generation and tests

- Phase 3: SERP Data Collection → in progress
  - Implemented: [SerpScraper.scrape()](src/phase3_serp/scraper.py:21) using Scrapling + proxy rotation
  - Proxy rotation implemented: [ProxyManager.get_proxy()](src/core/proxy_manager.py:25)
  - TODO: extraction stubs → [_extract_organic()](src/phase3_serp/scraper.py:66), [_extract_ai_overview()](src/phase3_serp/scraper.py:71), [_extract_paa()](src/phase3_serp/scraper.py:76), [_extract_featured_snippet()](src/phase3_serp/scraper.py:81), [_extract_related()](src/phase3_serp/scraper.py:86)
  - Note: Implemented as scraper.py (docs reference serp_collector.py)

- Phase 4: Tone Detection → pending
  - Files present: [__init__.py](src/phase4_tone/__init__.py:1)
  - Implementation of ToneAnalyzer not found in repo

- Phase 5: Topic Clustering → pending
  - Directory exists; implementation files not inventoried; mark pending

- Phase 6: Content Generation → pending
  - Directory exists; implementation not inventoried; mark pending

- Phase 7: Image Generation → pending
  - Directory exists; implementation not inventoried; mark pending

- Phase 8: Schema Markup → pending
  - Directory exists; implementation not inventoried; mark pending

- Phase 9: WordPress Publishing → pending
  - Directory exists; implementation not inventoried; mark pending

Core Services
- Proxy rotation: [ProxyManager](src/core/proxy_manager.py:10) implemented
- AI routing with fallbacks: [AIServiceRouter](src/core/ai_router.py:9) implemented
- Queue/Orchestration: [QueueManager](src/core/__init__.py:5) and [JobOrchestrator](src/core/__init__.py:6) referenced but not found in repo (“not found in repo”)

Not Found in Repo
- QueueManager: src/core/queue_manager.py → not found in repo
- JobOrchestrator: src/core/orchestrator.py → not found in repo
- CLAUDE.md and QUICK_START.md referenced by [00_START_HERE.md](docs/00_START_HERE.md:24) → not found in repo

Alignment Notes
- File naming differs from docs (discovery.py vs keyword_discovery.py; scraper.py vs serp_collector.py). Normalize names or update documentation references to match actual filenames.
- Phase 1 & 3 contain TODO parsing/extraction. Implement selectors consistent with [09_COMPLETE_FLOW_GUIDE.md](docs/09_COMPLETE_FLOW_GUIDE.md:397) and [08_SERP_SCRAPING_STRATEGY.md](docs/08_SERP_SCRAPING_STRATEGY.md:100) to achieve target success rates.

Proposed Next Updates (Checklist Adjustments)
- Mark Phase 1, Phase 2, Phase 3 items as “in progress” in the checklist where code exists but stubs remain.
- Mark Queue/Orchestrator tasks as “not found in repo” until modules are added.
- Add notes beside tasks with differing filenames to avoid ambiguity in future PRs.

Audit References
- Settings and environment: [src/config/settings.py](src/config/settings.py:18)
- Logging: [src/config/logging_config.py](src/config/logging_config.py:13)
- DB engine/session: [src/database/connection.py](src/database/connection.py:9)
- ORM models: [src/database/models.py](src/database/models.py:9)
- Keyword discovery: [src/phase1_keywords/discovery.py](src/phase1_keywords/discovery.py:14)
- Dedup scorer: [src/phase2_dedup/deduplicator.py](src/phase2_dedup/deduplicator.py:12)
- SERP scraper: [src/phase3_serp/scraper.py](src/phase3_serp/scraper.py:14)
- Proxy manager: [src/core/proxy_manager.py](src/core/proxy_manager.py:10)
- AI router: [src/core/ai_router.py](src/core/ai_router.py:9)
- Claude local permissions: [.claude/settings.local.json](.claude/settings.local.json:1)
# Implementation Checklist - GEO + E-E-A-T Pipeline

**Status:** Ready for MVP Launch
**Date:** Nov 1, 2025
**Version:** 1.0

---

## 📋 Phase 0: Environment Setup (Prerequisites)

### API & Account Setup
- [ ] **SERP Keyword Discovery** - No external API key required
  - Signals: Autosuggest, Related Searches, PAA, Top-N terms
  - Config: SERP_THROTTLE_MS=500, SEARCH_ENGINE=google
  - Test: `python -c "print('discovery ready')"`

- [ ] **Google Gemini API** - Get API key
  - Website: https://ai.google.com
  - Free tier: 60 requests/minute
  - Cost: $0 for MVP (free tier sufficient for 1 article/day)
  - Test: `curl https://generativelanguage.googleapis.com/v1beta/models/gemini-pro:generateContent?key=YOUR_KEY`

- [ ] **ChatGPT API** (Optional) - Get API key
  - Website: https://openai.com
  - Cost: ~$0.01-0.05 per article (gpt-3.5-turbo)
  - Test: `python -c "import openai; openai.ChatCompletion.create(model='gpt-3.5-turbo', messages=[])"`

- [ ] **OpenRouter** (Optional) - Get API key
  - Website: https://openrouter.ai
  - Cost: Varies by model
  - Test: `curl https://openrouter.ai/api/v1/models`

- [ ] **Banana AI** - Get API key & model ID
  - Website: https://app.banana.dev
  - Model: Stable Diffusion (free tier)
  - Cost: $0.001-0.01 per image
  - Test: `python -c "from banana_dev import client; client.run()"`

- [ ] **WordPress Site Setup**
  - Create Application Password: Settings → Apps/Security → Create Password
  - Get REST API endpoint: `https://yoursite.com/wp-json/`
  - Get user ID (usually 1 for admin)
  - Test: `curl -u username:password https://yoursite.com/wp-json/wp/v2/users/me`

- [ ] **Bright Data or Smartproxy** (For SERP proxy)
  - Option A: Bright Data free trial (100GB residential proxies)
    - Website: https://brightdata.com
    - Signup: Create free account, claim 100GB trial
    - Cost: $0 (trial covers 3-4 months of scraping)

  - Option B: Smartproxy ($5/month)
    - Website: https://smartproxy.com
    - Signup: Create account
    - Cost: $5/month

  - Test: `curl -x http://proxy:port http://example.com`

### System Dependencies
- [ ] **Python 3.10+** - Already installed?
  - Test: `python --version`

- [ ] **Redis** - For queue orchestration
  - Install: `brew install redis` (macOS) or `sudo apt-get install redis-server` (Linux)
  - Start: `redis-server`
  - Test: `redis-cli ping` → should return `PONG`

- [ ] **Firefox** - For CamoufoxBrowser
  - Install: `camoufox --install` (auto-downloads anti-detect Firefox)
  - Verify: `which firefox`

### Python Environment
- [ ] **Create virtual environment**
  ```bash
  python -m venv venv
  source venv/bin/activate  # macOS/Linux
  # or
  venv\Scripts\activate  # Windows
  ```

- [ ] **Install dependencies**
  ```bash
  pip install -r requirements.txt
  ```

  Required packages:
  - camoufox (SERP scraping)
  - playwright (browser automation)
  - redis (queue)
  - rq (queue management)
  - requests (HTTP)
  - beautifulsoup4 (HTML parsing)
  - google-generativeai (Gemini)
  - openai (ChatGPT)
  - wordpress-api (WordPress)
  - aiohttp (async HTTP)
  - python-dotenv (environment vars)
  - apscheduler (scheduling)

### Environment Configuration
- [ ] **Create .env file**
  ```bash
  # SERP Discovery
  SERP_THROTTLE_MS=500
  SEARCH_ENGINE=google
  
  # AI Providers
  AI_PROVIDER=gemini  # or chatgpt, openrouter
  GEMINI_API_KEY=your_gemini_key
  CHATGPT_API_KEY=your_openai_key
  OPENROUTER_API_KEY=your_openrouter_key

  # Image Generation
  BANANA_API_KEY=your_banana_key
  BANANA_MODEL_KEY=your_model_key

  # WordPress
  WORDPRESS_URL=https://yoursite.com
  WORDPRESS_USERNAME=admin
  WORDPRESS_PASSWORD=your_app_password
  WORDPRESS_PUBLISH_TIME=09:00  # 9 AM

  # SERP Scraping
  USE_PROXY=true
  PROXY_TYPE=brightdata  # or smartproxy, free
  PROXY_URL=http://proxy:port

  # Redis
  REDIS_HOST=localhost
  REDIS_PORT=6379
  REDIS_DB=0

  # Settings
  ENVIRONMENT=development  # or production
  LOG_LEVEL=INFO
  ```

- [ ] **Test environment variables**
  ```bash
  python -c "from dotenv import load_dotenv; load_dotenv(); print('✓ .env loaded')"
  ```

---

## 🧩 Architecture Contracts & Factories (Modularity Tasks)

- [ ] Define contracts (interfaces)
  - `discovery/contracts.py`: IDiscoveryProvider.collect(seed) -> list[dict]
  - `serp/contracts.py`: ISerpCollector.collect_serp_data(keyword) -> dict
  - `tone/contracts.py`: IToneAnalyzer.analyze_tone(serp_data) -> dict
  - `content/contracts.py`: IContentGenerator.generate(keyword, serp_data, tone) -> list[dict]
  - `image/contracts.py`: IImageGenerator.generate(article) -> dict

- [ ] Implement factories (DI)
  - `factories.py`: get_serp_collector(method), get_content_generator(provider), dst.
  - `pipeline/bootstrap.py`: wiring berdasarkan .env (tanpa hard-coding)

- [ ] Create default adapters
  - SERP: CamoufoxSerpCollector implements ISerpCollector
  - Content: GeminiContentGenerator + ChatGPTContentGenerator implements IContentGenerator

- [ ] Tests (swap providers via env)
  - Test: ganti `SERP_SCRAPING_METHOD` camoufox → playwright-vanilla (adapter stub)
  - Test: ganti `AI_PROVIDER` gemini → chatgpt; pastikan pipeline tetap jalan

- [ ] Integration notes
  - Dokumentasikan cara menambahkan adapter baru (1 halaman “Adapter Guide”)
  - Standarisasi IO schema antar modul (raw_keywords → target_keywords → serp_data → tone → articles)

---

## 📌 Phase 1: Keyword Discovery (SERP-based)

### Code Implementation
- [ ] **Create `keyword_discovery.py`** - SERP-based discovery
  - Reference: `02_MOZ_API_GUIDE.md`
  - Implements: KeywordDiscovery class with collect() and discover_from_seeds()
  - Test: Discover keywords from 3 test competitor domains

- [ ] **Create `keyword_processor.py`** - Keyword processing
  - Implements:
    - Deduplication (remove exact matches)
    - Opportunity scoring: `(Volume / (Difficulty + 1)) × Intent_Weight` if volume/difficulty estimated or proxy metrics
    - Output: `target_keywords.csv` with columns: keyword, intent_inferred, term_frequency, opportunity_score (optional)

- [ ] **Create `test_discovery.py`** - Unit tests
  - Test: Discovery aggregation (autosuggest, related, PAA, top terms)
  - Test: Deduplication logic
  - Test: Opportunity scoring

### Data Validation
- [ ] **Verify `target_keywords.csv` output**
  - Check: All keywords have volume, difficulty, opportunity_score
  - Check: Sorted by opportunity_score (descending)
  - Check: No duplicates
  - Sample: First 5 rows should look like:
    ```
    keyword,volume,difficulty,opportunity_score,intent
    "best machine learning course",1200,42,25.4,informational
    "machine learning tutorial",950,38,21.3,informational
    ...
    ```

---

## 🔍 Phase 2: SERP Data Collection (CamoufoxBrowser)

### Code Implementation
- [ ] **Create `serp_collector.py`** - SERP scraping
  - Reference: `08_SERP_SCRAPING_STRATEGY.md`
  - Implements: CamoufoxSerpCollector class
  - Extracts: AI Overview, Top 10 Results, PAA (8 questions), Featured Snippet

- [ ] **Create `serp_processor.py`** - SERP data processing
  - Validates: All SERP data present
  - Normalizes: Format consistency
  - Stores: JSON files per keyword in `serp_data/` directory

- [ ] **Create `proxy_manager.py`** - Proxy rotation
  - Implements: Free proxy or Bright Data/Smartproxy rotation
  - Error handling: Retry with different proxy on failure

### Configuration
- [ ] **Install CamoufoxBrowser**
  ```bash
  pip install camoufox
  camoufox --install  # Downloads anti-detect Firefox
  ```

- [ ] **Test SERP collection**
  - Test: Single keyword SERP scraping
  - Verify: AI Overview extracted
  - Verify: Top 10 results extracted
  - Verify: PAA questions extracted
  - Verify: Featured snippet extracted
  - Success criteria: 95-98% success rate on 10 test keywords

---

## 📊 Phase 3: Tone Detection (SERP-Based)

### Code Implementation
- [ ] **Create `tone_analyzer.py`** - Tone extraction from SERP
  - Reference: `06_TONE_DETECTION_SYSTEM.md`
  - Implements: ToneAnalyzer class
  - Analyzes: Top 3 ranking articles
  - Outputs: tone_profile.json with:
    - tone (professional, casual, friendly, academic, etc.)
    - formality_score (0-100)
    - mood (helpful, authoritative, creative, etc.)
    - atmosphere (formal, informal, inspiring, etc.)
    - readability_level (easy, intermediate, advanced)

- [ ] **Create `tone_consistency_checker.py`** - Validate tone match
  - After content generation: Check if generated article matches tone profile
  - Flags: Any tone inconsistencies

### Testing
- [ ] **Test tone detection**
  - Test: Extract tone from 5 different keywords
  - Verify: Tone profile consistent with top 3 results
  - Fallback: If SERP-based fails, use intent-based detection

---

## ✍️ Phase 4: Content Generation (AI)

### Code Implementation
- [ ] **Create `content_generator.py`** - Article generation
  - Supports: Gemini, ChatGPT, OpenRouter
  - Input: keyword, serp_data, tone_profile
  - Output: Full article with:
    - Title (SEO-optimized)
    - Meta description
    - Sections (based on SERP structure)
    - FAQ (answers PAA questions)
    - Body content (2000-3500 words)

- [ ] **Create `content_enricher.py`** - Content enhancement
  - Adds: Citations/links to source articles
  - Adds: Related keywords
  - Humanization: Varies sentence length, adds transitions
  - GEO optimization: Targets Google SGE/Perplexity/ChatGPT

- [ ] **Create `prompt_builder.py`** - Dynamic prompt generation
  - Builds prompts based on:
    - Keyword intent
    - Tone profile
    - SERP structure
    - E-E-A-T signals
    - GEO best practices

### Testing
- [ ] **Test content generation**
  - Test: Generate article for test keyword
  - Verify: Word count 2000-3500
  - Verify: All PAA questions answered
  - Verify: Tone matches profile
  - Verify: E-E-A-T signals present

---

## 🖼️ Phase 5: Image Generation (Banana AI)

### Code Implementation
- [ ] **Create `image_prompt_generator.py`** - Smart prompting
  - Reference: `05_WORDPRESS_AUTOMATION.md`
  - Implements: BananaImagePromptGenerator class
  - Generates: Contextual prompts based on article

- [ ] **Create `image_generator.py`** - Banana AI integration
  - Calls: Banana AI API with generated prompt
  - Returns: Image URL
  - Downloads: Image to `featured_images/` directory

### Testing
- [ ] **Test image generation**
  - Test: Generate image for test article
  - Verify: Image relevant to topic
  - Verify: 1200x675px resolution
  - Verify: High quality output

---

## 📝 Phase 6: Schema Markup & Optimization

### Code Implementation
- [ ] **Create `schema_generator.py`** - Schema markup
  - Generates: 6 schema types
    1. Article (basic article schema)
    2. NewsArticle (if news-related)
    3. Author (with author info)
    4. Organization (site info)
    5. Breadcrumb (navigation schema)
    6. FAQPage (from PAA questions)

- [ ] **Create `geo_optimizer.py`** - GEO optimization
  - Targets: Google SGE, Perplexity, ChatGPT
  - Best practices: Clear definitions, FAQs, structured data

### Testing
- [ ] **Validate schema markup**
  - Test: Run Schema.org validator on generated markup
  - Verify: All 6 schema types present
  - Verify: No validation errors

---

## 🔄 Phase 7: Queue Orchestration (Redis RQ)

### Code Implementation
- [ ] **Create `queue_manager.py`** - Queue management
  - Reference: `07_QUEUE_ORCHESTRATION.md`
  - 7 queues: keywords, dedup, serp, tone, content, image, wordpress
  - Implements: QueueManager class with job tracking

- [ ] **Create `job_orchestrator.py`** - Job chaining
  - Implements: JobOrchestrator class
  - Auto-callbacks: Job chains automatically
  - Parallel execution: Multiple jobs run simultaneously

- [ ] **Create `publishing_scheduler.py`** - Daily publishing
  - Implements: APScheduler integration
  - Publishes: Exactly 1 article/day at 9 AM
  - Fallback: If queue has article, publish immediately

### Configuration
- [ ] **Set up Redis queue**
  ```bash
  # Terminal 1: Start Redis
  redis-server

  # Terminal 2: Start RQ Worker
  rq worker keywords dedup serp tone content image wordpress

  # Terminal 3: Start scheduler
  python publishing_scheduler.py
  ```

### Testing
- [ ] **Test queue orchestration**
  - Test: Submit job to keywords queue
  - Verify: Auto-chains to dedup queue
  - Verify: All jobs complete in sequence
  - Verify: No blocking between phases

---

## 📤 Phase 8: WordPress Publishing

### Code Implementation
- [ ] **Create `wordpress_publisher.py`** - Publishing
  - Reference: `05_WORDPRESS_AUTOMATION.md`
  - Implements: WordPressPublisher class
  - Uploads: Featured image
  - Publishes: Article with metadata
  - Sets: Categories, tags, featured image

- [ ] **Create `wordpress_validator.py`** - Post validation
  - Verifies: Article published successfully
  - Checks: Metadata correct
  - Validates: Featured image attached

### Testing
- [ ] **Test WordPress publishing**
  - Test: Publish test article to WordPress
  - Verify: Article appears on site
  - Verify: Featured image visible
  - Verify: Metadata correct (title, excerpt, categories)

---

## 🗄️ Database Setup

### Schema Design
- [ ] **Create database schema**
  - Reference: Updated from diagram analysis
  - Tables needed:
    1. COMPETITOR_DOMAINS (domain, industry, added_date)
    2. RAW_KEYWORDS (domain_id, keyword, volume, difficulty)
    3. TARGET_KEYWORDS (keyword, volume, difficulty, opportunity_score, intent, status)
    4. SERP_DATA (keyword_id, ai_overview, top_10_json, paa_json, featured_snippet)
    5. TONE_PROFILES (keyword_id, tone, formality_score, mood, atmosphere)
    6. GENERATED_CONTENT (keyword_id, title, meta_description, body, word_count)
    7. FEATURED_IMAGES (keyword_id, image_url, prompt_used)
    8. SCHEMA_MARKUP (keyword_id, article_schema, faq_schema, author_schema)
    9. PUBLISHING_QUEUE (article_id, status, scheduled_time, published_time)
    10. WORDPRESS_POSTS (article_id, wordpress_post_id, wordpress_url)
    11. QUEUE_JOBS (job_id, queue_name, status, result, started_at, completed_at)

- [ ] **Create database migrations**
  - Framework: SQLAlchemy or Django ORM
  - Create: `models.py` with all table definitions

---

## 📊 Monitoring & Logging

### Setup
- [ ] **Create logging system**
  - Framework: Python logging
  - Outputs: Logs for each phase
  - Monitoring: Track success rates per phase

- [ ] **Create metrics tracker**
  - Discovery: Keywords discovered, dedup rate
  - SERP: Success rate per keyword
  - Content: Word count, readability
  - Publishing: Articles published/day

---

## 🧪 End-to-End Testing

### MVP Test Run
- [ ] **Test with 5 competitor domains**
  - Phase 1: Discover keywords (should get 50-100 keywords)
  - Phase 2: SERP scrape (should have 95%+ success)
  - Phase 3: Detect tone (should match ranking articles)
  - Phase 4: Generate content (2000-3500 words)
  - Phase 5: Generate image (1200x675px)
  - Phase 6: Add schema markup
  - Phase 7: Queue orchestration (all jobs complete)
  - Phase 8: Publish to WordPress (1 article/day)

- [ ] **Validation checks**
  - Article word count: 2000-3500 ✓
  - All PAA questions answered ✓
  - Tone matches profile ✓
  - Schema markup valid ✓
  - Image relevant to topic ✓
  - WordPress post created ✓

---

## 🚀 Production Deployment

### Pre-Launch
- [ ] **Security audit**
  - No API keys in code ✓ (use .env)
  - No hardcoded URLs ✓
  - Input validation ✓
  - Error handling ✓

- [ ] **Performance testing**
  - Time per article: < 5 minutes (queue processing)
  - Success rate: > 95%
  - Cost per article: < $1

- [ ] **Backup strategy**
  - Backup: Database daily
  - Backup: Generated articles
  - Rollback: If publish fails, queue for next day

### Launch
- [ ] **Set production environment**
  ```bash
  export ENVIRONMENT=production
  ```

- [ ] **Start production services**
  ```bash
  # Terminal 1: Redis
  redis-server

  # Terminal 2: RQ Workers
  rq worker keywords dedup serp tone content image wordpress -w 4

  # Terminal 3: Scheduler
  python publishing_scheduler.py
  ```

- [ ] **Monitor first 7 days**
  - Check: Articles publishing daily
  - Check: Success rates
  - Check: WordPress appearance
  - Check: Any errors in logs

---

## 📈 Success Metrics

| Metric | Target | Current |
|--------|--------|---------|
| Keywords discovered/domain | 20-50 | - |
| Dedup rate | 40-60% | - |
| SERP success rate | > 95% | - |
| Content word count | 2000-3500 | - |
| Articles/day | 1 | - |
| Cost/article | < $1 | - |
| Ranking potential improvement | 85-90% (with SERP) | - |
| Time to publish | < 5 min | - |

---

Note: Path normalization — use [src/phase1_keywords/discovery.py](src/phase1_keywords/discovery.py:1) instead of keyword_discovery.py; use [src/phase3_serp/scraper.py](src/phase3_serp/scraper.py:1) instead of serp_collector.py. Modules listed that are absent are "not found in repo" as noted above.

## 🎯 Quick Reference

**Files to Create:**
```
src/
├── phase1_keywords/
│   ├── discovery.py
│   ├── keyword_processor.py
│   └── test_discovery.py
├── phase2_serp/
│   ├── scraper.py
│   ├── serp_processor.py
│   └── proxy_manager.py
├── phase3_tone/
│   ├── tone_analyzer.py
│   └── tone_consistency_checker.py
├── phase4_content/
│   ├── content_generator.py
│   ├── content_enricher.py
│   └── prompt_builder.py
├── phase5_image/
│   ├── image_prompt_generator.py
│   └── image_generator.py
├── phase6_schema/
│   ├── schema_generator.py
│   └── geo_optimizer.py
├── phase7_queue/
│   ├── queue_manager.py
│   ├── job_orchestrator.py
│   └── publishing_scheduler.py
├── phase8_wordpress/
│   ├── wordpress_publisher.py
│   └── wordpress_validator.py
└── database/
    └── models.py
```

---

**Next Steps:**
1. Complete Phase 0 (Environment Setup)
2. Implement SERP Keyword Discovery module
3. Implement Phase 1 (Keyword Discovery - SERP-based)
4. Run MVP test with 5 domains
5. Deploy to production

---

*Production-Ready Implementation Checklist*
*Status: Ready for development*

---

## ✅ Final Verification Checklist

- Phase naming: Phase 1 labeled "Keyword Discovery (SERP-based)" across all docs
- Queues configured: keywords, dedup, serp, tone, content, image, wordpress
- Database schema: RAW_KEYWORDS includes source_provider and signal_type; removed moz_rank and moz_spam_score
- Costs aligned: Research cost $0 documented; per-article actual cost reflected as $0.02-0.06 across summaries
- Roadmap updated: Legacy provider references removed; KeywordDiscovery pseudocode present in roadmap
- .env variables: Use SERP_THROTTLE_MS and SEARCH_ENGINE (no legacy provider variables)
- Guides updated: SERP Keyword Discovery Guide documented
- Visuals: Refresh images/diagrams later to reflect new Phase 1 and queue names

## Phase 7–9 Inventory Status (Nov 1, 2025)

Summary
- Completed inventory for Phases 7–9. Directories exist with initializers, but core implementations referenced in the documentation are not present in the repository. Items are labeled "not found in repo" for audit clarity.

Phase 7: Image Generation
- Present: [__init__.py](src/phase7_image/__init__.py:1)
- Missing: image prompting and generation modules
  - Not found in repo: src/phase7_image/image_prompt_generator.py, src/phase7_image/image_generator.py
- Documentation references
  - Checklist tasks → [Image Generation section](docs/11_IMPLEMENTATION_CHECKLIST.md:302)
  - Roadmap (Week 9–10 image generation) → [Gemini Image Flash generator](docs/18_IMPLEMENTATION_ROADMAP.md:539)
- Status: pending (implementation required)

Phase 8: Schema Markup & Optimization
- Present: [__init__.py](src/phase8_schema/__init__.py:1)
- Missing: schema generator and GEO optimization modules
  - Not found in repo: src/phase8_schema/schema_generator.py, src/phase8_schema/geo_optimizer.py
- Documentation references
  - Checklist tasks → [Schema Markup section](docs/11_IMPLEMENTATION_CHECKLIST.md:324)
  - Roadmap (schema scraping/analyzer) → [Schema scraper/analyzer](docs/18_IMPLEMENTATION_ROADMAP.md:570)
- Status: pending (implementation required)

Phase 9: WordPress Publishing
- Present: [__init__.py](src/phase9_wordpress/__init__.py:1)
- Missing: WordPress publisher, validator, scheduler
  - Not found in repo: src/phase9_wordpress/wordpress_publisher.py, src/phase9_wordpress/wordpress_validator.py, src/phase9_wordpress/scheduler.py
- Documentation references
  - Checklist tasks → [WordPress Publishing section](docs/11_IMPLEMENTATION_CHECKLIST.md:388)
  - Roadmap (publishing & scheduler) → [WordPress publisher/scheduler](docs/18_IMPLEMENTATION_ROADMAP.md:616)
- Status: pending (implementation required)

Core Queue/Orchestration (noted for completeness)
- Referenced by core init but not implemented:
  - Not found in repo: [QueueManager](src/core/queue_manager.py), [JobOrchestrator](src/core/orchestrator.py)
  - Documentation references → [Queue orchestration](docs/11_IMPLEMENTATION_CHECKLIST.md:348), [Roadmap orchestrator](docs/18_IMPLEMENTATION_ROADMAP.md:731)
- Status: pending (implementation required)

Notes on Naming Divergence
- Documentation uses Phase indices (5: image, 6: schema, 8: WordPress) while repo folders are phase7_image, phase8_schema, phase9_wordpress. Normalize naming or annotate documentation with repository paths to avoid ambiguity.

Actionable Updates
- Maintain checklist items as pending for Phases 7–9; annotate "not found in repo" for missing modules.
- Plan implementation aligned with documentation selectors and success criteria:
  - Image → [docs/11_IMPLEMENTATION_CHECKLIST.md](docs/11_IMPLEMENTATION_CHECKLIST.md:302)
  - Schema → [docs/11_IMPLEMENTATION_CHECKLIST.md](docs/11_IMPLEMENTATION_CHECKLIST.md:324)
  - WordPress → [docs/11_IMPLEMENTATION_CHECKLIST.md](docs/11_IMPLEMENTATION_CHECKLIST.md:388)
## Repository Path Annotations and Unit Test Plan (Nov 1, 2025)

Repository Path Annotations (keep actual filenames referenced in docs)
- Phase 1: Keyword Discovery (SERP-based)
  - Module file → [src/phase1_keywords/discovery.py](src/phase1_keywords/discovery.py:1)
  - Entry method → [KeywordDiscovery.discover()](src/phase1_keywords/discovery.py:30)
  - Parsing stubs to implement → [_parse_autosuggest()](src/phase1_keywords/discovery.py:178), [_parse_related_searches()](src/phase1_keywords/discovery.py:183), [_parse_paa()](src/phase1_keywords/discovery.py:188), [_extract_top_terms()](src/phase1_keywords/discovery.py:193)

- Phase 3: SERP Data Collection
  - Module file → [src/phase3_serp/scraper.py](src/phase3_serp/scraper.py:1)
  - Entry method → [SerpScraper.scrape()](src/phase3_serp/scraper.py:21)
  - Extraction stubs to implement → [_extract_organic()](src/phase3_serp/scraper.py:66), [_extract_ai_overview()](src/phase3_serp/scraper.py:71), [_extract_paa()](src/phase3_serp/scraper.py:76), [_extract_featured_snippet()](src/phase3_serp/scraper.py:81), [_extract_related()](src/phase3_serp/scraper.py:86)
  - Proxy rotation → [ProxyManager.get_proxy()](src/core/proxy_manager.py:25)

Unit Test Plan (planned; not found in repo)
- Tests for Phase 1: Keyword Discovery
  - File (planned) → tests/unit/test_discovery.py (not found in repo)
  - Scope:
    - Mock Scrapling Fetcher responses to provide deterministic HTML for autosuggest, related searches, PAA, and top-term extraction.
    - Validate output item schema contains keys: keyword, source_provider, signal_type, seed, seed_type.
    - Validate deduplication/scoring interoperability with [Deduplicator.deduplicate_and_score()](src/phase2_dedup/deduplicator.py:22) on sample lists (optional integration).
  - Target assertions:
    - discover() returns a non-empty list for seed inputs with valid HTML fixtures.
    - Each returned item includes the required metadata keys and correct source_provider/signal_type values based on the parser used.
    - Throttling respected via async sleeps; can be reduced in tests using monkeypatching.

- Tests for Phase 3: SERP Scraper
  - File (planned) → tests/unit/test_serp.py (not found in repo)
  - Scope:
    - Mock Scrapling Fetcher and provide representative SERP HTML fixtures encompassing organic results, AI overview, PAA, featured snippet, related searches.
    - Validate the presence and basic structure of keys in returned dict prior to full extractor implementation; once implemented, validate counts and content.
    - Simulate proxy failure to ensure [ProxyManager.mark_proxy_failed()](src/core/proxy_manager.py:79) is called and failed proxies are removed.
  - Target assertions (post extractor implementation):
    - organic_results length 10 (top 10).
    - paa_questions length up to 8 (as available).
    - ai_overview non-empty string when present.
    - featured_snippet dict contains title/snippet/url when present.
    - related_searches contains multiple strings from footer.
  - Error-path assertions:
    - On fetch failure, scraper logs error and raises; failed proxy removed from rotation set.

- Cross-References to Documentation
  - Success criteria and selector targets derived from:
    - PHASE 3 code flow and extraction expectations → [docs/09_COMPLETE_FLOW_GUIDE.md](docs/09_COMPLETE_FLOW_GUIDE.md:397)
    - SERP scraping strategy and components → [docs/08_SERP_SCRAPING_STRATEGY.md](docs/08_SERP_SCRAPING_STRATEGY.md:100)
  - Test coverage should reflect documented success metrics (SERP success rate > 95%, PAA up to 8, organic top 10).

Notes
- Do not rename files; documentation now annotates the exact repository paths for clarity.
- Mark planned test files as “not found in repo” until created via Code mode in a subsequent task.