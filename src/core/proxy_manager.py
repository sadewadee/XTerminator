"""Proxy rotation manager with Bright Data + free proxy fallback"""

import random
import asyncio
from typing import Optional, List, Dict
from loguru import logger
from src.config.settings import settings


class ProxyManager:
    """
    Intelligent proxy rotation with multiple strategies
    
    Supports:
    - Bright Data (premium, primary)
    - Free proxy lists (fallback)
    - Round-robin and random rotation
    """
    
    def __init__(self):
        self.current_proxy_index = 0
        self.free_proxies: List[str] = []
        self.failed_proxies: set = set()
        
    async def get_proxy(self) -> Optional[str]:
        """
        Get next proxy based on configured strategy
        
        Returns:
            Proxy URL or None if disabled
        """
        if not settings.PROXY_ENABLED:
            return None
            
        # Try Bright Data first
        if settings.PROXY_PROVIDER == "brightdata":
            proxy = settings.get_proxy_url()
            if proxy:
                logger.debug(f"Using Bright Data proxy: {settings.BRIGHTDATA_HOST}")
                return proxy
                
        # Fallback to free proxies
        if not self.free_proxies:
            await self._load_free_proxies()
            
        if not self.free_proxies:
            logger.warning("No proxies available")
            return None
            
        # Get proxy based on strategy
        if settings.PROXY_ROTATION_STRATEGY == "round_robin":
            proxy = self._get_round_robin_proxy()
        else:
            proxy = random.choice(self.free_proxies)
            
        logger.debug(f"Using free proxy: {proxy}")
        return proxy
        
    def _get_round_robin_proxy(self) -> str:
        """Get next proxy in round-robin fashion"""
        proxy = self.free_proxies[self.current_proxy_index]
        self.current_proxy_index = (self.current_proxy_index + 1) % len(self.free_proxies)
        return proxy
        
    async def _load_free_proxies(self):
        """Load free proxies from API"""
        try:
            import aiohttp
            async with aiohttp.ClientSession() as session:
                async with session.get(settings.FREE_PROXY_LIST_URL, timeout=10) as response:
                    if response.status == 200:
                        text = await response.text()
                        proxies = [line.strip() for line in text.split("\n") if line.strip()]
                        self.free_proxies = [f"http://{p}" for p in proxies if p]
                        logger.info(f"Loaded {len(self.free_proxies)} free proxies")
        except Exception as e:
            logger.error(f"Failed to load free proxies: {e}")
            
    def mark_proxy_failed(self, proxy: str):
        """Mark proxy as failed"""
        self.failed_proxies.add(proxy)
        if proxy in self.free_proxies:
            self.free_proxies.remove(proxy)
            logger.warning(f"Removed failed proxy: {proxy}")
