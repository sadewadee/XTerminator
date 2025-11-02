# GEO + E-E-A-T Workflow Lengkap

## 9 Phase Implementation (Updated V2.0)

**Key Changes:**
- ✨ Added Phase 3.5: Topic Clustering (natural content structure)
- 🎨 Replaced Banana AI with Gemini Image Flash (better, faster, cheaper)
- 📊 Schema scraping only (WordPress plugin generates)
- ⚖️ Balanced for human + Generative Engine readability

### PHASE 1: KEYWORD DISCOVERY (SERP-based)
**Input:** Seed topics atau list kompetitor domain
**Process:** Kumpulkan kandidat keyword via SERP signals: Autosuggest, Related Searches, PAA, term extraction dari top-N pages
**Output:** 1000+ kandidat keyword dengan sinyal SERP (intent, term frequency, PAA coverage)

```python
# Pseudocode
seeds = competitor_domains  # atau seed topics
for seed in seeds:
    candidates = await keyword_discovery.collect(seed)  # autosuggest + related + PAA + top-N terms
    all_keywords.extend(candidates)
```

**Time:** 30 min untuk 100 domains

---

### PHASE 2: KEYWORD PROCESSING
**Process:** Deduplicate + Calculate Opportunity Score
**Formula:** (Volume / (Difficulty + 1)) × Intent_Weight

```
Intent Weights:
- Commercial: 1.5 (highest priority)
- Transactional: 1.4
- Informational: 1.0
- Navigational: 0.8
```

**Steps:**
1. Remove exact duplicates
2. Keep highest volume per keyword
3. Calculate opportunity score
4. Sort: Opportunity DESC → Volume DESC → Difficulty ASC
5. Save to `target_keywords.csv`

**Output:** Ranked keywords ready for SERP collection

---

### PHASE 3: SERP DATA COLLECTION
**Input:** target_keywords.csv
**Process:** Collect 7 types of SERP data per keyword

```
1. Organic Results (top 10)
   ├─ Title, URL, snippet
   ├─ Domain (provider-agnostic)
   └─ Position

2. AI Overview / SGE
   ├─ AI-generated summary
   ├─ Key concepts
   └─ Sources cited

3. People Also Ask (PAA)
   ├─ Related questions
   ├─ Answer snippets
   └─ Position

4. Featured Snippet
   ├─ Type (paragraph, list, table)
   ├─ Content
   └─ Source URL

5. Knowledge Panel
   ├─ Entity info
   ├─ Attributes
   └─ Related entities

6. Related Articles
   └─ Similar content

7. JSON-LD Schemas
   ├─ Article, ScholarlyArticle
   ├─ Person, Organization
   └─ Template for our article
```

**Tools:** Scrapling (DynamicFetcher / StealthyFetcher) + Optional CamoufoxBrowser
**Output:** `serp_data.json` (complete SERP intelligence with 7 signals)

**Metode Scraper (Scrapling + CamoufoxBrowser):**
- Framework: Scrapling (adaptive web scraping) untuk flexible element selection
- Fetcher: DynamicFetcher (default) atau StealthyFetcher (enhanced anti-bot)
- Browser: CamoufoxBrowser (optional, untuk extra fingerprint spoofing)
- Adaptive: `adaptive=True` untuk auto-relocate selectors saat Google ubah DOM
- Navigation: `network_idle=True` agar semua dynamic content loaded
- Human-like: Random delay 2–3s antar requests via rate limiting
- Teknik:
  1) Scrapling DynamicFetcher handles lazy-loaded sections automatically
  2) Adaptive CSS Extraction:
     - Organic: `page.css("div.g", adaptive=True)` → auto-relocate jika Google ubah class
     - PAA: `page.css("div.related-question", adaptive=True)` → self-healing
     - AI Overview (SGE): `page.css("div[data-sgse]::text")`
     - Featured Snippet: `page.css("div[data-md]::text")`
     - JSON-LD Schemas: `page.css('script[type="application/ld+json"]')` → parse
     - Related Searches: `page.css("[data-related-search-...] a")`
     - Knowledge Panel: `page.css("div[data-kp-...]::text")`
- Caching: SERP_CACHE_TTL untuk cache per keyword (menghindari scrape berulang)
- Fallback: Retry dengan StealthyFetcher jika DynamicFetcher gagal, atau switch ke CamoufoxBrowser

Contoh ekstraksi (ringkas):
```python
# Organic results dengan adaptive parsing
for item in page.css("div.g", adaptive=True)[:10]:
    title = item.css("h3 a::text")
    url = item.css("h3 a::attr(href)")
    snippet = item.css("span.-Ks6ıd, div.VwiC3b::text")
    if title and url and not url.startswith("/"):
        results.append({"position": len(results)+1, "title": title, "url": url, "snippet": snippet})
```

Lihat implementasi lengkap: `08_SERP_SCRAPING_STRATEGY.md`
---

### PHASE 4: SUMMARIZATION & ANALYSIS
**Process:** AI analyzes SERP data

