# Schema Markup Scraping - Data Enrichment Strategy

**Purpose:** Extract schema markup from ranking articles to enrich dataset & understand how competitors structure data

**Date:** Nov 1, 2025
**Version:** 1.0
**Important:** We SCRAPE schema for insights, but WordPress SEO plugin handles generation

---

## 🔍 Why Scrape Schema?

### What We Gain

1. **Understanding Competitor Structure**
   - How competitors mark up their content
   - Which schema types rank best
   - Schema patterns in top 10 results

2. **Dataset Enrichment**
   - Know what schema competitors use
   - Identify schema opportunities
   - Track schema evolution

3. **Quality Metrics**
   - Which articles have schema? (better signal)
   - How comprehensive is their schema?
   - Schema completeness correlation with ranking

4. **Insights for Content Generation**
   - What structure helps ranking?
   - Which schema types are critical?
   - Common schema patterns in top results

### What We DON'T Do

❌ Generate schema markup (WordPress SEO plugin handles this)
❌ Store schema in generated content (redundant)
❌ Manual schema verification (automated via plugin)

---

## 📊 Schema Types to Scrape

From SERP top 10, extract these schema types:

```python
SCHEMA_TYPES_TO_SCRAPE = [
    'Article',          # Basic article metadata
    'NewsArticle',      # News-specific metadata
    'BlogPosting',      # Blog post metadata
    'ScholarlyArticle', # Academic articles
    'WebPage',          # General webpage metadata
    'Organization',     # Publisher/site organization
    'Person',           # Author information
    'BreadcrumbList',   # Navigation hierarchy
    'FAQPage',          # FAQ structured data
    'Thing',            # Generic entities (fallback)
]
```

---

## 💻 Implementation: Schema Scraper

### Class: Schema Extractor

