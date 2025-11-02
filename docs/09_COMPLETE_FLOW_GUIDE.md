# Complete Flow: Domain Kompetitor → WordPress Publishing

---

## 📊 End-to-End Visual Flow

```
┌─────────────────────────────────────────────────────────────────────┐
│  INPUT: LIST DOMAIN KOMPETITOR                                      │
│  ["competitor1.com", "competitor2.com", "competitor3.com"]          │
└─────────────────────┬───────────────────────────────────────────────┘
                      │
                      ↓
┌─────────────────────────────────────────────────────────────────────┐
│  PHASE 1: KEYWORD DISCOVERY (SERP-based)                            │
│  ────────────────────────────────────────────────────────────────   │
│  • Input: competitor1.com                                           │
│  • Call: discover.collect("competitor1.com")                        │
│  • Output: 100 keywords dengan sinyal SERP (intent, PAA, terms)     │
│  • Repeat untuk semua competitors                                   │
│  • Result: ~1000 keywords total                                     │
│                                                                      │
│  Cost: $0 (SERP signals)                                           │
│  Time: ~30 menit untuk 100 domains                                 │
└─────────────────────┬───────────────────────────────────────────────┘
                      │
                      ↓
┌─────────────────────────────────────────────────────────────────────┐
│  PHASE 2: DEDUPLICATION & SCORING                                   │
│  ────────────────────────────────────────────────────────────────   │
│  • Input: 1000 raw keywords                                         │
│  • Remove duplicates: 1000 → 500 unique                             │
│  • Calculate opportunity score:                                     │
│    Score = (Volume / (Difficulty + 1)) × Intent_Weight             │
│  • Sort by: Opportunity DESC → Volume DESC → Difficulty ASC         │
│  • Output: target_keywords.csv (ranked)                             │
│                                                                      │
│  Example:                                                           │
│    Keyword: "machine learning"                                      │
│    Volume: 1000/month                                               │
│    Difficulty: 30                                                    │
│    Intent: commercial (1.5x weight)                                │
│    Score = (1000 / 31) × 1.5 = 48.4 ← HIGH OPPORTUNITY!          │
│                                                                      │
│  Cost: FREE (local processing)                                      │
│  Time: ~5-10 menit untuk 1000 keywords                             │
└─────────────────────┬───────────────────────────────────────────────┘
                      │
                      ↓
┌─────────────────────────────────────────────────────────────────────┐
│  PHASE 3: SERP DATA COLLECTION (CamoufoxBrowser DIY)               │
│  ────────────────────────────────────────────────────────────────   │
│  • Input: top 50 high-opportunity keywords                          │
│  • For each keyword:                                                │
│    1. Launch CamoufoxBrowser (anti-detect Firefox)                 │
│    2. Navigate: google.com/search?q={keyword}                      │
│    3. Extract 5 types of SERP data:                                │
│       ✓ AI Overview (Google SGE summary)                           │
│       ✓ Top 10 organic results (title, URL, snippet, domain)       │
│       ✓ People Also Ask (8 questions)                              │
│       ✓ Featured snippet (if exists)                               │
│       ✓ Knowledge panel (if exists)                                │
│    4. Save to serp_data.json                                       │
│                                                                      │
│  Example Output:                                                    │
│  {                                                                  │
│    "keyword": "machine learning",                                   │
│    "ai_overview": "Machine learning is a subset of AI...",         │
│    "organic_results": [                                             │
│      {                                                              │
│        "position": 1,                                               │
│        "title": "Machine Learning: Definition...",                 │
│        "url": "https://example.com/...",                          │
│        "snippet": "ML is a technique that enables...",            │
│        "domain": "example.com"                                      │
│      },                                                             │
│      ...10 results total                                           │
│    ],                                                               │
│    "paa": [                                                         │
│      {"position": 1, "question": "What is machine learning?"},    │
│      {"position": 2, "question": "How does ML work?"},            │
│      ...8 questions total                                          │
│    ],                                                               │
│    "featured_snippet": "Machine learning is a type of AI...",     │
│  }                                                                  │
│                                                                      │
│  Cost: FREE (DIY dengan CamoufoxBrowser)                           │
│  Time: ~30-60 menit untuk 50 keywords (parallel)                  │
│  Success Rate: target 95-98% dengan Bright Data free trial (extractors pending in [scraper.py](src/phase3_serp/scraper.py:66-89))                │
└─────────────────────┬───────────────────────────────────────────────┘
                      │
                      ↓
┌─────────────────────────────────────────────────────────────────────┐
│  PHASE 4: TONE DETECTION (From Top 3 Ranking Articles)             │
│  ────────────────────────────────────────────────────────────────   │
│  • Input: serp_data (organic results)                               │
│  • Process: Analyze top 3 ranking articles                          │
│  • Extract tone markers:                                            │
│    - Formality score (0-100)                                        │
│    - Tone (professional, conversational, casual, technical)         │
│    - Mood (helpful, authoritative, friendly, serious)              │
│    - Atmosphere (formal, informal, mixed)                          │
│    - Readability level (beginner, intermediate, advanced)          │
│                                                                      │
│  Example:                                                           │
│  {                                                                  │
│    "tone": "professional",                                          │
│    "mood": "helpful",                                               │
│    "atmosphere": "formal",                                          │
│    "formality_score": 72,                                           │
│    "readability_level": "intermediate",                             │
│    "language_style": "authoritative, educational"                   │
│  }                                                                  │
│                                                                     │
│  Cost: Gemini Flash/Haiku4.5 (local analysis dengan LLM)            │
│  Time: ~2-5 menit per keyword                                       │
└─────────────────────┬───────────────────────────────────────────────┘
                      │
                      ↓
┌─────────────────────────────────────────────────────────────────────┐
│  PHASE 5: CONTENT GENERATION (Gemini/ChatGPT)                      │
│  ────────────────────────────────────────────────────────────────   │
│  • Input: keyword, SERP data, tone profile                          │
│  • Generate prompt dengan:                                          │
│    - E-E-A-T signals (Expertise, Experience, Authority, Trust)     │
│    - Tone constraints (professional, conversational, etc)          │
│    - Target word count: 2500+                                      │
│    - Structure: H1, H2, H3 headings                                │
│    - Content gaps from SERP analysis                               │
│                                                                      │
│  Prompt Template:                                                   │
│  ────────────────────────────────────────────────────────────────   │
│  "Write article about '{keyword}' with:                            │
│   - Tone: professional (match top 3 articles)                     │
│   - Formality: 72/100                                              │
│   - Answer these PAA questions: {paa_questions}                    │
│   - Include: 5+ citations, author bio, case study                 │
│   - Word count: 2500+                                              │
│   - Structure: intro, expertise section, experience section,       │
│     authority section, FAQ, conclusion                             │
│   - E-E-A-T focus: Show credibility and deep knowledge"            │
│                                                                      │
│  Output: Full article 2500+ words dengan:                          │
│    ✓ Authoritative intro                                           │
│    ✓ Technical depth (expertise)                                   │
│    ✓ Real-world case study (experience)                            │
│    ✓ 5+ cited sources (authority)                                  │
│    ✓ Author credentials (trustworthiness)                          │
│    ✓ FAQ section (answer PAA questions)                            │
│                                                                      │
│  Cost: Gemini ($0.01-0.05) atau ChatGPT ($0.01-0.05)             │
│  Time: ~3-5 menit per artikel                                      │
└─────────────────────┬───────────────────────────────────────────────┘
                      │
                      ↓
┌─────────────────────────────────────────────────────────────────────┐
│  PHASE 6: IMAGE GENERATION (Banana AI)                              │
│  ────────────────────────────────────────────────────────────────   │
│  • Input: article content, keyword, tone profile                    │
│  • Generate smart prompt dari article:                              │
│    1. Extract key concepts dari article                            │
│    2. Parse visual elements dari article text                      │
│    3. Match tone/mood dari tone profile                            │
│    4. Build structured prompt:                                     │
│                                                                      │
│  Smart Prompt Generator:                                           │
│  ────────────────────────────────────────────────────────────────   │
│  def generate_image_prompt(article, tone_profile):                 │
│    concepts = extract_key_concepts(article["excerpt"])            │
│    # Result: ["machine learning", "AI", "neural networks"]        │
│                                                                      │
│    mood = tone_profile["mood"]  # "helpful"                        │
│    tone = tone_profile["tone"]  # "professional"                   │
│                                                                      │
│    prompt = f"""                                                    │
│    Create professional {tone} image for article about              │
│    "{article['title']}"                                            │
│                                                                      │
│    Visual elements: {concepts}                                     │
│    Mood: {mood}                                                    │
│    Atmosphere: {tone_profile['atmosphere']}                        │
│                                                                      │
│    Style: Modern, clean, professional                              │
│    Format: 1200x675px, high quality                               │
│    """                                                              │
│    return prompt                                                    │
│                                                                      │
│  Example Banana AI Request:                                        │
│  ────────────────────────────────────────────────────────────────   │
│  Create professional image for article about "Machine Learning:    │
│  Complete Guide"                                                    │
│                                                                      │
│  Visual elements: machine learning, AI algorithms, data analysis    │
│  Mood: helpful                                                      │
│  Atmosphere: formal                                                │
│                                                                      │
│  Style: Modern, clean, professional                                │
│  Format: 1200x675px                                                │
│                                                                      │
│  Output: Featured image 1200x675px (base64 encoded)               │
│                                                                      │
│  Cost: FREE atau very cheap (Banana AI trial/cheap)               │
│  Time: ~1-2 menit per gambar                                       │
└─────────────────────┬───────────────────────────────────────────────┘
                      │
                      ↓
┌─────────────────────────────────────────────────────────────────────┐
│  PHASE 7: SCHEMA MARKUP & METADATA                                  │
│  ────────────────────────────────────────────────────────────────   │
│  • Add 6 types of JSON-LD schema:                                   │
│    1. Article schema (headline, author, date, image)              │
│    2. Author schema (name, credentials, social)                   │
│    3. Organization schema (company info)                           │
│    4. Breadcrumb schema (navigation)                               │
│    5. FAQPage schema (from PAA questions)                         │
│    6. ScholarlyArticle (if research-heavy)                        │
│                                                                      │
│  • Add SEO metadata:                                                │
│    - Meta description (155 chars)                                  │
│    - OG tags (social sharing)                                      │
│    - Canonical URL                                                 │
│                                                                      │
│  Cost: FREE (local JSON generation)                                │
│  Time: ~1 menit per artikel                                        │
└─────────────────────┬───────────────────────────────────────────────┘
                      │
                      ↓
┌─────────────────────────────────────────────────────────────────────┐
│  PHASE 8: WORDPRESS PUBLISHING (Automated, 1 per day)              │
│  ────────────────────────────────────────────────────────────────   │
│  • All articles go to PUBLISHING QUEUE                              │
│  • Daily Scheduler (9 AM) picks 1 article                          │
│  • WordPress Automation:                                            │
│    1. Upload featured image → get media_id                         │
│    2. Create post dengan:                                          │
│       - Title                                                       │
│       - Content (HTML with headings, paragraphs)                   │
│       - Featured image (media_id)                                  │
│       - Meta description                                            │
│       - Category & tags                                             │
│       - Schema markup (JSON-LD)                                     │
│       - Status: PUBLISH                                             │
│    3. Set SEO metadata (Yoast/Rank Math compatible)                │
│                                                                      │
│  Example WordPress REST API Call:                                  │
│  ────────────────────────────────────────────────────────────────   │
│  POST /wp-json/wp/v2/posts                                         │
│  {                                                                  │
│    "title": "Machine Learning: Complete Guide",                   │
│    "content": "<h1>Machine Learning...</h1><p>ML is...</p>...",   │
│    "excerpt": "Learn everything about machine learning...",        │
│    "featured_media": 12345,  # Image ID from upload                │
│    "categories": [5],  # Tech category                             │
│    "tags": [10, 15, 20],                                           │
│    "status": "publish",                                             │
│    "comment_status": "open",                                        │
│    "yoast_head_json": {  # SEO metadata                            │
│      "title": "Machine Learning: Complete Guide",                 │
│      "description": "Learn everything about machine learning...", │
│      "robots": ["index", "follow"],                               │
│      "og_title": "Machine Learning: Complete Guide",              │
│      "og_description": "..."                                       │
│    }                                                                │
│  }                                                                  │
│                                                                      │
│  Response: Post published!                                         │
│  URL: https://yourblog.com/machine-learning-guide/                │
│                                                                      │
│  Scheduler:                                                         │
│  • 9 AM: Publish article #1                                        │
│  • 9 AM next day: Publish article #2                              │
│  • 9 AM next day: Publish article #3                              │
│  • ... continues daily                                             │
│                                                                      │
│  Cost: FREE (WordPress plugin, REST API)                           │
│  Time: ~1 menit per publish                                        │
│  Frequency: 1 article per hari (automated)                         │
└─────────────────────┬───────────────────────────────────────────────┘
                      │
                      ↓
┌─────────────────────────────────────────────────────────────────────┐
│  ✅ LIVE ON WORDPRESS                                               │
│                                                                      │
│  • URL: https://yourblog.com/machine-learning-guide/              │
│  • Content: 2500+ words dengan E-E-A-T signals                    │
│  • Image: Professional featured image                              │
│  • Schema: Full JSON-LD markup                                     │
│  • SEO: Meta description, OG tags, canonical                      │
│  • Ready untuk: Google, Perplexity, ChatGPT indexing             │
│                                                                      │
│  Muncul di:                                                         │
│  ✓ Google Search (traditional SEO)                                 │
│  ✓ Google SGE (AI Overview)                                        │
│  ✓ Perplexity AI (cited source)                                    │
│  ✓ ChatGPT (training data source)                                  │
└─────────────────────────────────────────────────────────────────────┘
```

