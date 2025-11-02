# XHumans - Quick Start Guide

Get started with Phase 1-3 in 5 minutes!

---

## ⚡ Quick Setup (5 minutes)

### 1. Install Dependencies
```bash
cd "XTerminator"
pip install -r requirements.txt
```

### 2. Configure Environment
```bash
# Copy the example env file
cp .env.example .env

# Edit .env (optional - works with defaults)
nano .env
```

**Minimal Configuration** (works out of the box):
```env
ENV=development
DEBUG=True
DATABASE_URL=sqlite:///xhumans.db
PROXY_ENABLED=False  # Disable proxies for testing
```

### 3. Initialize Database
```bash
PYTHONPATH=. python3 scripts/init_db.py
```

You should see:
```
✅ Database initialized successfully
```

---

## 🚀 Run Your First Pipeline

### Option 1: Using CLI (Recommended)
```bash
# Run complete pipeline for a seed keyword
PYTHONPATH=. python3 -m src.main run "python tutorial" --max=10
```

**What happens**:
1. **Phase 1**: Discovers 50-100+ keywords from SERP signals
2. **Phase 2**: Deduplicates and scores by opportunity
3. **Saves to DB**: Top 10 keywords saved
4. **Phase 3**: Scrapes SERP data for each keyword

**Expected output**:
```
============================================================
📊 PIPELINE RESULTS
============================================================
Seed: python tutorial
Phase 1 - Keywords Discovered: 87
Phase 2 - Unique Keywords: 82
Phase 3 - SERPs Scraped: 10
============================================================
```

### Option 2: Using Python Script
Create `my_test.py`:
```python
import asyncio
import sys
sys.path.insert(0, '.')

from src.orchestrator import Pipeline

async def main():
    pipeline = Pipeline()
    results = await pipeline.run(seed="web development", max_keywords=5)
    print(f"✅ Discovered: {results['phase1_discovered']}")
    print(f"✅ Scraped: {results['phase3_scraped']}")

asyncio.run(main())
```

Run it:
```bash
PYTHONPATH=. python3 my_test.py
```

---

## 📊 View Results

### Check Statistics
```bash
PYTHONPATH=. python3 -m src.main stats
```

Output:
```
============================================================
📊 DATABASE STATISTICS
============================================================
Total Keywords: 82
  - Pending: 72
  - Processing: 0
  - Completed: 10
  - Failed: 0

Total SERP Data: 10
============================================================

🏆 Top 10 Keywords by Opportunity Score:
  1. python tutorial for beginners (Score: 245.32, Status: completed)
  2. learn python programming (Score: 198.45, Status: completed)
  ...
```

### Query Database Directly
```bash
# View keywords
sqlite3 xhumans.db "SELECT keyword, status, opportunity_score FROM target_keywords ORDER BY opportunity_score DESC LIMIT 10;"

# View SERP data
sqlite3 xhumans.db "SELECT k.keyword, COUNT(s.id) as serp_count FROM target_keywords k LEFT JOIN serp_data s ON k.id = s.keyword_id GROUP BY k.keyword;"
```

---

## 📖 Common Commands

### Initialize
```bash
# Create database tables
PYTHONPATH=. python3 -m src.main init
```

### Discover Keywords
```bash
# Basic - process top 10
PYTHONPATH=. python3 -m src.main run "machine learning"

# Process more keywords
PYTHONPATH=. python3 -m src.main run "data science" --max=20

# Multiple seeds (run separately)
PYTHONPATH=. python3 -m src.main run "python"
PYTHONPATH=. python3 -m src.main run "javascript"
PYTHONPATH=. python3 -m src.main run "rust programming"
```

### Scrape Pending Keywords
```bash
# Scrape top 10 pending keywords
PYTHONPATH=. python3 -m src.main scrape

# Scrape more
PYTHONPATH=. python3 -m src.main scrape --limit=20
```

### View Stats
```bash
PYTHONPATH=. python3 -m src.main stats
```

### Get Help
```bash
PYTHONPATH=. python3 -m src.main help
```

---

## 🎯 Example Workflows

