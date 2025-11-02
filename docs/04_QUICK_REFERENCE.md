# Quick Reference & Cheat Sheet

## Cost Analysis

### Per Article
| Item | Cost |
|------|------|
| Keyword Discovery | $0.00 |
| AI Generation | $0.01-0.05 |
| **Total** | **$0.18-0.55** |

### Bulk (100 keywords → 20 articles)
| Item | Cost |
|------|------|
| Keyword Discovery | $0 |
| AI Provider | $0.20-1.00 |
| **Total** | **$17-51** |

### Cost Per Article (Bulk)
$0.85-2.55 (including all research + generation)

### Comparison
- Freelance writer: $50-200/article (20-100x more expensive)
- Content agency: $300-1000/article (120-1000x more expensive)
- Manual research: 4-8 hours/article ($40-160 in time)

---

## Timeline Estimates

| Phase | Duration | What You Get |
|-------|----------|-------------|
| Setup | Day 1 | Environment configured |
| Phase 1-2 | Days 2-3 | target_keywords.csv (ranked) |
| Phase 3-4 | Days 4-5 | SERP data + analysis |
| Phase 5-6 | Days 6-7 | Draft articles generated |
| Phase 7-8 | Days 8-9 | Final articles ready |
| Testing | Day 10 | Quality verified |

**Total: 2 weeks per 20 articles**

---

## Success Metrics to Track

### Phase 1: Keyword Extraction
```
✓ Total keywords: 1000+
✓ Keywords per domain: 100+
✓ Average opportunity: 25+
✓ Processing time: <30 min for 100 domains
```

### Phase 2: Processing
```
✓ After deduplication: 500+ unique
✓ Dedup rate: 30-40%
✓ High opportunity: 20%+
```

### Phase 3-4: SERP Collection
```
✓ Success rate: 95%+
✓ Avg PAA questions: 5+
✓ Featured snippets: 70%+
✓ Knowledge panels: 40%+
```

### Phase 6: Content Generation
```
✓ Articles generated: 20+
✓ Avg word count: 2500+
✓ Citations per article: 5+
✓ E-E-A-T coverage: 100%
```

### Phase 8: Schema Markup
```
✓ Article schema: 100%
✓ Author schema: 100%
✓ FAQPage schema: 90%+
✓ Validation success: 95%+
```

---

## SERP Keyword Discovery Quick Start

```python
# Provider-agnostic discovery pseudocode
from keyword_discovery import KeywordDiscovery

# Initialize
kd = KeywordDiscovery(throttle_ms=500, search_engine="google")

# Discover from one seed (domain or topic)
candidates = await kd.collect("competitor.com")

# Discover from multiple seeds
all_candidates = []
for seed in ["competitor1.com", "competitor2.com"]:
    all_candidates.extend(await kd.collect(seed))

# Process
deduplicated = deduplicate(all_candidates)
scored = calculate_opportunity_proxy(deduplicated)  # optional if proxies available
df = pd.DataFrame(scored).sort_values('term_frequency', ascending=False)

# Save
df.to_csv('target_keywords.csv')
```

---

## E-E-A-T Checklist

For every article, ensure:

### Expertise (E)
- [ ] Define key terms clearly
- [ ] Explain technical concepts
- [ ] Show methodology
- [ ] Demonstrate deep knowledge

### Experience (E)
- [ ] Include real-world case study
- [ ] Share personal insights
- [ ] Provide practical examples
- [ ] Show lessons learned

### Authoritativeness (A)
- [ ] Cite 5+ authoritative sources
- [ ] Include expert quotes
- [ ] Add data/statistics with sources
- [ ] Link to authority sites
- [ ] Internal linking strategy

### Trustworthiness (T)
- [ ] Author bio with credentials
- [ ] Professional photo
- [ ] Publication date + updated date
- [ ] Author social profiles
- [ ] Conflict of interest disclaimer

---

## GEO Optimization Checklist

### For Google SGE
- [ ] Answer in first paragraph
- [ ] Clear H1, H2, H3 structure
- [ ] Explicit citations
- [ ] TL;DR section
- [ ] Tables for data

### For Perplexity AI
- [ ] Multi-source citations (3-5+)
- [ ] Different perspectives
- [ ] Recent research
- [ ] Expert credentials

### For ChatGPT
- [ ] Comprehensive explanations
- [ ] Clear methodology
- [ ] Multiple examples
- [ ] Actionable takeaways

