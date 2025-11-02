"""
Phase 1-3 Pipeline Orchestrator

Manages the complete workflow:
1. Keyword Discovery (Phase 1)
2. Deduplication & Scoring (Phase 2)
3. SERP Scraping (Phase 3)
"""

import asyncio
from typing import List, Dict, Optional
from loguru import logger
from sqlalchemy.orm import Session

from src.phase1_keywords.discovery import KeywordDiscovery
from src.phase2_dedup.deduplicator import Deduplicator
from src.phase3_serp.scraper import SerpScraper
from src.database.models import TargetKeyword, SerpData
from src.database.connection import SessionLocal
from src.config.settings import settings


class Pipeline:
    """
    Complete Phase 1-3 Pipeline

    Usage:
        pipeline = Pipeline()
        await pipeline.run(seed="python tutorial")
    """

    def __init__(self):
        self.keyword_discovery = KeywordDiscovery(
            throttle_ms=settings.SERP_THROTTLE_MS,
            search_engine=settings.SEARCH_ENGINE
        )
        self.deduplicator = Deduplicator()
        self.serp_scraper = SerpScraper()

    async def run(self, seed: str, max_keywords: int = 50) -> Dict:
        """
        Run complete pipeline for a seed keyword/topic

        Args:
            seed: Seed keyword or domain
            max_keywords: Max keywords to process

        Returns:
            Summary stats
        """
        logger.info(f"🚀 Starting pipeline for seed: {seed}")

        stats = {
            "seed": seed,
            "phase1_discovered": 0,
            "phase2_deduplicated": 0,
            "phase3_scraped": 0,
            "errors": []
        }

        # Phase 1: Keyword Discovery
        logger.info("📍 Phase 1: Keyword Discovery")
        try:
            raw_keywords = await self.keyword_discovery.discover(seed)
            stats["phase1_discovered"] = len(raw_keywords)
            logger.info(f"✅ Phase 1 complete: {len(raw_keywords)} keywords discovered")
        except Exception as e:
            logger.error(f"❌ Phase 1 failed: {e}")
            stats["errors"].append(f"Phase 1: {str(e)}")
            return stats

        # Phase 2: Deduplication & Scoring
        logger.info("📍 Phase 2: Deduplication & Scoring")
        try:
            deduplicated = self.deduplicator.deduplicate_and_score(raw_keywords)
            stats["phase2_deduplicated"] = len(deduplicated)
            logger.info(f"✅ Phase 2 complete: {len(deduplicated)} unique keywords")

            # Limit to top N keywords
            top_keywords = deduplicated[:max_keywords]
            logger.info(f"Processing top {len(top_keywords)} keywords")

        except Exception as e:
            logger.error(f"❌ Phase 2 failed: {e}")
            stats["errors"].append(f"Phase 2: {str(e)}")
            return stats

        # Save keywords to database
        logger.info("💾 Saving keywords to database...")
        db = SessionLocal()
        try:
            saved_keywords = []
            for kw_data in top_keywords:
                # Check if keyword already exists
                existing = db.query(TargetKeyword).filter_by(keyword=kw_data["keyword"]).first()

                if existing:
                    # Update existing
                    for key, value in kw_data.items():
                        if hasattr(existing, key):
                            setattr(existing, key, value)
                    existing.status = "pending"
                    saved_keywords.append(existing)
                else:
                    # Create new
                    keyword_obj = TargetKeyword(
                        keyword=kw_data["keyword"],
                        source_provider=kw_data.get("source_provider"),
                        signal_type=kw_data.get("signal_type"),
                        seed=kw_data.get("seed"),
                        seed_type=kw_data.get("seed_type", "topic"),
                        monthly_volume=kw_data.get("monthly_volume", 0),
                        keyword_difficulty=kw_data.get("keyword_difficulty", 50),
                        intent=kw_data.get("intent", "informational"),
                        opportunity_score=kw_data.get("opportunity_score", 0.0),
                        status="pending"
                    )
                    db.add(keyword_obj)
                    saved_keywords.append(keyword_obj)

            db.commit()

            # Refresh objects to get IDs
            for kw in saved_keywords:
                db.refresh(kw)

            logger.info(f"✅ Saved {len(saved_keywords)} keywords to database")

        except Exception as e:
            logger.error(f"❌ Database save failed: {e}")
            db.rollback()
            stats["errors"].append(f"Database: {str(e)}")
            return stats
        finally:
            db.close()

        # Phase 3: SERP Scraping
        logger.info("📍 Phase 3: SERP Scraping")
        scraped_count = 0

        for keyword_obj in saved_keywords:
            try:
                # Update status
                db = SessionLocal()
                kw = db.query(TargetKeyword).filter_by(id=keyword_obj.id).first()
                kw.status = "processing"
                db.commit()
                db.close()

                # Scrape SERP
                logger.info(f"Scraping SERP for: {keyword_obj.keyword}")
                serp_data = await self.serp_scraper.scrape(keyword_obj.keyword)

                # Save SERP data
                db = SessionLocal()
                serp_obj = SerpData(
                    keyword_id=keyword_obj.id,
                    organic_results=serp_data.get("organic_results", []),
                    ai_overview=serp_data.get("ai_overview", ""),
                    paa_questions=serp_data.get("paa_questions", []),
                    featured_snippet=serp_data.get("featured_snippet", {}),
                    related_searches=serp_data.get("related_searches", []),
                    success=True
                )
                db.add(serp_obj)

                # Update keyword status
                kw = db.query(TargetKeyword).filter_by(id=keyword_obj.id).first()
                kw.status = "completed"

                db.commit()
                db.close()

                scraped_count += 1
                logger.info(f"✅ SERP scraped: {keyword_obj.keyword}")

                # Rate limiting
                await asyncio.sleep(2)

            except Exception as e:
                logger.error(f"❌ SERP scraping failed for '{keyword_obj.keyword}': {e}")
                stats["errors"].append(f"SERP ({keyword_obj.keyword}): {str(e)}")

                # Update status to failed
                db = SessionLocal()
                kw = db.query(TargetKeyword).filter_by(id=keyword_obj.id).first()
                if kw:
                    kw.status = "failed"
                    db.commit()
                db.close()

                continue

        stats["phase3_scraped"] = scraped_count
        logger.info(f"✅ Phase 3 complete: {scraped_count} SERPs scraped")

        # Final summary
        logger.info("\n" + "="*60)
        logger.info("🎉 PIPELINE COMPLETE")
        logger.info("="*60)
        logger.info(f"Seed: {seed}")
        logger.info(f"Phase 1 - Keywords Discovered: {stats['phase1_discovered']}")
        logger.info(f"Phase 2 - Unique Keywords: {stats['phase2_deduplicated']}")
        logger.info(f"Phase 3 - SERPs Scraped: {stats['phase3_scraped']}")
        if stats['errors']:
            logger.warning(f"Errors encountered: {len(stats['errors'])}")
        logger.info("="*60 + "\n")

        return stats

    async def scrape_pending_keywords(self, limit: int = 10) -> Dict:
        """
        Scrape SERP data for pending keywords in database

        Args:
            limit: Max keywords to process

        Returns:
            Summary stats
        """
        logger.info(f"🔄 Processing pending keywords (limit: {limit})")

        stats = {
            "processed": 0,
            "succeeded": 0,
            "failed": 0,
            "errors": []
        }

        # Get pending keywords
        db = SessionLocal()
        pending_keywords = (
            db.query(TargetKeyword)
            .filter(TargetKeyword.status == "pending")
            .order_by(TargetKeyword.opportunity_score.desc())
            .limit(limit)
            .all()
        )
        db.close()

        logger.info(f"Found {len(pending_keywords)} pending keywords")

        for keyword_obj in pending_keywords:
            stats["processed"] += 1

            try:
                # Update status
                db = SessionLocal()
                kw = db.query(TargetKeyword).filter_by(id=keyword_obj.id).first()
                kw.status = "processing"
                db.commit()
                db.close()

                # Scrape SERP
                logger.info(f"Scraping: {keyword_obj.keyword}")
                serp_data = await self.serp_scraper.scrape(keyword_obj.keyword)

                # Save SERP data
                db = SessionLocal()
                serp_obj = SerpData(
                    keyword_id=keyword_obj.id,
                    organic_results=serp_data.get("organic_results", []),
                    ai_overview=serp_data.get("ai_overview", ""),
                    paa_questions=serp_data.get("paa_questions", []),
                    featured_snippet=serp_data.get("featured_snippet", {}),
                    related_searches=serp_data.get("related_searches", []),
                    success=True
                )
                db.add(serp_obj)

                # Update keyword status
                kw = db.query(TargetKeyword).filter_by(id=keyword_obj.id).first()
                kw.status = "completed"

                db.commit()
                db.close()

                stats["succeeded"] += 1
                logger.info(f"✅ Success: {keyword_obj.keyword}")

                # Rate limiting
                await asyncio.sleep(2)

            except Exception as e:
                stats["failed"] += 1
                logger.error(f"❌ Failed: {keyword_obj.keyword} - {e}")
                stats["errors"].append(f"{keyword_obj.keyword}: {str(e)}")

                # Update status to failed
                db = SessionLocal()
                kw = db.query(TargetKeyword).filter_by(id=keyword_obj.id).first()
                if kw:
                    kw.status = "failed"
                    db.commit()
                db.close()

                continue

        logger.info(f"\n✅ Processed {stats['processed']} keywords: {stats['succeeded']} succeeded, {stats['failed']} failed")

        return stats


async def main():
    """Example usage"""
    pipeline = Pipeline()

    # Run pipeline for a seed
    seed = "python tutorial"
    results = await pipeline.run(seed=seed, max_keywords=10)

    print("\n📊 Results:")
    print(f"Discovered: {results['phase1_discovered']}")
    print(f"Deduplicated: {results['phase2_deduplicated']}")
    print(f"Scraped: {results['phase3_scraped']}")

    if results['errors']:
        print(f"\n⚠️ Errors: {len(results['errors'])}")
        for error in results['errors'][:5]:
            print(f"  - {error}")


if __name__ == "__main__":
    asyncio.run(main())