---

## 📈 Timeline & Orchestration

### Queue-Based Architecture (Parallel Processing)

```
Day 1 - 9 AM: START PIPELINE
│
├─ Queue 1: Keyword Discovery (1 worker)
│  └─ Discover 100 domains → 1000 keywords
│     Time: 30 min
│
├─ Queue 2: Deduplication (1 worker, waits for Queue 1)
│  └─ 1000 → 500 unique, score by opportunity
│     Time: 5-10 min
│
├─ Queue 3: SERP Collection (3 parallel workers, waits for Queue 2)
│  └─ Scrape top 50 keywords in parallel
│  └─ CamoufoxBrowser + free proxies (see [ProxyManager.get_proxy()](src/core/proxy_manager.py:25))
│     Time: 30-60 min (parallel!)
│
├─ Queue 4: Tone Detection (2 parallel workers, waits for Queue 3)
│  └─ Analyze top 3 articles per keyword
│     Time: 5-10 min (parallel!)
│
├─ Queue 5: Content Generation (2 parallel workers, waits for Queue 4)
│  └─ Generate articles dengan Gemini/ChatGPT
│     Time: 10-20 min (parallel!)
│
├─ Queue 6: Image Generation (2 parallel workers, waits for Queue 5)
│  └─ Generate images dengan Banana AI
│     Time: 5-10 min (parallel!)
│
└─ Queue 7: Schema + Metadata (1 worker, waits for Queue 6)
   └─ Add JSON-LD, SEO metadata
      Time: 5 min

Day 1 - 6 PM: All 50 articles READY in Publishing Queue

Day 2 - 9 AM: Scheduler publishes article #1
Day 3 - 9 AM: Scheduler publishes article #2
...
Day 51 - 9 AM: Scheduler publishes article #50

Total Time to First Article: ~3-4 hours
Total Cost per Article: $0.02-0.06
(Gemini + Banana AI)
```

