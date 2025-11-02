# SERP Keyword Discovery Guide (Provider-agnostic)

Status: Phase 1 uses SERP signals only: Autosuggest, Related Searches, People Also Ask (PAA), and top-N page term extraction.

## Inputs
- Seed topics or competitor domains/pages
- Optional: country_code for search targeting (ISO 3166-1 alpha-2)

## Discovery Signals
1. Autosuggest
   - Collect suggestions for seed queries
   - Expand with alphabet soup (a–z), space-prefix, and suffix variants
2. Related Searches
   - Scrape related queries from SERP footer
3. People Also Ask (PAA)
   - Collect questions and optionally the short answers/snippets
4. Top-N Page Term Extraction
   - Fetch top results (titles, H1/H2)
   - Extract frequent terms via TF-IDF, bigrams, and noun phrases

## Output
- 1000+ candidate keywords with SERP-derived signals:
  - intent_inferred (informational, transactional, commercial, navigational)
  - term_frequency score
  - paa_covered boolean/count
  - source_provider and signal_type for provenance

## Python (async) pseudocode (provider-agnostic)
```python
import os
import asyncio

class KeywordDiscovery:
    def __init__(self, throttle_ms: int = 500, search_engine: str = "google"):
        self.throttle_ms = throttle_ms
        self.search_engine = search_engine

    async def autosuggest(self, seed: str) -> list[dict]:
        # Fetch autosuggest terms with basic expansion (a–z)
        # Returns: [{"keyword": "...", "source_provider": "serp_autosuggest", "signal_type": "suggestion"}]
        ...

    async def related_searches(self, seed: str) -> list[dict]:
        # Scrape related searches from SERP
        ...

    async def paa_questions(self, seed: str) -> list[dict]:
        # Collect PAA questions (+ optional short answers)
        ...

    async def extract_terms_from_top_pages(self, seed: str, top_n: int = 10) -> list[dict]:
        # Fetch titles/H1/H2 for top-N, run TF-IDF/bigrams to extract candidate terms
        ...

    async def collect(self, seed: str) -> list[dict]:
        # Merge all signals per seed, dedup by keyword, annotate provenance
        ...

async def discover_from_seeds(seeds: list[str], throttle_ms: int = 500) -> list[dict]:
    kd = KeywordDiscovery(throttle_ms=throttle_ms)
    all_candidates = []
    for seed in seeds:
        candidates = await kd.collect(seed)
        all_candidates.extend(candidates)
    # Dedup and normalize here if needed
    return all_candidates
```

## Environment (optional)
```bash
export SERP_THROTTLE_MS=500
export SEARCH_ENGINE=google
```

## Error Handling
- Respect throttling and backoff on 429
- Cache responses monthly to avoid repeat scraping
- Validate HTML selectors periodically due to SERP layout changes

## Rate Limiting & Caching
- Throttle between requests (SERP_THROTTLE_MS)
- Deduplicate suggestions and PAA per seed
- Cache related searches and top-N page terms for 30–60 days

For end-to-end usage in this project, refer to [03_WORKFLOW_LENGKAP.md](03_WORKFLOW_LENGKAP.md).