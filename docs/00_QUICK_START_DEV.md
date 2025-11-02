⚠️ Documentation Status: Legacy Template — Structure and commands in this document may not apply to the current repository. Use [README.md](README.md:1) as the canonical quick start and environment guide.

# XTerminator - Quick Start for Developers

**Updated Version:** 2.0 - Self-Built Scraper + AI Rotation
**Last Updated:** Nov 2, 2025

---

## 🚀 Get Running in 5 Minutes

### Prerequisites
```bash
# Python 3.10+
python --version

# Git
git init
git config user.name "Your Name"
git config user.email "you@example.com"

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Setup Configuration
```bash
# Copy example env file
cp .env.example .env

# Edit .env with your API keys
# Minimum required:
# - DATABASE_URL
# - GEMINI_API_KEY (or other AI key)
# - REDIS_URL (optional, defaults to localhost:6379)
nano .env
```

### 3. Initialize Database
```bash
# Create database
createdb xhuman_dev

# Run migrations
alembic upgrade head

# Verify database
python -c "from config.database import engine; print('✓ Database connected')"
```

### 4. Test Core Components
```bash
# Test database
python -m pytest tests/test_database.py -v

# Test proxy manager
python -m pytest tests/test_proxy_manager.py -v

# Test AI router
python -m pytest tests/test_ai_router.py -v

# Test SERP scraper
python -m pytest tests/test_scraper.py -v
```

### 5. Run FastAPI Server
```bash
# Start the API
uvicorn main:app --reload --host 0.0.0.0 --port 8000

# Visit http://localhost:8000/docs (Swagger UI)
```

---

## 📦 Project Structure Quick Reference

```
xhuman/
├── src/
│   ├── scraper/
│   │   ├── serp_collector.py      # Main SERP scraper
│   │   ├── html_parser.py         # SERP signal extraction
│   │   └── cache.py               # SERP cache layer
│   │
│   ├── infrastructure/
│   │   ├── proxy_manager.py       # Proxy rotation
│   │   ├── user_agent_pool.py    # UA rotation
│   │   └── health_checker.py      # Health monitoring
│   │
│   ├── ai/
│   │   ├── ai_router.py           # AI service router
│   │   ├── usage_tracker.py       # Budget tracking
│   │   └── clients/               # AI service clients
│   │       ├── gemini_client.py
│   │       ├── openai_client.py
│   │       ├── claude_client.py
│   │       └── perplexity_client.py
│   │
│   ├── database/
│   │   ├── models.py              # SQLAlchemy ORM models
│   │   └── migrations/            # Alembic migrations
│   │
│   └── phases/
│       ├── phase1_keywords/
│       ├── phase3_serp/
│       ├── phase6_content/
│       └── ...
│
├── config/
│   ├── settings.py                # Configuration loading
│   ├── database.py                # DB engine
│   └── logging.py                 # Logging setup
│
├── queue/
│   ├── queue_manager.py           # Redis Queue
│   └── job_handlers.py            # Job definitions
│
├── tests/
│   ├── test_scraper.py
│   ├── test_proxy_manager.py
│   ├── test_ai_router.py
│   └── ...
│
├── .env.example                   # Configuration template
├── requirements.txt               # Python dependencies
├── alembic.ini                    # Database migrations config
├── main.py                        # FastAPI entry point
└── README.md
```

---

## 🔧 Key Commands

### Database Management
```bash
# Create migration
alembic revision --autogenerate -m "Add new table"

# Apply migrations
alembic upgrade head

# Rollback migration
alembic downgrade -1

# Check current version
alembic current
```

### Testing
```bash
# Run all tests
pytest -v

# Run specific test file
pytest tests/test_scraper.py -v

# Run tests with coverage
pytest --cov=src tests/ -v

# Run specific test
pytest tests/test_scraper.py::test_collect_keyword -v
```

### Proxy Management
```bash
# Health check all proxies
python -m src.infrastructure.proxy_manager --health-check

# Load proxies from file
python scripts/load_proxies.py --source free_proxy_list.txt

# Show proxy stats
python scripts/proxy_stats.py
```

### AI Service Management
```bash
# Test all AI services
python -m src.ai.ai_router --test-all

# Check monthly budgets
python scripts/check_ai_budgets.py