```python
import json
from typing import Dict, List, Optional
from urllib.parse import urljoin
import asyncio
from camoufox import launch

class SchemaMarkupScraper:
    """
    Extract schema markup from webpages
    """

    def __init__(self):
        self.schema_types = [
            'Article', 'NewsArticle', 'BlogPosting', 'ScholarlyArticle',
            'WebPage', 'Organization', 'Person', 'BreadcrumbList', 'FAQPage'
        ]

    async def extract_schema_from_url(self, url: str) -> dict:
        """
        Extract all schema markup from a URL

        Args:
            url: Page URL to scrape

        Returns:
            {
                "url": "https://...",
                "success": bool,
                "schemas": [
                    {
                        "type": "Article",
                        "data": {...},
                        "completeness_score": 0-100
                    },
                    ...
                ],
                "schemas_found": int,
                "has_json_ld": bool,
                "has_microdata": bool,
                "error": str (if failed)
            }
        """

        print(f"[SCHEMA] Scraping: {url}")

        try:
            # Launch browser
            browser = await launch(
                headless=True,
                fingerprint={
                    "screen": {"width": 1920, "height": 1080},
                    "timezone": "America/New_York",
                    "language": "en-US"
                }
            )

            page = await browser.new_page()
            await page.goto(url, wait_until="networkidle", timeout=30000)

            # Extract JSON-LD (most common)
            json_ld_scripts = await page.query_selector_all(
                'script[type="application/ld+json"]'
            )

            schemas = []

            for script in json_ld_scripts:
                try:
                    json_text = await script.inner_text()
                    schema_data = json.loads(json_text)

                    # Handle @graph structure
                    if isinstance(schema_data, dict) and '@graph' in schema_data:
                        for item in schema_data['@graph']:
                            schema_obj = self._process_schema_item(item)
                            if schema_obj:
                                schemas.append(schema_obj)
                    else:
                        schema_obj = self._process_schema_item(schema_data)
                        if schema_obj:
                            schemas.append(schema_obj)

                except json.JSONDecodeError as e:
                    print(f"[SCHEMA] Failed to parse JSON-LD: {str(e)}")
                    continue

            # Also extract microdata (less common but valuable)
            microdata = await self._extract_microdata(page)
            if microdata:
                schemas.extend(microdata)

            await browser.close()

            return {
                "url": url,
                "success": True,
                "schemas": schemas,
                "schemas_found": len(schemas),
                "has_json_ld": len(json_ld_scripts) > 0,
                "has_microdata": bool(microdata),
                "schema_types": list(set([s['type'] for s in schemas]))
            }

        except Exception as e:
            print(f"[SCHEMA] Error: {str(e)}")
            return {
                "url": url,
                "success": False,
                "error": str(e),
                "schemas": []
            }

    def _process_schema_item(self, item: dict) -> Optional[dict]:
        """
        Process individual schema item
        """

        if not isinstance(item, dict):
            return None

        schema_type = item.get('@type', 'Unknown')

        # Skip if not a tracked type
        if schema_type not in self.schema_types and not self._is_generic_type(schema_type):
            return None

        # Calculate completeness score
        completeness = self._calculate_completeness(schema_type, item)

        return {
            "type": schema_type,
            "data": item,
            "completeness_score": completeness,
            "required_fields": self._get_required_fields(schema_type),
            "has_all_required": self._has_all_required(schema_type, item),
            "missing_fields": self._get_missing_fields(schema_type, item)
        }

    def _calculate_completeness(self, schema_type: str, data: dict) -> int:
        """
        Calculate schema completeness (0-100)
        """

        required_fields = self._get_required_fields(schema_type)
        optional_fields = self._get_optional_fields(schema_type)

        if not required_fields:
            return 50  # Default for unknown types

        # Score = (required met * 2 + optional met) / (required total * 2 + optional total) * 100
        required_met = sum(1 for field in required_fields if field in data)
        optional_met = sum(1 for field in optional_fields if field in data)

        total_possible = (len(required_fields) * 2) + len(optional_fields)
        if total_possible == 0:
            return 50

        score = ((required_met * 2) + optional_met) / total_possible * 100
        return round(score)

    def _get_required_fields(self, schema_type: str) -> list:
        """
        Get required fields for schema type
        """

        required = {
            'Article': ['headline', 'datePublished', 'author'],
            'BlogPosting': ['headline', 'datePublished', 'author', 'content'],
            'NewsArticle': ['headline', 'datePublished', 'author'],
            'Organization': ['name', 'url', 'logo'],
            'Person': ['name'],
            'BreadcrumbList': ['itemListElement'],
            'FAQPage': ['mainEntity'],
            'ScholarlyArticle': ['headline', 'author', 'datePublished']
        }

        return required.get(schema_type, [])

    def _get_optional_fields(self, schema_type: str) -> list:
        """
        Get optional but recommended fields
        """

        optional = {
            'Article': ['image', 'description', 'keywords', 'articleBody'],
            'BlogPosting': ['image', 'description', 'keywords', 'commentCount'],
            'NewsArticle': ['image', 'description', 'articleBody'],
            'Organization': ['sameAs', 'address', 'telephone', 'contactPoint'],
            'Person': ['url', 'sameAs', 'jobTitle'],
            'BreadcrumbList': ['name', 'position', 'item'],
            'FAQPage': ['name', 'acceptedAnswer'],
            'ScholarlyArticle': ['image', 'description', 'keywords', 'about']
        }

        return optional.get(schema_type, [])

    def _has_all_required(self, schema_type: str, data: dict) -> bool:
        """Check if all required fields are present"""
        required = self._get_required_fields(schema_type)
        return all(field in data for field in required)

    def _get_missing_fields(self, schema_type: str, data: dict) -> list:
        """Get list of missing required fields"""
        required = self._get_required_fields(schema_type)
        return [field for field in required if field not in data]

    def _is_generic_type(self, schema_type: str) -> bool:
        """Check if it's a generic schema.org type"""
        generic_types = ['Thing', 'CreativeWork', 'MediaObject', 'Intangible']
        return schema_type in generic_types

    async def _extract_microdata(self, page) -> list:
        """
        Extract microdata format schemas
        """

        try:
            microdata = await page.evaluate("""
                () => {
                    const items = [];
                    document.querySelectorAll('[itemscope]').forEach(el => {
                        items.push({
                            type: el.getAttribute('itemtype'),
                            properties: Array.from(el.querySelectorAll('[itemprop]')).map(p => ({
                                name: p.getAttribute('itemprop'),
                                value: p.textContent || p.getAttribute('content')
                            }))
                        });
                    });
                    return items;
                }
            """)

            return microdata if microdata else []

        except Exception as e:
            print(f"[SCHEMA] Microdata extraction error: {str(e)}")
            return []
```

