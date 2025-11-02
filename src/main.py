"""
XHumans Main Entry Point

CLI interface for running the Phase 1-3 pipeline
"""

import asyncio
import sys
from typing import Optional
from loguru import logger

from src.orchestrator import Pipeline
from src.database.connection import init_db, SessionLocal
from src.database.models import TargetKeyword, SerpData
from src.config.settings import settings


def setup_logging():
    """Configure logging"""
    logger.remove()
    logger.add(
        sys.stdout,
        format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan> - <level>{message}</level>",
        level=settings.LOG_LEVEL
    )
    logger.add(
        "logs/xhumans.log",
        rotation="10 MB",
        retention="7 days",
        level="DEBUG",
        format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function} - {message}"
    )


async def run_pipeline(seed: str, max_keywords: int = 50):
    """
    Run Phase 1-3 pipeline for a seed

    Args:
        seed: Seed keyword or topic
        max_keywords: Max keywords to process for SERP scraping
    """
    logger.info(f"Starting pipeline for: {seed}")

    pipeline = Pipeline()
    results = await pipeline.run(seed=seed, max_keywords=max_keywords)

    print("\n" + "="*60)
    print("📊 PIPELINE RESULTS")
    print("="*60)
    print(f"Seed: {results['seed']}")
    print(f"Phase 1 - Keywords Discovered: {results['phase1_discovered']}")
    print(f"Phase 2 - Unique Keywords: {results['phase2_deduplicated']}")
    print(f"Phase 3 - SERPs Scraped: {results['phase3_scraped']}")

    if results['errors']:
        print(f"\n⚠️  Errors: {len(results['errors'])}")
        for i, error in enumerate(results['errors'][:5], 1):
            print(f"  {i}. {error}")
        if len(results['errors']) > 5:
            print(f"  ... and {len(results['errors']) - 5} more errors")

    print("="*60 + "\n")


async def scrape_pending(limit: int = 10):
    """
    Scrape SERP for pending keywords in database

    Args:
        limit: Max keywords to process
    """
    logger.info(f"Processing pending keywords (limit: {limit})")

    pipeline = Pipeline()
    results = await pipeline.scrape_pending_keywords(limit=limit)

    print("\n" + "="*60)
    print("📊 SCRAPING RESULTS")
    print("="*60)
    print(f"Processed: {results['processed']}")
    print(f"Succeeded: {results['succeeded']}")
    print(f"Failed: {results['failed']}")

    if results['errors']:
        print(f"\n⚠️  Errors:")
        for error in results['errors'][:5]:
            print(f"  - {error}")

    print("="*60 + "\n")


def show_stats():
    """Show database statistics"""
    db = SessionLocal()

    try:
        total_keywords = db.query(TargetKeyword).count()
        pending = db.query(TargetKeyword).filter_by(status="pending").count()
        processing = db.query(TargetKeyword).filter_by(status="processing").count()
        completed = db.query(TargetKeyword).filter_by(status="completed").count()
        failed = db.query(TargetKeyword).filter_by(status="failed").count()

        total_serps = db.query(SerpData).count()

        print("\n" + "="*60)
        print("📊 DATABASE STATISTICS")
        print("="*60)
        print(f"Total Keywords: {total_keywords}")
        print(f"  - Pending: {pending}")
        print(f"  - Processing: {processing}")
        print(f"  - Completed: {completed}")
        print(f"  - Failed: {failed}")
        print(f"\nTotal SERP Data: {total_serps}")
        print("="*60 + "\n")

        # Top 10 keywords by opportunity score
        top_keywords = (
            db.query(TargetKeyword)
            .order_by(TargetKeyword.opportunity_score.desc())
            .limit(10)
            .all()
        )

        if top_keywords:
            print("🏆 Top 10 Keywords by Opportunity Score:")
            for i, kw in enumerate(top_keywords, 1):
                print(f"  {i}. {kw.keyword} (Score: {kw.opportunity_score:.2f}, Status: {kw.status})")
            print()

    finally:
        db.close()


def show_help():
    """Show help message"""
    help_text = """
╔═══════════════════════════════════════════════════════════════╗
║                    XHumans CLI - Phase 1-3                    ║
╚═══════════════════════════════════════════════════════════════╝

USAGE:
    python -m src.main <command> [options]

COMMANDS:
    init
        Initialize database (create tables)
        Example: python -m src.main init

    run <seed> [--max=N]
        Run complete Phase 1-3 pipeline for a seed
        Example: python -m src.main run "python tutorial"
        Example: python -m src.main run "machine learning" --max=20

    scrape [--limit=N]
        Scrape SERP for pending keywords in database
        Example: python -m src.main scrape
        Example: python -m src.main scrape --limit=20

    stats
        Show database statistics
        Example: python -m src.main stats

    help
        Show this help message

EXAMPLES:
    # 1. Initialize database
    python -m src.main init

    # 2. Run pipeline for a seed
    python -m src.main run "web development"

    # 3. Run pipeline with custom limit
    python -m src.main run "python programming" --max=30

    # 4. Process pending keywords
    python -m src.main scrape --limit=10

    # 5. View statistics
    python -m src.main stats

NOTES:
    - Phase 1: Discovers keywords from SERP signals (free)
    - Phase 2: Deduplicates and scores keywords
    - Phase 3: Scrapes SERP data with proxy rotation
    - All data is saved to database
    - Use 'stats' command to monitor progress

For more information, see: docs/09_COMPLETE_FLOW_GUIDE.md
"""
    print(help_text)


async def main():
    """Main CLI entry point"""
    setup_logging()

    if len(sys.argv) < 2:
        show_help()
        return

    command = sys.argv[1].lower()

    try:
        if command == "init":
            logger.info("Initializing database...")
            init_db()
            logger.info("✅ Database initialized successfully")

        elif command == "run":
            if len(sys.argv) < 3:
                print("❌ Error: Missing seed parameter")
                print("Usage: python -m src.main run <seed> [--max=N]")
                return

            seed = sys.argv[2]
            max_keywords = 50

            # Parse --max flag
            for arg in sys.argv[3:]:
                if arg.startswith("--max="):
                    max_keywords = int(arg.split("=")[1])

            await run_pipeline(seed=seed, max_keywords=max_keywords)

        elif command == "scrape":
            limit = 10

            # Parse --limit flag
            for arg in sys.argv[2:]:
                if arg.startswith("--limit="):
                    limit = int(arg.split("=")[1])

            await scrape_pending(limit=limit)

        elif command == "stats":
            show_stats()

        elif command == "help":
            show_help()

        else:
            print(f"❌ Unknown command: {command}")
            print("Run 'python -m src.main help' for usage information")

    except KeyboardInterrupt:
        logger.warning("\n⚠️  Interrupted by user")
        sys.exit(1)

    except Exception as e:
        logger.error(f"❌ Error: {e}")
        import traceback
        logger.debug(traceback.format_exc())
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())
