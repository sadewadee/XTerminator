"""
Phase 3: SERP Scraping with Proxy Rotation

Scrapes SERP data using Scrapling + Camoufox
"""

import asyncio
from typing import Dict, Optional
from loguru import logger
from scrapling import Fetcher
from src.core.proxy_manager import ProxyManager


class SerpScraper:
    """SERP data scraper with proxy support"""

    def __init__(self):
        self.proxy_manager = ProxyManager()
        self.fetcher = Fetcher()

    async def scrape(self, keyword: str) -> Dict:
        """
        Scrape SERP data for keyword

        Returns:
            {
                "keyword": "...",
                "organic_results": [...],
                "ai_overview": "...",
                "paa_questions": [...],
                "featured_snippet": {...},
                "related_searches": [...]
            }
        """
        logger.info(f"Scraping SERP for: {keyword}")

        proxy = await self.proxy_manager.get_proxy()

        try:
            # Scrape SERP with proxy (proxy can be None for no proxy)
            if proxy:
                page = await asyncio.to_thread(
                    self.fetcher.get,
                    f"https://www.google.com/search?q={keyword}",
                    proxy=proxy
                )
            else:
                page = await asyncio.to_thread(
                    self.fetcher.get,
                    f"https://www.google.com/search?q={keyword}"
                )

            # Extract SERP components
            # Scrapling response uses .content for HTML string
            html_content = page.content if hasattr(page, 'content') else str(page)

            serp_data = {
                "keyword": keyword,
                "organic_results": self._extract_organic(html_content),
                "ai_overview": self._extract_ai_overview(html_content),
                "paa_questions": self._extract_paa(html_content),
                "featured_snippet": self._extract_featured_snippet(html_content),
                "related_searches": self._extract_related(html_content),
            }

            logger.info(f"Successfully scraped SERP for: {keyword}")
            return serp_data

        except Exception as e:
            logger.error(f"SERP scraping failed for '{keyword}': {e}")
            if proxy:
                self.proxy_manager.mark_proxy_failed(proxy)
            raise

    def _extract_organic(self, html: str) -> list:
        """
        Extract organic search results (top 10)

        Returns list of dicts with title, url, snippet, domain, position
        """
        from bs4 import BeautifulSoup

        results = []

        try:
            soup = BeautifulSoup(html, 'html.parser')

            # Find all organic result containers
            # Google uses various div classes for results
            result_selectors = [
                'div.g',  # Classic selector
                'div[data-sokoban-container]',  # Modern selector
                'div.Gx5Zad',  # Alternative class
            ]

            result_divs = []
            for selector in result_selectors:
                result_divs = soup.select(selector)
                if result_divs:
                    break

            for position, result_div in enumerate(result_divs[:10], 1):
                try:
                    # Extract title
                    title_elem = result_div.select_one('h3')
                    title = title_elem.get_text(strip=True) if title_elem else ""

                    # Extract URL
                    link_elem = result_div.select_one('a')
                    url = link_elem.get('href', '') if link_elem else ""

                    # Clean URL (remove Google redirect)
                    if url.startswith('/url?q='):
                        url = url.split('/url?q=')[1].split('&')[0]

                    # Extract snippet/description
                    snippet_selectors = [
                        'div.VwiC3b',  # Common snippet class
                        'div.s',
                        'span.aCOpRe',
                        'div.BNeawe.s3v9rd',
                    ]

                    snippet = ""
                    for selector in snippet_selectors:
                        snippet_elem = result_div.select_one(selector)
                        if snippet_elem:
                            snippet = snippet_elem.get_text(strip=True)
                            break

                    # Extract domain from URL
                    from urllib.parse import urlparse
                    domain = urlparse(url).netloc if url else ""

                    if title and url:  # Only add if we have at least title and URL
                        results.append({
                            "position": position,
                            "title": title,
                            "url": url,
                            "snippet": snippet,
                            "domain": domain
                        })

                except Exception as e:
                    logger.debug(f"Failed to parse organic result {position}: {e}")
                    continue

        except Exception as e:
            logger.warning(f"Organic results extraction failed: {e}")

        return results

    def _extract_ai_overview(self, html: str) -> str:
        """
        Extract AI Overview/SGE (Google Search Generative Experience)

        Returns the AI-generated summary text if present
        """
        from bs4 import BeautifulSoup

        ai_overview = ""

        try:
            soup = BeautifulSoup(html, 'html.parser')

            # AI Overview selectors (Google SGE)
            sge_selectors = [
                'div[data-sgse]',  # SGE data attribute
                'div.IThcWe',  # SGE container class
                'div[jsname="ykcv"]',  # Another SGE selector
                'div.kp-wholepage-osrp',  # Knowledge panel with AI
            ]

            for selector in sge_selectors:
                sge_elem = soup.select_one(selector)
                if sge_elem:
                    # Extract text from the element
                    ai_overview = sge_elem.get_text(separator=' ', strip=True)
                    if len(ai_overview) > 50:  # Valid AI overview
                        break

            # If not found, look for elements with "AI" or "generated" in nearby text
            if not ai_overview:
                for div in soup.find_all('div', class_=True):
                    text = div.get_text(strip=True)
                    # Check for AI overview indicators
                    if any(indicator in text.lower() for indicator in ['ai-generated', 'generated by ai', 'overview']):
                        if 100 < len(text) < 2000:
                            ai_overview = text
                            break

        except Exception as e:
            logger.debug(f"AI Overview extraction failed: {e}")

        return ai_overview

    def _extract_paa(self, html: str) -> list:
        """
        Extract People Also Ask (PAA) questions with answers

        Returns list of dicts with question and answer
        """
        from bs4 import BeautifulSoup

        paa_items = []

        try:
            soup = BeautifulSoup(html, 'html.parser')

            # PAA containers
            paa_selectors = [
                'div.related-question-pair',  # Common PAA container
                'div[data-sgrd]',  # PAA data attribute
                'div.wDYxhc',  # Alternative PAA class
            ]

            paa_divs = []
            for selector in paa_selectors:
                paa_divs = soup.select(selector)
                if paa_divs:
                    break

            for position, paa_div in enumerate(paa_divs[:8], 1):
                try:
                    # Extract question (usually in a button or header)
                    question_elem = paa_div.select_one('div[role="button"]')
                    if not question_elem:
                        question_elem = paa_div.select_one('div.dnXCYb')
                    if not question_elem:
                        question_elem = paa_div.select_one('span')

                    question = question_elem.get_text(strip=True) if question_elem else ""

                    # Extract answer (usually in a collapsed/expanded div)
                    answer_selectors = [
                        'div[data-attrid="wa:/description"]',
                        'div.kno-rdesc span',
                        'div.iKJnec',
                        'div.hgKElc',
                    ]

                    answer = ""
                    for selector in answer_selectors:
                        answer_elem = paa_div.select_one(selector)
                        if answer_elem:
                            answer = answer_elem.get_text(strip=True)
                            break

                    if question and '?' in question:
                        paa_items.append({
                            "position": position,
                            "question": question,
                            "answer": answer if answer else None
                        })

                except Exception as e:
                    logger.debug(f"Failed to parse PAA item {position}: {e}")
                    continue

        except Exception as e:
            logger.debug(f"PAA extraction failed: {e}")

        return paa_items

    def _extract_featured_snippet(self, html: str) -> dict:
        """
        Extract featured snippet (position 0 result)

        Returns dict with type, title, url, content
        """
        from bs4 import BeautifulSoup

        snippet = {}

        try:
            soup = BeautifulSoup(html, 'html.parser')

            # Featured snippet selectors
            snippet_selectors = [
                'div[data-attrid="FeaturedSnippet"]',
                'div.xpdopen',  # Classic featured snippet
                'div.kp-blk',  # Knowledge panel block
                'div.ILfuVd',  # Modern featured snippet
            ]

            snippet_elem = None
            for selector in snippet_selectors:
                snippet_elem = soup.select_one(selector)
                if snippet_elem:
                    break

            if snippet_elem:
                # Extract title
                title_elem = snippet_elem.select_one('h3')
                title = title_elem.get_text(strip=True) if title_elem else ""

                # Extract URL
                link_elem = snippet_elem.select_one('a')
                url = link_elem.get('href', '') if link_elem else ""
                if url.startswith('/url?q='):
                    url = url.split('/url?q=')[1].split('&')[0]

                # Extract content/description
                content_selectors = [
                    'div[data-attrid="wa:/description"]',
                    'span.hgKElc',
                    'div.kno-rdesc',
                    'div.ILfuVd span',
                ]

                content = ""
                for selector in content_selectors:
                    content_elem = snippet_elem.select_one(selector)
                    if content_elem:
                        content = content_elem.get_text(strip=True)
                        break

                # Determine snippet type
                snippet_type = "paragraph"
                if snippet_elem.select_one('ul, ol'):
                    snippet_type = "list"
                elif snippet_elem.select_one('table'):
                    snippet_type = "table"

                snippet = {
                    "type": snippet_type,
                    "title": title,
                    "url": url,
                    "content": content
                }

        except Exception as e:
            logger.debug(f"Featured snippet extraction failed: {e}")

        return snippet

    def _extract_related(self, html: str) -> list:
        """
        Extract related searches from SERP footer

        Returns list of related search terms
        """
        from bs4 import BeautifulSoup

        related = []

        try:
            soup = BeautifulSoup(html, 'html.parser')

            # Related searches container
            related_selectors = [
                'div#brs a',  # Related searches div
                'div.k8XOCe a',  # Modern related searches
                'div.s75CSd a',  # Alternative class
                'a.fl',  # Classic related search link
            ]

            for selector in related_selectors:
                links = soup.select(selector)
                for link in links:
                    text = link.get_text(strip=True)
                    if text and len(text) > 3 and text not in related:
                        related.append(text)

            # Fallback: Find "Related searches" section
            if not related:
                for elem in soup.find_all(['h2', 'h3']):
                    if 'related' in elem.get_text().lower():
                        parent = elem.find_parent('div')
                        if parent:
                            links = parent.find_all('a')
                            for link in links:
                                text = link.get_text(strip=True)
                                if text and len(text) > 3 and text not in related:
                                    related.append(text)

        except Exception as e:
            logger.debug(f"Related searches extraction failed: {e}")

        return related[:8]  # Limit to top 8
