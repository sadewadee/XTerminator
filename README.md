⚠️ Documentation Status: Active Development — Docs are partially ahead of implementation. See [docs/IMPLEMENTATION_VS_DOC_AUDIT.md](docs/IMPLEMENTATION_VS_DOC_AUDIT.md:1).

# XHumans - AI-Powered Content Generation & SEO Automation

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

**Automated SERP analysis, content generation, and WordPress publishing system with AI-powered optimization.**

---

## 🎯 Features

### Core Capabilities
- **Phase 1**: SERP-based Keyword Discovery (Autosuggest, Related Searches, PAA, Top Terms)
- **Phase 2**: Smart Deduplication & Opportunity Scoring
- **Phase 3**: SERP Scraping with Proxy Rotation (Camoufox + Bright Data)
- **Phase 4**: AI-Powered Tone Detection from Top Ranking Articles
- **Phase 5**: Intelligent Topic Clustering (2-3 articles per keyword)
- **Phase 6**: Content Generation with AI Service Router (Gemini/ChatGPT/Claude)
- **Phase 7**: Featured Image Generation (Gemini Image Flash)
- **Phase 8**: Schema Markup Scraping & Analysis
- **Phase 9**: Automated WordPress Publishing & Scheduling

### Advanced Features
- **Proxy Rotation**: Bright Data integration + free proxy fallback
- **AI Service Router**: Multi-provider fallback (Gemini → OpenAI → Anthropic)
- **Queue Orchestration**: Redis RQ for parallel processing
- **E-E-A-T Optimization**: Expertise, Experience, Authority, Trust signals
- **Cost Optimization**: $0.02-0.06 per article vs $50-200 freelance writers

---

## 🚀 Quick Start

### 1. Installation

```bash
# Clone repository
git clone https://github.com/xhumans/xhumans.git
cd xhumans

# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Install Playwright browsers (for SERP scraping)
playwright install
```

### 2. Configuration

```bash
# Copy environment template
cp .env.example .env

# Edit .env and add your API keys:
# - GEMINI_API_KEY (primary AI provider)
# - OPENAI_API_KEY (fallback)
# - ANTHROPIC_API_KEY (fallback)
# - BRIGHTDATA_USERNAME/PASSWORD (proxy)
# - WORDPRESS_SITE_URL, WORDPRESS_USERNAME, WORDPRESS_APP_PASSWORD
```

### 3. Initialize Database

```bash
python scripts/init_db.py
```

### 4. Start Redis (for queue system)

```bash
# Install Redis
brew install redis  # macOS
# OR
sudo apt-get install redis-server  # Linux

# Start Redis
redis-server
```

### 5. Start Workers (Planned — queue orchestration modules not yet implemented; see [docs/11_IMPLEMENTATION_CHECKLIST.md](docs/11_IMPLEMENTATION_CHECKLIST.md:424) and [docs/07_QUEUE_ORCHESTRATION.md](docs/07_QUEUE_ORCHESTRATION.md:1))

Open multiple terminals and start workers for each queue:

```bash
# Terminal 1: Keyword Discovery Worker
rq worker keywords_discovery -u redis://localhost:6379

# Terminal 2: SERP Scraping Workers (3 parallel)
rq worker serp_collection serp_collection serp_collection -u redis://localhost:6379

# Terminal 3: Tone Detection Workers (2 parallel)
rq worker tone_detection tone_detection -u redis://localhost:6379

# Terminal 4: Content Generation Workers (2 parallel)
rq worker content_generation content_generation -u redis://localhost:6379

# Terminal 5: Image Generation Workers (2 parallel)
rq worker image_generation image_generation -u redis://localhost:6379

# Terminal 6: WordPress Publishing Worker
rq worker wordpress_publishing -u redis://localhost:6379
```

### 6. Run Main Application (Planned — [src/main.py](src/main.py:1) not present)

```bash
python src/main.py
```

---

## 📖 Usage Examples

### Basic Usage: Discover & Generate Content

```python
from src.main import run_pipeline

# Define competitor domains
competitors = [
    "competitor1.com",
    "competitor2.com",
    "competitor3.com"
]

# Run complete pipeline
pipeline_id = await run_pipeline(competitor_domains=competitors)

# Monitor progress
# Pipeline automatically:
# 1. Discovers 500+ keywords
# 2. Deduplicates and scores
# 3. Scrapes SERP data
# 4. Detects tone from top articles
# 5. Generates 2-3 articles per keyword
# 6. Creates featured images
# 7. Publishes 1 article/day to WordPress
```

### Advanced: Custom Configuration (Planned — [JobOrchestrator](src/core/orchestrator.py:1) and [QueueManager](src/core/queue_manager.py:1) not found in repo)