### For Traditional SEO
- [ ] Keyword in title, H1, first 100 words
- [ ] Meta description (155 chars)
- [ ] 3-5 internal links
- [ ] Image alt text
- [ ] Mobile-friendly

---

## Environment Setup

```bash
# Create .env
export SERP_THROTTLE_MS="500"
export SEARCH_ENGINE="google"
export AI_PROVIDER="gemini"
export GEMINI_API_KEY="your_key"

# Or: Create .env file
cat > .env << EOF
SERP_THROTTLE_MS=500
SEARCH_ENGINE=google
AI_PROVIDER=gemini
GEMINI_API_KEY=your_key
ARTICLE_TARGET_WORD_COUNT=2500
MIN_CITATIONS=5
TARGET_SGE=true
TARGET_PERPLEXITY=true
TARGET_CHATGPT=true
EOF

# Test
python test_apis.py
```

---

## Common Issues & Solutions

| Issue | Solution |
|-------|----------|
| CAPTCHA/429 blocked | Enable SERP_THROTTLE_MS and add retry with backoff |
| Proxy issues | Switch proxy provider or rotate IPs |
| Poor content quality | Increase word count target |
| Missing citations | Add MIN_CITATIONS=8 |
| Schema validation fails | Validate with schema.org tool |

---

## File Outputs

After running complete pipeline:

```
output/
├─ target_keywords.csv           ← Keywords ranked
├─ serp_data.json               ← SERP intelligence
├─ articles/
│  ├─ article_001.html          ← Final article
│  ├─ article_002.html
│  └─ article_NNN.html
├─ schema/
│  ├─ article_001_schema.json    ← JSON-LD
│  ├─ article_002_schema.json
│  └─ article_NNN_schema.json
├─ metadata/
│  ├─ seo_metadata.json          ← SEO info
│  ├─ og_tags.json               ← Open Graph
│  └─ author_bio.md              ← Author info
└─ logs/
   └─ pipeline_YYYYMMDD_HHMMSS.log
```

---

## Opportunity Score Formula

```
Opportunity Score = (Volume / (Difficulty + 1)) × Intent_Weight

Intent Weights:
- Commercial: 1.5
- Transactional: 1.4
- Informational: 1.0
- Navigational: 0.8

Example:
Volume: 1000
Difficulty: 30
Intent: "commercial"

Score = (1000 / 31) × 1.5 = 48.4 ← High opportunity!
```

---

## Configuration Recommendations

### Budget Mode (Cheap)
```env
AI_PROVIDER=gemini
ARTICLE_TARGET_WORD_COUNT=1500
MIN_CITATIONS=3
GEMINI_TEMPERATURE=0.7
```

### Premium Mode (Quality)
```env
AI_PROVIDER=chatgpt
ARTICLE_TARGET_WORD_COUNT=3500
MIN_CITATIONS=8
INCLUDE_CASE_STUDY=true
TARGET_SGE=true
TARGET_PERPLEXITY=true
TARGET_CHATGPT=true
```

### Speed Mode (Fast)
```env
BATCH_PROCESSING=true
PARALLEL_WORKERS=3
CACHE_SERP_DATA=true
SKIP_HUMANIZATION=false
```

---

## Key Contacts & Resources

### API Documentation
- Camoufox: https://github.com/daijro/camoufox
- Gemini: https://ai.google.com/docs
- ChatGPT: https://platform.openai.com/docs

### Validation Tools
- Schema: https://schema.org/validator
- Rich Results: https://search.google.com/test/rich-results
- SERP: https://www.google.com/search

### Learning
- E-E-A-T: https://developers.google.com/search/fundamentals/E-E-A-T
- GEO: https://developers.google.com/search/generative-ai-overview
- SEO: https://developers.google.com/search/docs

---

## Next Steps

1. **Today:** Read `01_README_START_HERE.md`
2. **This week:** Read `03_WORKFLOW_LENGKAP.md` + get API keys
3. **Next week:** Set up environment + test SERP scraping
4. **Week 3:** Discover first 100 keywords
5. **Week 4:** Generate first 10 articles
6. **Week 5+:** Scale and optimize

---

**Questions? See full documentation in:**
- `01_README_START_HERE.md`
- `02_MOZ_API_GUIDE.md`
- `03_WORKFLOW_LENGKAP.md`
