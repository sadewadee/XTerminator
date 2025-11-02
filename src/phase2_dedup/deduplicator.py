"""
Phase 2: Deduplication & Opportunity Scoring

Removes duplicates and scores keywords by opportunity
"""

import pandas as pd
from typing import List, Dict
from loguru import logger


class Deduplicator:
    """Remove duplicate keywords and score opportunities"""

    INTENT_WEIGHTS = {
        "commercial": 1.5,
        "transactional": 1.4,
        "informational": 1.0,
        "navigational": 0.8,
    }

    def deduplicate_and_score(self, keywords: List[Dict]) -> List[Dict]:
        """
        Deduplicate and score keywords

        Args:
            keywords: Raw keyword list

        Returns:
            Deduplicated and scored keywords
        """
        if not keywords:
            return []

        logger.info(f"Deduplicating {len(keywords)} keywords...")

        # Convert to DataFrame
        df = pd.DataFrame(keywords)

        # Remove exact duplicates
        df = df.drop_duplicates(subset=["keyword"])

        # Calculate opportunity score
        df["opportunity_score"] = df.apply(self._calculate_score, axis=1)

        # Sort by opportunity
        df = df.sort_values("opportunity_score", ascending=False)

        logger.info(f"After deduplication: {len(df)} keywords")

        return df.to_dict("records")

    def _calculate_score(self, row: pd.Series) -> float:
        """
        Calculate opportunity score

        Formula: (Volume / (Difficulty + 1)) × Intent_Weight
        """
        volume = row.get("monthly_volume", 0)
        difficulty = row.get("keyword_difficulty", 50)
        intent = row.get("intent", "informational")

        weight = self.INTENT_WEIGHTS.get(intent, 1.0)
        score = (volume / (difficulty + 1)) * weight

        return round(score, 2)