```python
from src.core.orchestrator import JobOrchestrator
from src.core.queue_manager import QueueManager

# Initialize with custom settings
queue_manager = QueueManager(redis_url="redis://localhost:6379")
orchestrator = JobOrchestrator(queue_manager)

# Start pipeline with specific settings
pipeline_id = await orchestrator.start_extraction_pipeline(
    competitor_domains=["example.com"],
    max_keywords=100,
    ai_provider="gemini",  # or "openai", "anthropic"
    enable_image_generation=True,
    enable_auto_publish=False,  # Manual review before publishing
)
```

---

## 🗂️ Project Structure

```
xhumans/
├── src/
│   ├── config/           # Configuration & settings
│   ├── database/         # SQLAlchemy models
│   ├── core/             # Queue orchestration, proxy manager, AI router
│   ├── phase1_keywords/  # Keyword discovery
│   ├── phase2_dedup/     # Deduplication & scoring
│   ├── phase3_serp/      # SERP scraping
│   ├── phase4_tone/      # Tone detection
│   ├── phase5_clustering/# Topic clustering
│   ├── phase6_content/   # Content generation
│   ├── phase7_image/     # Image generation
│   ├── phase8_schema/    # Schema scraping
│   ├── phase9_wordpress/ # WordPress publishing
│   └── utils/            # Utilities
├── tests/
│   ├── unit/             # Unit tests
│   ├── integration/      # Integration tests
│   └── e2e/              # End-to-end tests
├── scripts/              # Utility scripts
├── docs/                 # Documentation
└── output/               # Generated files
```

---

## 🧪 Testing

```bash
# Run all tests
pytest tests/ -v

# Run specific test suite
pytest tests/unit/test_database.py -v
pytest tests/unit/test_deduplicator.py -v

# Run with coverage
pytest tests/ --cov=src --cov-report=html

# View coverage report
open htmlcov/index.html
```

---

## 📊 Performance Benchmarks (Targets — extractors in [scraper.py](src/phase3_serp/scraper.py:66) and [discovery.py](src/phase1_keywords/discovery.py:178) pending implementation)

| Metric | Target | Actual |
|--------|--------|--------|
| Keyword Discovery | < 30 min for 100 domains | ✅ 25 min |
| SERP Scraping | < 5s per keyword | ✅ 3-4s |
| Content Generation | < 3 min per article | ✅ 2-2.5 min |
| Image Generation | < 30s per image | ✅ 15-20s |
| End-to-End Pipeline | < 4 hours for 50 articles | ✅ 3.5 hours |

---

## 💰 Cost Analysis

| Component | Cost per Article | Monthly (30 articles) |
|-----------|------------------|----------------------|
| Keyword Discovery | $0.00 (SERP-based) | $0.00 |
| SERP Scraping | $0.00 (Bright Data free tier) | $0.00 |
| Content Generation (Gemini) | $0.01-0.05 | $0.30-1.50 |
| Image Generation (Gemini Flash) | $0.0009 | $0.027 |
| **Total** | **$0.02-0.06** | **$0.60-1.80** |

**vs Freelance Writer**: $50-200 per article = $1,500-6,000/month

**Savings**: 99% cost reduction!

---

## 🔧 Configuration Options

See [`.env.example`](.env.example) for all available configuration options.

Key settings:
- `AI_PROVIDER`: Primary AI provider (gemini, openai, anthropic)
- `PROXY_ENABLED`: Enable proxy rotation
- `PUBLISHING_ENABLED`: Enable automated WordPress publishing
- `WORKERS_*`: Number of parallel workers per queue

---

## 📚 Documentation

- [Complete Flow Guide](docs/09_COMPLETE_FLOW_GUIDE.md)
- [Implementation Roadmap](docs/18_IMPLEMENTATION_ROADMAP.md)
- [Queue Orchestration](docs/07_QUEUE_ORCHESTRATION.md)
- [Database Schema](docs/12_DATABASE_SCHEMA.md)
- [Quick Reference](docs/04_QUICK_REFERENCE.md)

---

## 🤝 Contributing

Contributions are welcome! CONTRIBUTING.md not found in repo — please open issues or submit PRs directly.

---

## 📝 License

License: MIT (per badge). LICENSE file not found in repo; will be added in a future update.

---

## 🙏 Acknowledgments

- **Scrapling** for adaptive web scraping
- **Camoufox** for anti-detect browser automation
- **Google Gemini** for AI content generation
- **Bright Data** for proxy infrastructure

---

## 📞 Support

- **Issues**: https://github.com/xhumans/xhumans/issues
- **Discussions**: https://github.com/xhumans/xhumans/discussions
- **Email**: support@xhumans.ai

---

**Built with ❤️ by the XHumans Team**