# Reset monthly counters
python scripts/reset_ai_budgets.py --month 2025-11
```

### SERP Scraper (Template — in this repository, see [src/phase3_serp/scraper.py](src/phase3_serp/scraper.py:1) for the SERP module)
```bash
# Test single keyword
python -m src.scraper.serp_collector --test-keyword "python programming"

# Scrape multiple keywords
python -m src.scraper.serp_collector --keywords keywords.txt

# Clear SERP cache
python -m src.scraper.cache --clear-all
python -m src.scraper.cache --clear-expired
```

### Queue Management
```bash
# Start queue worker
python -m src.queue.queue_manager --worker

# Monitor queue
python -m src.queue.queue_manager --monitor

# Clear failed jobs
python -m src.queue.queue_manager --clear-failed
```

---

## 🛠️ Common Development Tasks

### Add New AI Service
1. Create `src/ai/clients/newservice_client.py`
2. Implement `AsyncAIClient` interface
3. Add to `AIRouter.clients` dict
4. Add tests in `tests/test_newservice.py`
5. Update `.env.example` with new keys

### Add New SERP Signal
1. Edit `src/scraper/html_parser.py`
2. Add new parsing function (e.g., `parse_new_signal()`)
3. Call it in `SERPCollector.collect_keyword()`
4. Update `serp_cache` table schema
5. Add tests

### Add New Database Model
1. Create model in `src/database/models.py`
2. Create migration: `alembic revision --autogenerate`
3. Run migration: `alembic upgrade head`
4. Add tests for model
5. Add to `src/database/queries.py` if needed

---

## 🐛 Debugging

### Check Logs
```bash
# Real-time logs
tail -f logs/xhuman.log

# Filter errors
grep ERROR logs/xhuman.log

# Last 50 lines
tail -50 logs/xhuman.log
```

### Database Debugging
```bash
# Connect to database
psql xhuman_dev

# View proxy pool
SELECT id, ip_address, health_score, status FROM proxy_pool LIMIT 10;

# View SERP cache
SELECT keyword, cached_at, expires_at FROM serp_cache LIMIT 10;

# View AI usage
SELECT service, SUM(cost_usd) as total_cost FROM ai_usage_tracking GROUP BY service;
```

### API Testing
```bash
# Test with curl
curl -X GET http://localhost:8000/health

# Test with Python
import httpx
async with httpx.AsyncClient() as client:
    response = await client.get('http://localhost:8000/health')
    print(response.json())
```

---

## 🔐 Security Checklist

**Before Production:**
- [ ] Rotate all API keys in .env
- [ ] Enable HTTPS
- [ ] Setup firewall rules
- [ ] Enable database backups
- [ ] Setup monitoring/alerts
- [ ] Review CORS settings
- [ ] Enable rate limiting
- [ ] Setup API authentication
- [ ] Enable logging/auditing
- [ ] Document security policies

**Never Commit:**
- [ ] .env file (contains API keys!)
- [ ] __pycache__ directories
- [ ] .pyc files
- [ ] Database files (*.db)
- [ ] Test data with real values

---

## 📊 Monitoring Checklist

```python
# Add to your monitoring:

1. SERP Scraper Health
   - Success rate: >95%
   - Avg response time: <10s
   - Cache hit rate: >70%
   - Proxy health: >85% healthy

2. AI Service Health
   - Fallback triggers/month: <10
   - Monthly budget adherence: 100%
   - Service availability: >99%
   - Cost per article: <$0.35

3. Database Health
   - Connection pool: <80% utilization
   - Query performance: p95 <100ms
   - Disk space: >30% free
   - Backup status: daily, encrypted

4. Queue System
   - Job success rate: >95%
   - Avg job duration: track per phase
   - Worker utilization: 50-80%
   - Failed jobs: investigate immediately
```

---

## 🚨 Troubleshooting

### Proxy Connection Issues
```bash
# Problem: Proxies keep failing

# Solution 1: Run health check
python -m src.infrastructure.proxy_manager --health-check

# Solution 2: Reload proxy list
python scripts/load_proxies.py

# Solution 3: Lower health threshold (temporary)
# In .env: PROXY_MIN_HEALTH_SCORE=0.5

# Solution 4: Debug specific proxy
python -c "
from src.infrastructure.proxy_manager import ProxyManager
pm = ProxyManager()
pm.test_proxy('192.168.1.1:8080')
"
```

### AI Service Rate Limiting
```bash
# Problem: Getting 429 rate limit errors