---

## 🔄 Detailed Flow by Phase

### PHASE 1: Keyword Discovery (SERP-based)

**Code Flow:**
```python
# Input
seeds = ["competitor1.com", "competitor2.com"]

# Process
for seed in seeds:
    candidates = discover.collect(seed)  # autosuggest + related + PAA + top terms
    # Returns: [
    #   {"keyword": "ml", "intent_inferred": "informational", "signal_type": "suggestion"},
    #   {"keyword": "ai", "intent_inferred": "commercial", "signal_type": "top_terms"}
    # ]
    all_keywords.extend(candidates)

# Output
# all_keywords = 1000+ candidate keywords with SERP signals
```

---

### PHASE 2: Deduplication & Scoring

**Code Flow:**
```python
# Input
all_keywords = [1000 raw keywords]

# Process
df = pd.DataFrame(all_keywords)
df = df.drop_duplicates(subset=['keyword'])  # Keep unique
df['opportunity_score'] = (
    (df['volume'] / (df['difficulty'] + 1)) *
    df['intent'].map({'commercial': 1.5, 'informational': 1.0})
)
df = df.sort_values('opportunity_score', ascending=False)

# Output
# target_keywords.csv dengan 500 unique keywords, ranked
```

---

### PHASE 3: SERP Scraping dengan CamoufoxBrowser