```
Identify:
✓ AI Overview summary (50-100 words)
✓ Key concepts from top 3 results
✓ Search intent classification
✓ Content gaps
✓ What's missing/underrepresented
✓ Questions needing deeper answers
✓ E-E-A-T signals needed
```

**AI Used:** Gemini or ChatGPT
**Output:** Insights + gaps + recommendations

---

### PHASE 5: TOPIC CLUSTERING
**Process:** Build topic structure

```
Pillar Topic
├─ Cluster 1 (subtopic)
│  ├─ Long-tail keyword 1
│  ├─ Long-tail keyword 2
│  └─ Long-tail keyword 3
├─ Cluster 2
│  └─ Long-tail keywords...
└─ Cluster 3
   └─ Long-tail keywords...

Entity Mapping:
├─ Primary entity
├─ Related entities
├─ Author entity
├─ Organization entity
└─ Knowledge graph connections
```

**Output:** Topic authority framework

---

### PHASE 6: E-E-A-T CONTENT GENERATION
**Process:** Generate article dengan semua 4 E-E-A-T signals

```
[INTRO - Expertise + Authority]
• Hook + thesis
• Author credibility statement
• Clear question answer

[EXPERTISE - Expertise]
• Define key terms
• Explain concepts
• Show methodology
• Technical depth

[EXPERIENCE - Experience + Authority]
• Real-world case study
• Personal insights
• Practical examples
• Before/after scenarios

[AUTHORITY - Authority]
• 5+ citations dari reputable sources
• Expert quotes dengan credentials
• Data/statistics dengan sources
• Related authoritative links

[PAA - Expertise]
• Jawab semua People Also Ask questions
• Comprehensive answers
• FAQ structure untuk schema

[TRUST - Trustworthiness]
• Author bio + professional credentials
• Publication date + last updated
• Social proof (awards, media mentions)
• Transparency statements
```

**AI:** Gemini atau ChatGPT
**Target:** 2,500+ words
**Output:** Draft article E-E-A-T aligned

---

### PHASE 7: ENRICHMENT & HUMANIZATION
**Enrichment:**
- Tambah statistics + data dengan sources
- Include expert quotes
- Add case study details
- Create comparison tables
- Add internal link suggestions

**Humanization:**
- Convert ke conversational tone
- Add personal perspectives
- Use rhetorical questions
- Smooth transitions
- Add "So what?" - relevance statements
- Add analogies/metaphors

**Citations:**
- Format: "According to [Source]..."
- Include publication dates
- Mix primary + secondary sources
- Diverse source types (academic, news, official)

**Output:** Polished, human-quality article

---

### PHASE 8: SCHEMA MARKUP & GEO OPTIMIZATION
**Schema Markup (6 types):**

```json
1. Article Schema
{
  "headline": "...",
  "author": "...",
  "datePublished": "...",
  "dateModified": "...",
  "image": "...",
  "articleBody": "..."
}

2. Author Schema
{
  "name": "...",
  "jobTitle": "...",
  "credentials": "...",
  "affiliation": "...",
  "sameAs": ["LinkedIn", "Twitter"]
}

3. Organization Schema
{
  "name": "...",
  "url": "...",
  "logo": "...",
  "contact": "..."
}

4. BreadcrumbList
{
  "itemListElement": ["Home", "Category", "Article"]
}

5. FAQPage (from PAA)
{
  "mainEntity": [
    {
      "name": "Question",
      "acceptedAnswer": "Answer"
    }
  ]
}

6. ScholarlyArticle (if research-heavy)
{
  "abstract": "...",
  "author": "...",
  "datePublished": "..."
}
```

**GEO Optimization:**

For Google SGE:
- Direct answer dalam paragraph pertama
- Clear, scannable structure
- Explicit citations
- TL;DR section
- Tables untuk data

For Perplexity AI:
- Multiple source citations (3-5+)
- Different perspectives
- Recent research
- Expert credentials visible

For ChatGPT:
- Comprehensive explanations
- Clear methodology
- Multiple examples
- Actionable takeaways

**Output:** Final article ready to publish

---

## Complete Code Flow

```python
async def run_complete_pipeline():
    # Phase 1: Discover
    keyword_discovery = KeywordDiscovery(throttle_ms=os.getenv("SERP_THROTTLE_MS", 500))
    keywords = await keyword_discovery.discover_from_seeds([
        "competitor1.com",
        "competitor2.com"
    ])

    # Phase 2: Process
    deduplicated = deduplicate(keywords)
    scored = calculate_opportunity_score(deduplicated)
    df = sort_and_save(scored, "target_keywords.csv")

    # Phase 3: Collect SERP
    serp_data = []
    for row in df.head(50):  # Top 50 keywords
        data = await collect_serp(row['keyword'])
        serp_data.append(data)

    # Phase 4: Analyze
    for keyword_data in serp_data:
        analysis = await ai_analyze(keyword_data)
        keyword_data['analysis'] = analysis

    # Phase 5: Cluster
    topics = build_topic_clusters(serp_data)

    # Phase 6: Generate
    articles = []
    for keyword_data in serp_data:
        article = await generate_eeat_article(keyword_data)
        articles.append(article)

    # Phase 7: Enrich
    for article in articles:
        enrich_and_humanize(article)

    # Phase 8: Schema
    for article in articles:
        add_schema_markup(article)
        optimize_for_geo(article)

    return articles
```