# Solution 1: Check monthly budget
python scripts/check_ai_budgets.py

# Solution 2: Use fallback services
# In ai_router.py, check fallback_chain parameter

# Solution 3: Increase throttle
# In .env: increase SERP_THROTTLE_MS

# Solution 4: Contact service provider
# Check your account for rate limit settings
```

### SERP Scraper Not Working
```bash
# Problem: Scraper returns empty results

# Solution 1: Test CamoufoxBrowser
python -c "
from camoufox import CamoufoxBrowser
browser = CamoufoxBrowser()
print('✓ CamoufoxBrowser working')
"

# Solution 2: Check proxy
python -m src.infrastructure.proxy_manager --health-check

# Solution 3: Test with direct keyword
python -m src.scraper.serp_collector --test-keyword 'python'

# Solution 4: Check IP isn't blocked
# Try different proxy or wait 24h

# Solution 5: Check Playwright installation
playwright install
```

### Database Connection Issues
```bash
# Problem: Can't connect to database

# Solution 1: Check PostgreSQL running
psql --version

# Solution 2: Verify credentials
psql -U username -d xhuman_dev -c "SELECT 1"

# Solution 3: Check DATABASE_URL in .env
# Format: postgresql://user:password@host:port/dbname

# Solution 4: Reset database
dropdb xhuman_dev
createdb xhuman_dev
alembic upgrade head
```

---

## 📚 Documentation Map

| Document | Purpose | Read When |
|----------|---------|-----------|
| 00_PROJECT_INIT_GUIDE.md | Architecture & setup | Project overview needed |
| 00_QUICK_START_DEV.md | Development tasks | You're coding (you are here) |
| 03_WORKFLOW_LENGKAP.md | 9-phase pipeline | Understanding the flow |
| 12_DATABASE_SCHEMA.md | Database design | Adding models |
| 07_QUEUE_ORCHESTRATION.md | Queue system | Working with jobs |
| 05_WORDPRESS_AUTOMATION.md | Publishing | Integrating WordPress |
| 02_MOZ_API_GUIDE.md | SERP discovery | Keyword extraction |
| 06_TONE_DETECTION_SYSTEM.md | Tone analysis | Content matching |

---

## 🎯 Development Workflow

### Your First Feature
1. Create a feature branch
   ```bash
   git checkout -b feature/my-feature
   ```

2. Make your changes following code standards
   ```bash
   # Follow CLAUDE.md standards:
   # - Type hints on all functions
   # - Docstrings on public functions
   # - Error handling (no bare except)
   # - Tests for new code
   ```

3. Run tests
   ```bash
   pytest -v
   ```

4. Commit with clear message
   ```bash
   git commit -m "feat: Description of what you added"
   ```

5. Push to remote
   ```bash
   git push origin feature/my-feature
   ```

6. Create pull request
   ```bash
   gh pr create --fill
   ```

### Code Standards (Brief)
- **Type hints**: All function parameters and returns
- **Docstrings**: All public functions
- **Error handling**: Explicit except clauses, no bare `except:`
- **Tests**: New code needs tests
- **Commits**: Clear, concise, use conventional commits

---

## ⚡ Performance Tips

1. **SERP Caching**: Check cache before scraping
2. **Proxy Rotation**: Use healthy proxies only
3. **AI Batching**: Batch multiple prompts to same service
4. **Database Indexing**: Keep indexes on frequently queried columns
5. **Queue Tuning**: Adjust worker count based on CPU
6. **Connection Pooling**: Reuse database connections

---

## 🆘 Getting Help

1. **Check logs first**
   ```bash
   tail -f logs/xhuman.log
   ```

2. **Check error in test**
   ```bash
   pytest --pdb  # Drop into debugger on failure
   ```

3. **Check documentation**
   - Architecture → 00_PROJECT_INIT_GUIDE.md
   - Database → 12_DATABASE_SCHEMA.md
   - API usage → Respective client files

4. **Debug with Python REPL**
   ```bash
   python -i -c "from src import *; from config import *"
   ```

---

**Ready to code?** Start with reading **03_WORKFLOW_LENGKAP.md** to understand the pipeline, then begin implementing Phase 1!

Happy coding! 🚀
