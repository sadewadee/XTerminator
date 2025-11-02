"""
Quick test script for Phase 1-3 pipeline
Tests with minimal keywords to verify functionality
"""

import asyncio
import sys
sys.path.insert(0, '/Users/sadewadee/Downloads/Plugin Pro/XTerminator')

from src.orchestrator import Pipeline
from src.database.connection import SessionLocal
from src.database.models import TargetKeyword, SerpData


async def test_phase1():
    """Test Phase 1: Keyword Discovery"""
    print("\n" + "="*60)
    print("Testing Phase 1: Keyword Discovery")
    print("="*60)

    from src.phase1_keywords.discovery import KeywordDiscovery

    discovery = KeywordDiscovery(throttle_ms=200)

    # Test with simple seed
    seed = "python"
    print(f"\nDiscovering keywords for: {seed}")

    try:
        keywords = await discovery.discover(seed)
        print(f"✅ Discovered {len(keywords)} keywords")

        # Show sample
        print("\nSample keywords:")
        for i, kw in enumerate(keywords[:5], 1):
            print(f"  {i}. {kw['keyword']} ({kw['source_provider']})")

        return True

    except Exception as e:
        print(f"❌ Phase 1 failed: {e}")
        import traceback
        traceback.print_exc()
        return False


async def test_phase2():
    """Test Phase 2: Deduplication"""
    print("\n" + "="*60)
    print("Testing Phase 2: Deduplication & Scoring")
    print("="*60)

    from src.phase2_dedup.deduplicator import Deduplicator

    dedup = Deduplicator()

    # Create sample keywords with duplicates
    keywords = [
        {"keyword": "python tutorial", "monthly_volume": 10000, "keyword_difficulty": 30, "intent": "informational"},
        {"keyword": "python tutorial", "monthly_volume": 10000, "keyword_difficulty": 30, "intent": "informational"},  # duplicate
        {"keyword": "learn python", "monthly_volume": 8000, "keyword_difficulty": 25, "intent": "informational"},
        {"keyword": "python guide", "monthly_volume": 5000, "keyword_difficulty": 20, "intent": "informational"},
    ]

    try:
        result = dedup.deduplicate_and_score(keywords)
        print(f"✅ Deduplicated: {len(keywords)} -> {len(result)} keywords")

        print("\nScored keywords:")
        for i, kw in enumerate(result, 1):
            print(f"  {i}. {kw['keyword']} (Score: {kw['opportunity_score']:.2f})")

        return True

    except Exception as e:
        print(f"❌ Phase 2 failed: {e}")
        import traceback
        traceback.print_exc()
        return False


async def test_phase3():
    """Test Phase 3: SERP Scraping"""
    print("\n" + "="*60)
    print("Testing Phase 3: SERP Scraping")
    print("="*60)

    from src.phase3_serp.scraper import SerpScraper

    scraper = SerpScraper()

    keyword = "python"
    print(f"\nScraping SERP for: {keyword}")

    try:
        serp_data = await scraper.scrape(keyword)

        print(f"✅ SERP scraped successfully")
        print(f"  - Organic results: {len(serp_data.get('organic_results', []))}")
        print(f"  - AI overview: {len(serp_data.get('ai_overview', ''))} chars")
        print(f"  - PAA questions: {len(serp_data.get('paa_questions', []))}")
        print(f"  - Featured snippet: {'Yes' if serp_data.get('featured_snippet') else 'No'}")
        print(f"  - Related searches: {len(serp_data.get('related_searches', []))}")

        # Show sample organic result
        if serp_data.get('organic_results'):
            print("\nSample organic result:")
            result = serp_data['organic_results'][0]
            print(f"  Position: {result.get('position')}")
            print(f"  Title: {result.get('title', '')[:60]}...")
            print(f"  Domain: {result.get('domain')}")

        return True

    except Exception as e:
        print(f"❌ Phase 3 failed: {e}")
        import traceback
        traceback.print_exc()
        return False


async def test_full_pipeline():
    """Test complete pipeline with minimal keywords"""
    print("\n" + "="*60)
    print("Testing Complete Pipeline (End-to-End)")
    print("="*60)

    pipeline = Pipeline()

    seed = "python"
    max_keywords = 3  # Only process 3 keywords for quick test

    print(f"\nRunning pipeline for: {seed} (max {max_keywords} keywords)")

    try:
        results = await pipeline.run(seed=seed, max_keywords=max_keywords)

        print("\n✅ Pipeline completed successfully!")
        print(f"  - Phase 1 discovered: {results['phase1_discovered']}")
        print(f"  - Phase 2 deduplicated: {results['phase2_deduplicated']}")
        print(f"  - Phase 3 scraped: {results['phase3_scraped']}")

        if results['errors']:
            print(f"\n⚠️  Errors: {len(results['errors'])}")
            for error in results['errors'][:3]:
                print(f"  - {error}")

        # Check database
        db = SessionLocal()
        total_keywords = db.query(TargetKeyword).count()
        total_serps = db.query(SerpData).count()
        db.close()

        print(f"\nDatabase:")
        print(f"  - Keywords: {total_keywords}")
        print(f"  - SERP data: {total_serps}")

        return True

    except Exception as e:
        print(f"❌ Pipeline failed: {e}")
        import traceback
        traceback.print_exc()
        return False


async def main():
    """Run all tests"""
    print("\n╔═══════════════════════════════════════════════════════════════╗")
    print("║          XHumans Phase 1-3 Integration Tests                 ║")
    print("╚═══════════════════════════════════════════════════════════════╝")

    results = {}

    # Test individual phases
    print("\n🧪 Testing Individual Phases...")
    results['phase1'] = await test_phase1()
    await asyncio.sleep(1)

    results['phase2'] = await test_phase2()
    await asyncio.sleep(1)

    results['phase3'] = await test_phase3()
    await asyncio.sleep(2)

    # Test full pipeline
    print("\n🧪 Testing Full Pipeline...")
    results['pipeline'] = await test_full_pipeline()

    # Summary
    print("\n" + "="*60)
    print("📊 TEST SUMMARY")
    print("="*60)
    print(f"Phase 1 (Discovery): {'✅ PASS' if results['phase1'] else '❌ FAIL'}")
    print(f"Phase 2 (Deduplication): {'✅ PASS' if results['phase2'] else '❌ FAIL'}")
    print(f"Phase 3 (SERP Scraping): {'✅ PASS' if results['phase3'] else '❌ FAIL'}")
    print(f"Full Pipeline: {'✅ PASS' if results['pipeline'] else '❌ FAIL'}")

    all_passed = all(results.values())
    print("\n" + "="*60)
    if all_passed:
        print("🎉 ALL TESTS PASSED!")
    else:
        print("⚠️  SOME TESTS FAILED")
    print("="*60 + "\n")

    return all_passed


if __name__ == "__main__":
    success = asyncio.run(main())
    sys.exit(0 if success else 1)
