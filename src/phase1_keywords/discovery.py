"""
Phase 1: SERP-Based Keyword Discovery

Discovers keywords using SERP signals (autosuggest, related, PAA, top terms)
No external APIs - 100% free!
"""

import asyncio
from typing import List, Dict, Optional
from loguru import logger
from scrapling import Fetcher


class KeywordDiscovery:
    """
    SERP-based keyword discovery

    Methods:
    - Autosuggest expansion (a-z)
    - Related searches scraping
    - People Also Ask (PAA) extraction
    - Top-N page term extraction
    """

    def __init__(self, throttle_ms: int = 500, search_engine: str = "google"):
        self.throttle_ms = throttle_ms
        self.search_engine = search_engine
        self.fetcher = Fetcher()

    async def discover(self, seed: str) -> List[Dict]:
        """
        Discover keywords from a seed (domain or topic)

        Args:
            seed: Domain name or topic

        Returns:
            List of keyword dictionaries with metadata
        """
        logger.info(f"Starting keyword discovery for: {seed}")

        all_keywords = []

        # 1. Autosuggest expansion
        autosuggest = await self._get_autosuggest(seed)
        all_keywords.extend(autosuggest)

        # 2. Related searches
        related = await self._get_related_searches(seed)
        all_keywords.extend(related)

        # 3. PAA questions
        paa = await self._get_paa_questions(seed)
        all_keywords.extend(paa)

        # 4. Top terms from ranking pages
        top_terms = await self._get_top_terms(seed)
        all_keywords.extend(top_terms)

        logger.info(f"Discovered {len(all_keywords)} keywords for: {seed}")
        return all_keywords

    async def _get_autosuggest(self, seed: str) -> List[Dict]:
        """Get autosuggest keywords (a-z expansion)"""
        keywords = []

        for letter in 'abcdefghijklmnopqrstuvwxyz':
            query = f"{seed} {letter}"

            try:
                # Scrape Google autosuggest
                page = await asyncio.to_thread(
                    self.fetcher.get,
                    f"https://www.google.com/complete/search?q={query}&client=gws-wiz"
                )

                # Parse suggestions (simplified)
                suggestions = self._parse_autosuggest(page.text)

                for suggestion in suggestions:
                    keywords.append({
                        "keyword": suggestion,
                        "source_provider": "serp_autosuggest",
                        "signal_type": "suggestion",
                        "seed": seed,
                        "seed_type": "topic"
                    })

                await asyncio.sleep(self.throttle_ms / 1000)

            except Exception as e:
                logger.warning(f"Autosuggest failed for '{query}': {e}")
                continue

        return keywords

    async def _get_related_searches(self, seed: str) -> List[Dict]:
        """Get related searches from SERP footer"""
        keywords = []

        try:
            page = await asyncio.to_thread(
                self.fetcher.get,
                f"https://www.google.com/search?q={seed}"
            )

            # Extract related searches (simplified)
            # Scrapling response uses .content for HTML string
            html_content = page.content if hasattr(page, 'content') else str(page)
            related = self._parse_related_searches(html_content)

            for term in related:
                keywords.append({
                    "keyword": term,
                    "source_provider": "serp_related",
                    "signal_type": "related",
                    "seed": seed,
                    "seed_type": "topic"
                })

        except Exception as e:
            logger.warning(f"Related searches failed: {e}")

        return keywords

    async def _get_paa_questions(self, seed: str) -> List[Dict]:
        """Get People Also Ask questions"""
        keywords = []

        try:
            page = await asyncio.to_thread(
                self.fetcher.get,
                f"https://www.google.com/search?q={seed}"
            )

            # Extract PAA questions (simplified)
            # Scrapling response uses .content for HTML string
            html_content = page.content if hasattr(page, 'content') else str(page)
            questions = self._parse_paa(html_content)

            for question in questions:
                keywords.append({
                    "keyword": question,
                    "source_provider": "serp_paa",
                    "signal_type": "question",
                    "seed": seed,
                    "seed_type": "topic"
                })

        except Exception as e:
            logger.warning(f"PAA extraction failed: {e}")

        return keywords

    async def _get_top_terms(self, seed: str, top_n: int = 10) -> List[Dict]:
        """Extract frequent terms from top ranking pages"""
        keywords = []

        try:
            page = await asyncio.to_thread(
                self.fetcher.get,
                f"https://www.google.com/search?q={seed}"
            )

            # Extract top terms from titles/H1/H2 (simplified)
            # Scrapling response uses .content for HTML string
            html_content = page.content if hasattr(page, 'content') else str(page)
            terms = self._extract_top_terms(html_content)

            for term in terms[:top_n]:
                keywords.append({
                    "keyword": term,
                    "source_provider": "top_terms",
                    "signal_type": "term",
                    "seed": seed,
                    "seed_type": "topic"
                })

        except Exception as e:
            logger.warning(f"Top terms extraction failed: {e}")

        return keywords

    def _parse_autosuggest(self, html: str) -> List[str]:
        """
        Parse autosuggest JSON response from Google

        Google returns suggestions in JSON format from complete/search endpoint
        """
        import json
        import re

        suggestions = []

        try:
            # Google's autosuggest returns JavaScript array format
            # Example: window.google.ac.h(["query",["suggestion1","suggestion2"]])

            # Try to extract JSON array
            json_match = re.search(r'\[.*?\]', html)
            if json_match:
                data = json.loads(json_match.group(0))
                # Format: [query, [suggestions...], ...]
                if len(data) > 1 and isinstance(data[1], list):
                    suggestions = [s for s in data[1] if isinstance(s, str)]
        except Exception as e:
            logger.debug(f"Autosuggest parsing failed: {e}")

        return suggestions[:10]  # Limit to top 10

    def _parse_related_searches(self, html: str) -> List[str]:
        """
        Parse related searches from SERP footer

        Google shows related searches at bottom of page
        """
        from bs4 import BeautifulSoup

        related = []

        try:
            soup = BeautifulSoup(html, 'html.parser')

            # Related searches are in <a> tags with specific class
            # Try multiple selectors
            selectors = [
                'div.related-question-pair a',
                'div.s75CSd a',  # Google's dynamic class
                'a.k8XOCe',  # Another common class
                'div#brs a',  # Related searches div
            ]

            for selector in selectors:
                elements = soup.select(selector)
                for elem in elements:
                    text = elem.get_text(strip=True)
                    if text and len(text) > 3 and text not in related:
                        related.append(text)

            # Fallback: Look for "People also search for" or "Related searches"
            if not related:
                for div in soup.find_all('div', class_=True):
                    if any(cls for cls in div.get('class', []) if 'related' in cls.lower()):
                        links = div.find_all('a')
                        for link in links:
                            text = link.get_text(strip=True)
                            if text and len(text) > 3 and text not in related:
                                related.append(text)

        except Exception as e:
            logger.debug(f"Related searches parsing failed: {e}")

        return related[:8]  # Limit to top 8

    def _parse_paa(self, html: str) -> List[str]:
        """
        Parse People Also Ask (PAA) questions

        PAA questions are in expandable divs with specific structure
        """
        from bs4 import BeautifulSoup

        questions = []

        try:
            soup = BeautifulSoup(html, 'html.parser')

            # PAA questions are usually in divs with role="button" or specific classes
            selectors = [
                'div[jsname] div[role="button"]',  # Common PAA selector
                'div.related-question-pair span',
                'div.cbphWd span',  # Another PAA class
                'div[data-sgrd] div[role="button"]',
            ]

            for selector in selectors:
                elements = soup.select(selector)
                for elem in elements:
                    text = elem.get_text(strip=True)
                    # PAA questions usually end with ?
                    if text and '?' in text and text not in questions:
                        text = text.strip()
                        if 10 < len(text) < 200:
                            questions.append(text)

            # Fallback: Find question marks in structured divs
            if not questions:
                for div in soup.find_all('div'):
                    text = div.get_text(strip=True)
                    if text.endswith('?') and 10 < len(text) < 200:
                        if text not in questions:
                            questions.append(text)

        except Exception as e:
            logger.debug(f"PAA parsing failed: {e}")

        return questions[:8]  # Limit to top 8

    def _extract_top_terms(self, html: str) -> List[str]:
        """
        Extract top terms from page titles and headings using frequency analysis

        Uses TF-IDF-like approach to find important terms
        """
        from bs4 import BeautifulSoup
        from collections import Counter
        import re

        terms = []

        try:
            soup = BeautifulSoup(html, 'html.parser')

            # Extract text from organic result titles and snippets
            text_parts = []

            # Get titles (h3 tags in search results)
            for h3 in soup.find_all('h3'):
                text_parts.append(h3.get_text(strip=True))

            # Get snippets/descriptions
            snippet_selectors = [
                'div.VwiC3b',  # Common snippet class
                'div.s',
                'span.aCOpRe',
                'div.BNeawe',
            ]

            for selector in snippet_selectors:
                for elem in soup.select(selector):
                    text_parts.append(elem.get_text(strip=True))

            # Combine all text
            full_text = ' '.join(text_parts).lower()

            # Tokenize and count
            words = re.findall(r'\b[a-z]{3,}\b', full_text)  # Words 3+ chars

            # Remove common stop words
            stop_words = {
                'the', 'and', 'for', 'are', 'but', 'not', 'you', 'all',
                'can', 'her', 'was', 'one', 'our', 'out', 'day', 'get',
                'has', 'him', 'his', 'how', 'its', 'may', 'new', 'now',
                'old', 'see', 'two', 'who', 'why', 'way', 'use', 'with',
                'this', 'that', 'from', 'they', 'have', 'been', 'more',
                'will', 'than', 'what', 'when', 'your', 'which', 'their',
            }

            # Count word frequencies
            word_counts = Counter(w for w in words if w not in stop_words)

            # Get top terms by frequency
            for word, count in word_counts.most_common(20):
                if len(word) > 3 and count > 1:  # Appear more than once
                    terms.append(word)

            # Also extract common bigrams (2-word phrases)
            bigrams = []
            for i in range(len(words) - 1):
                if words[i] not in stop_words and words[i+1] not in stop_words:
                    bigram = f"{words[i]} {words[i+1]}"
                    if len(bigram) > 6:
                        bigrams.append(bigram)

            bigram_counts = Counter(bigrams)
            for bigram, count in bigram_counts.most_common(10):
                if count > 1:
                    terms.append(bigram)

        except Exception as e:
            logger.debug(f"Top terms extraction failed: {e}")

        return terms[:15]  # Return top 15 terms