**Code Flow:**
```python
# Input
keyword = "machine learning"

# Process
browser = await launch(fingerprint={...}, proxy=...)
page = await browser.new_page()
await page.goto("https://www.google.com/search?q=machine learning")

# Extract AI Overview
ai_overview = await page.query_selector("div[data-sgse]").inner_text()

# Extract organic results (top 10)
results = []
for item in await page.locator("div.g").all()[:10]:
    title = await item.locator("h3 a").inner_text()
    url = await item.locator("h3 a").get_attribute("href")
    results.append({"title": title, "url": url})

# Extract PAA (8 questions)
paa = []
for item in await page.locator("div.related-question").all()[:8]:
    question = await item.locator(".Ks6ıd").inner_text()
    paa.append({"question": question})

# Output
serp_data = {
    "keyword": "machine learning",
    "ai_overview": "Machine learning is...",
    "organic_results": [...],
    "paa": [...]
}
```

---

### PHASE 4: Tone Detection dari Top 3 Articles

**Code Flow:**
```python
# Input
serp_data = {organic_results: [top 3 articles]}

# Process
top_3_urls = [r['url'] for r in serp_data['organic_results'][:3]]

for url in top_3_urls:
    content = await scrape_article(url)
    tone = analyze_tone(content)
    # Extract: formality, tone, mood, readability

# Merge all 3 analyses
dominant_tone = vote(tones)  # Most common
avg_formality = average(formality_scores)

# Output
tone_profile = {
    "tone": "professional",
    "formality_score": 72,
    "mood": "helpful",
    "atmosphere": "formal"
}
```