### Workflow 1: Discover & Scrape for Blog Topics
```bash
# Step 1: Discover keywords for your niche
PYTHONPATH=. python3 -m src.main run "web development" --max=15

# Step 2: View what was found
PYTHONPATH=. python3 -m src.main stats

# Step 3: Scrape more pending keywords if needed
PYTHONPATH=. python3 -m src.main scrape --limit=10
```

### Workflow 2: Batch Keyword Discovery
```bash
# Create a script: batch_discovery.sh
#!/bin/bash

seeds=(
  "python tutorial"
  "javascript guide"
  "react hooks"
  "vue composition api"
  "node.js express"
)

for seed in "${seeds[@]}"; do
  echo "Processing: $seed"
  PYTHONPATH=. python3 -m src.main run "$seed" --max=5
  sleep 5
done
```

Run it:
```bash
chmod +x batch_discovery.sh
./batch_discovery.sh
```

### Workflow 3: Export Keywords for Content Planning
```bash
# Export to CSV
sqlite3 -header -csv xhumans.db "SELECT keyword, opportunity_score, status, source_provider FROM target_keywords ORDER BY opportunity_score DESC;" > keywords.csv

# View in terminal
column -s, -t < keywords.csv | less
```

---

## 🔧 Configuration Options

### Disable Proxies (Recommended for Testing)
```env
PROXY_ENABLED=False
```

### Adjust Rate Limiting
```env
SERP_THROTTLE_MS=500  # Wait 500ms between requests
```

### Change Database
```env
# SQLite (default)
DATABASE_URL=sqlite:///xhumans.db

# PostgreSQL (production)
DATABASE_URL=postgresql://user:pass@localhost:5432/xhumans
```

### Enable Debug Logging
```env
DEBUG=True
LOG_LEVEL=DEBUG
```

---

## 🐛 Troubleshooting

### Issue: ModuleNotFoundError
**Solution**: Always use `PYTHONPATH=.`
```bash
PYTHONPATH=. python3 -m src.main run "keyword"
```

### Issue: Database locked
**Solution**: Close other connections
```bash
# Find processes
lsof xhumans.db

# Kill them
kill <PID>
```

### Issue: No keywords discovered
**Reason**: Phase 1 autosuggest might be empty
**Solution**: This is normal - Google sometimes returns no suggestions for certain queries. Try different seeds.

### Issue: SERP scraping fails
**Reason**: Google rate limiting or proxy issues
**Solution**:
1. Disable proxies: `PROXY_ENABLED=False`
2. Increase throttle: `SERP_THROTTLE_MS=1000`
3. Run in smaller batches

### Issue: Slow performance
**Solution**:
1. Reduce `--max` limit: `--max=5`
2. Increase `SERP_THROTTLE_MS` if getting blocked
3. Enable proxies if you have Bright Data account

---

## 📚 Next Steps

### After Phase 1-3 Works
1. Add your API keys to `.env` for Phases 4-9
2. Implement Phases 4-9 (tone, clustering, content, images, schema, WordPress)
3. Set up queue orchestration for background processing
4. Deploy to production server

### Learn More
- [Complete Flow Guide](docs/09_COMPLETE_FLOW_GUIDE.md)
- [Implementation Roadmap](docs/18_IMPLEMENTATION_ROADMAP.md)
- [Database Schema](docs/12_DATABASE_SCHEMA.md)
- [Phase 1-3 Implementation](PHASE_1_3_IMPLEMENTATION.md)

---

## 💡 Tips

1. **Start Small**: Use `--max=5` for testing
2. **Check Logs**: `tail -f logs/xhumans.log`
3. **Use Stats**: Run `stats` command frequently
4. **Test Seeds**: Try different seed keywords to see variety
5. **Export Data**: Use SQLite queries to analyze results
6. **Batch Processing**: Process multiple seeds sequentially
7. **Monitor Database**: Watch database size with `ls -lh xhumans.db`

---

## 🎉 Success!

You should now have:
- ✅ Working Phase 1-3 pipeline
- ✅ Keywords in database
- ✅ SERP data collected
- ✅ Ready for content generation (Phase 6)

**Next**: Add your Gemini API key and implement content generation!

---

**Need Help?** Check the logs: `tail -f logs/xhumans.log`
**Have Issues?** See [PHASE_1_3_IMPLEMENTATION.md](PHASE_1_3_IMPLEMENTATION.md)