---

## 🔄 Integration with SERP Scraping

### Add to Phase 2: SERP Collection

```python
async def collect_complete_serp_data(keyword: str, serp_data: dict) -> dict:
    """
    Enhanced SERP collection including schema markup
    """

    # Existing SERP data collection
    # ... (top 10, PAA, AI Overview, etc.)

    # NEW: Extract schema from top 10 results
    schema_scraper = SchemaMarkupScraper()

    print(f"[SERP] Extracting schema from top 10 results...")
    serp_data['top_10_schema'] = []

    for result in serp_data['top_10_results']:
        schema_info = await schema_scraper.extract_schema_from_url(result['url'])

        serp_data['top_10_schema'].append({
            'position': result['position'],
            'url': result['url'],
            'domain': result['domain'],
            'schemas': schema_info['schemas'],
            'schema_types': schema_info.get('schema_types', []),
            'schema_completeness': self._avg_completeness(schema_info['schemas'])
        })

        # Respectful delay
        await asyncio.sleep(1)

    return serp_data

def _avg_completeness(self, schemas: list) -> float:
    """Calculate average schema completeness"""
    if not schemas:
        return 0
    return sum(s['completeness_score'] for s in schemas) / len(schemas)
```

---

## 📊 Schema Analysis Output

### What We Store

```json
{
  "keyword": "machine learning",
  "serp_schemas": {
    "rank_1": {
      "url": "https://simplilearn.com/...",
      "domain": "simplilearn.com",
      "schemas": [
        {
          "type": "Article",
          "completeness_score": 87,
          "has_all_required": true,
          "required_fields": ["headline", "datePublished", "author"],
          "missing_fields": [],
          "optional_fields_present": ["image", "description", "keywords"]
        },
        {
          "type": "BreadcrumbList",
          "completeness_score": 92,
          "has_all_required": true
        }
      ],
      "schema_types_found": ["Article", "BreadcrumbList", "Organization"],
      "avg_completeness": 89
    },
    "rank_2": {...},
    "rank_3": {...},
    ...
  },
  "schema_insights": {
    "most_common_schemas": ["Article", "BreadcrumbList", "Organization"],
    "avg_completeness_top_3": 85,
    "avg_completeness_top_10": 78,
    "required_schema_types": ["Article"],
    "recommended_schema_types": ["BreadcrumbList", "FAQPage"],
    "schema_trend": "87% have Article schema, 65% have BreadcrumbList"
  }
}
```

---

## 🎯 Using Schema Insights

### For Dataset Enrichment

```python
class SchemaInsightsAnalyzer:
    """
    Analyze schema patterns to inform content strategy
    """

    def generate_schema_recommendations(self, serp_schemas: dict) -> dict:
        """
        Based on what top 10 use, recommend for our articles
        """

        # Count schema types in top 10
        schema_counts = {}
        for rank, rank_data in serp_schemas.items():
            for schema_type in rank_data.get('schema_types_found', []):
                schema_counts[schema_type] = schema_counts.get(schema_type, 0) + 1

        # Schemas that appear in top 3 are likely important
        top_3_schemas = self._get_top_3_schemas(serp_schemas)

        recommendations = {
            "critical_schemas": [
                s for s, count in schema_counts.items() if count >= 3
            ],
            "important_schemas": [
                s for s, count in schema_counts.items() if count >= 1
            ],
            "top_3_schemas": top_3_schemas,
            "avg_completeness_insight": self._analyze_completeness(serp_schemas),
            "recommendation": self._generate_recommendation(schema_counts, top_3_schemas)
        }

        return recommendations

    def _analyze_completeness(self, serp_schemas: dict) -> dict:
        """
        Analyze completeness patterns
        """

        completeness_scores = []
        for rank_data in serp_schemas.values():
            if 'avg_completeness' in rank_data:
                completeness_scores.append(rank_data['avg_completeness'])

        return {
            "avg_top_10": sum(completeness_scores) / len(completeness_scores) if completeness_scores else 0,
            "min": min(completeness_scores) if completeness_scores else 0,
            "max": max(completeness_scores) if completeness_scores else 0,
            "insight": "Articles with > 85% schema completeness tend to rank higher"
        }

    def _generate_recommendation(self, schema_counts: dict, top_3_schemas: list) -> str:
        """
        Generate human-readable recommendation
        """

        if not schema_counts:
            return "No schema found in top 10. Consider: Article + BreadcrumbList"

        critical = [s for s, count in schema_counts.items() if count >= 3]

        if not critical:
            return f"Top 10 uses: {', '.join(list(schema_counts.keys())[:3])}. Implement these."

        return f"Critical schemas found in top 10: {', '.join(critical)}. Our plugin will auto-generate these."
```