---

### PHASE 5: Content Generation

**Code Flow:**
```python
# Input
keyword = "machine learning"
serp_data = {...}
tone_profile = {tone: "professional", formality_score: 72}

# Build prompt
prompt = f"""
Write article about "{keyword}" with:
- Tone: {tone_profile['tone']}
- Formality: {tone_profile['formality_score']}/100
- Answer these questions: {serp_data['paa']}
- Include 5+ citations
- Word count: 2500+
- Structure with E-E-A-T signals
"""

# Process
article = await gemini.generate(prompt)

# Output
article = {
    "title": "Machine Learning: Complete Guide...",
    "content": "<h1>Machine Learning...</h1>...",
    "word_count": 2567,
    "citations": 6
}
```

---

### PHASE 6: Image Generation dengan Banana AI

**Code Flow:**
```python
# Input
article = {...}
tone_profile = {tone: "professional", mood: "helpful"}

# Extract concepts dari article
concepts = extract_key_concepts(article["excerpt"])
# Result: ["machine learning", "AI", "algorithms"]

# Build smart image prompt
image_prompt = f"""
Create professional image for article about "{article['title']}"

Visual elements: {concepts}
Tone: {tone_profile['tone']}
Mood: {tone_profile['mood']}

Format: 1200x675px, high quality
"""

# Process
image = await banana_ai.generate(image_prompt)

# Output
image = {
    "url": "https://...",
    "base64": "iVBORw0KGgo...",
    "width": 1200,
    "height": 675
}
```