---

## Configuration

```env
# SERP Discovery
SERP_THROTTLE_MS=500
SEARCH_ENGINE=google

# SERP Scraping Method
SERP_SCRAPING_METHOD=camoufox   # diy: CamoufoxBrowser
USE_PROXY=true                  # gunakan proxy rotasi (opsional)
BROWSER_DELAY=2                 # delay antar langkah (detik)

# AI Provider
AI_PROVIDER=gemini  # or chatgpt
GEMINI_API_KEY=...
CHATGPT_API_KEY=...

# Content Settings
ARTICLE_TARGET_WORD_COUNT=2500
MIN_CITATIONS=5
INCLUDE_CASE_STUDY=true

# GEO Targets
TARGET_SGE=true
TARGET_PERPLEXITY=true
TARGET_CHATGPT=true
TARGET_TRADITIONAL_SEO=true
```

## Modular Architecture & Extension Points

Tujuan desain:
- Provider-agnostic, modular, dan mudah diintegrasikan ke project lain
- Clear interfaces (contracts), dependency injection (DI), dan adapters untuk tiap provider/engine
- Konfigurasi lewat `.env` tanpa hard-coding

Boundary modules:
- Discovery (Phase 1), Processing (dedup/score), SERP Collector, Tone Analyzer, Topic Clusterer, Content Generator, Image Generator, Schema Generator, WordPress Publisher, Queue Orchestrator, Utils

Interfaces (Python-like contracts):
```python
# discovery/contracts.py
class IDiscoveryProvider:
    async def collect(self, seed: str) -> list[dict]:
        """Return candidate keywords with provenance (source_provider, signal_type, seed, etc.)"""

# serp/contracts.py
class ISerpCollector:
    async def collect_serp_data(self, keyword: str) -> dict:
        """Return SERP intelligence: organic, paa, ai_overview, featured_snippet, timestamp"""

# tone/contracts.py
class IToneAnalyzer:
    async def analyze_tone(self, serp_data: dict) -> dict:
        """Return tone_profile with scores and classification"""

# content/contracts.py
class IContentGenerator:
    async def generate(self, keyword: str, serp_data: dict, tone: dict) -> list[dict]:
        """Return articles data (title, body, word_count, metadata)"""

# image/contracts.py
class IImageGenerator:
    async def generate(self, article: dict) -> dict:
        """Return featured image payload (media_id/url/base64/etc.)"""
```

Factories (DI via config):
```python
# factories.py
def get_serp_collector(method: str) -> ISerpCollector:
    if method == "camoufox":
        return CamoufoxSerpCollector()
    # Tambahkan adapter lain di sini (mis: playwright-vanilla)
    raise ValueError(f"Unknown SERP method: {method}")

def get_content_generator(provider: str) -> IContentGenerator:
    if provider == "gemini":
        return GeminiContentGenerator()
    if provider == "chatgpt":
        return ChatGPTContentGenerator()
    raise ValueError(f"Unknown AI provider: {provider}")
```

Wiring (config-driven, no hard-coding):
```python
# pipeline/bootstrap.py
import os
serp_method = os.getenv("SERP_SCRAPING_METHOD", "camoufox")
ai_provider = os.getenv("AI_PROVIDER", "gemini")

serp_collector = get_serp_collector(serp_method)
content_generator = get_content_generator(ai_provider)

# gunakan interfaces; ganti provider tanpa ubah pipeline
serp_data = await serp_collector.collect_serp_data(keyword)
articles = await content_generator.generate(keyword, serp_data, tone)
```

Adapter pattern:
- Implementasi baru cukup membuat adapter yang memenuhi interface (e.g., `PlaywrightSerpCollector` implements `ISerpCollector`)
- Tidak ada perubahan pada pipeline utama

Integration guidelines:
- Untuk integrasi ke project lain: import contracts + factories
- Implement provider/engine baru sebagai adapter; register via factory
- Pastikan output schema tetap provider-agnostic (raw_keywords → target_keywords → serp_data JSON)

---

## Success Metrics

```
Phase 1: Keywords discovered: 1000+
Phase 2: After dedup: 500+, Avg opportunity: 25+
Phase 3: SERP success: 95%+, PAA questions: 5+
Phase 4: Content gaps identified: 10+
Phase 6: Articles generated: 20+
Phase 7: Avg word count: 2500+, Citations: 5+
Phase 8: Schema valid: 100%, E-E-A-T coverage: 100%
```

---

## Timeline

- **Week 1:** Setup + Phase 1-2 (keyword discovery)
- **Week 2:** Phase 3-4 (SERP collection + analysis)
- **Week 3:** Phase 5-6 (topic clustering + content generation)
- **Week 4:** Phase 7-8 (enrichment + schema)
- **Week 5:** Testing + optimization
- **Live:** End of Week 5-6

---

## Next: See `04_QUICK_REFERENCE.md` for cost & metrics