---

## 📈 Database Schema for Scraping

```sql
CREATE TABLE scrape_serp_schema_markup (
    id SERIAL PRIMARY KEY,
    keyword_id INTEGER NOT NULL REFERENCES target_keywords(id),

    -- Per ranking result
    ranking_position INTEGER,
    ranking_url VARCHAR(500),
    ranking_domain VARCHAR(255),

    -- Schema data
    schema_json JSONB,  -- Full schema markup data
    schema_types JSONB, -- Array of schema types found
    completeness_score DECIMAL(5, 2),

    -- Analysis
    has_article_schema BOOLEAN,
    has_breadcrumb_schema BOOLEAN,
    has_faq_schema BOOLEAN,
    has_organization_schema BOOLEAN,

    -- Insights
    required_fields_met INTEGER,
    optional_fields_present INTEGER,

    collected_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_keyword_id (keyword_id),
    INDEX idx_schema_types (schema_types)
);

CREATE TABLE schema_markup_insights (
    id SERIAL PRIMARY KEY,
    keyword_id INTEGER NOT NULL REFERENCES target_keywords(id) UNIQUE,

    -- Aggregated insights
    schemas_to_use JSONB,  -- ["Article", "BreadcrumbList", "FAQPage"]
    most_complete_competitor VARCHAR(500),
    most_complete_score DECIMAL(5, 2),

    -- Trend
    schema_trend TEXT,
    recommendations TEXT,

    created_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_keyword_id (keyword_id)
);
```

---

## 🔌 WordPress Plugin Handles Generation

### What The SEO Plugin Does

```
Our scraped schema data → Insights only
                      ↓
WordPress SEO Plugin (Yoast/Rank Math/etc):
  - Automatically generates Article schema
  - Auto-generates BreadcrumbList
  - Auto-generates Organization schema
  - Auto-generates FAQPage (from meta)
  - Validates completeness

Result: All schema auto-generated, optimized, valid
```

### What We Don't Do

❌ Generate schema in our code
❌ Output schema markup in articles
❌ Store generated schema in database
❌ Validate schema (plugin does this)

---

## 🚀 Implementation in Pipeline

### Updated Phase 2

```
PHASE 2.5: SCHEMA MARKUP SCRAPING (NEW)

Input:
  - Top 10 SERP results

Process:
  1. Extract JSON-LD from top 10 pages
  2. Extract microdata (if present)
  3. Analyze schema completeness
  4. Generate insights & recommendations

Output:
  - Schema markup data (for dataset)
  - Schema insights (for strategy)
  - Recommendations (what types matter)

Time: 2-3 minutes (respectful delays)
Cost: $0
Purpose: Dataset enrichment & insights (NOT generation)
```

---

## 💾 Cost & Performance

- **Cost:** $0 (no API calls)
- **Time:** 2-3 minutes per keyword
- **Data Enrichment:** Insights from top 10 competitors
- **Database Size:** ~100KB per keyword (schema data)
- **Value:** Understand what schema patterns rank well

---

*Schema Markup Scraping for Dataset Enrichment*
*Insights Only - WordPress SEO Plugin Handles Generation*