---

### PHASE 7: Schema Markup

**Code Flow:**
```python
# Input
article = {...}
image = {...}

# Generate Article schema
article_schema = {
    "@context": "https://schema.org",
    "@type": "Article",
    "headline": article['title'],
    "image": image['url'],
    "author": {"@type": "Person", "name": "Author Name"},
    "datePublished": "2025-11-01",
    "articleBody": article['content']
}

# Generate FAQPage schema dari PAA
faq_schema = {
    "@context": "https://schema.org",
    "@type": "FAQPage",
    "mainEntity": [
        {
            "@type": "Question",
            "name": paa_question,
            "acceptedAnswer": {"@type": "Answer", "text": "..."}
        }
    ]
}

# Output
schemas = [article_schema, faq_schema, ...]
```

---

### PHASE 8: WordPress Publishing

**Code Flow:**
```python
# Input (article ready in queue)
article_data = {
    "title": "...",
    "content": "...",
    "image_base64": "...",
    "schemas": [...]
}

# Step 1: Upload image
media_response = await wp.upload_media(
    image_base64=article_data['image_base64'],
    filename="featured-image.jpg"
)
media_id = media_response['id']  # e.g., 12345

# Step 2: Create post
post_response = await wp.create_post(
    title=article_data['title'],
    content=article_data['content'],
    featured_media=media_id,
    status="publish",
    categories=[5],
    tags=[10, 15, 20]
)
post_id = post_response['id']
post_url = post_response['link']

# Step 3: Add schema markup (via plugin hook)
await wp.add_schema_markup(post_id, article_data['schemas'])

# Output
published = {
    "post_id": 12345,
    "post_url": "https://yourblog.com/machine-learning/",
    "status": "published"
}
```

---

## 💰 Cost Summary (Per Article)

```
Keyword Discovery: $0.00     (SERP-based)
CamoufoxBrowser:   $0.00     (FREE)
Banana AI:         $0.01     (image generation)
Gemini:            $0.01-0.05 (content generation)
WordPress:         $0.00     (FREE)
─────────────────────────
TOTAL:             $0.02-0.06 per article

vs
Freelance writer: $50-200 per article (100x more expensive!)
```

---

## 🎯 Key Takeaways

1. Keyword Discovery (SERP-based) → Discover keywords dari competitors
2. **Deduplication** → Remove duplicates, rank by opportunity
3. **CamoufoxBrowser** → DIY SERP scraping (FREE, anti-detect)
4. **Tone Detection** → Copy tone dari Google ranking articles
5. **Content Generation** → E-E-A-T articles dengan tone matching
6. **Image Generation** → Context-aware images dari article
7. **Schema Markup** → Full JSON-LD for GEO optimization
8. **WordPress Publishing** → 1 per day, automated scheduler

**Total Pipeline Time:** 3-4 hours untuk setup, kemudian 1 artikel per hari seumur hidup!

---

*Complete End-to-End Flow untuk Content Generation + Publishing*
