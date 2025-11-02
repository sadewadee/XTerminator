"""AI Service Router with fallback support"""

import asyncio
from typing import Optional, Dict, List
from loguru import logger
from src.config.settings import settings


class AIServiceRouter:
    """
    Intelligent AI service routing with automatic fallback
    
    Supports:
    - Google Gemini (primary)
    - OpenAI GPT-4 (fallback)
    - Anthropic Claude (fallback)
    """
    
    def __init__(self):
        self.providers = settings.get_ai_fallback_order()
        self.current_provider_index = 0
        
    async def generate_content(
        self,
        prompt: str,
        temperature: float = None,
        max_tokens: int = None,
        provider: str = None
    ) -> Dict:
        """
        Generate content with automatic provider fallback
        
        Args:
            prompt: Generation prompt
            temperature: Sampling temperature
            max_tokens: Maximum tokens to generate
            provider: Force specific provider (optional)
            
        Returns:
            {
                "content": "...",
                "provider": "gemini",
                "cost": 0.05,
                "tokens": 2500
            }
        """
        providers_to_try = [provider] if provider else self.providers
        
        for prov in providers_to_try:
            try:
                logger.info(f"Attempting content generation with: {prov}")
                result = await self._generate_with_provider(
                    prov, prompt, temperature, max_tokens
                )
                result["provider"] = prov
                return result
                
            except Exception as e:
                logger.warning(f"{prov} failed: {e}")
                if prov == providers_to_try[-1]:
                    raise Exception(f"All AI providers failed. Last error: {e}")
                continue
                
    async def _generate_with_provider(
        self,
        provider: str,
        prompt: str,
        temperature: float = None,
        max_tokens: int = None
    ) -> Dict:
        """Generate with specific provider"""
        
        if provider == "gemini":
            return await self._generate_gemini(prompt, temperature, max_tokens)
        elif provider == "openai":
            return await self._generate_openai(prompt, temperature, max_tokens)
        elif provider == "anthropic":
            return await self._generate_anthropic(prompt, temperature, max_tokens)
        else:
            raise ValueError(f"Unknown provider: {provider}")
            
    async def _generate_gemini(self, prompt: str, temperature: float = None, max_tokens: int = None) -> Dict:
        """Generate with Google Gemini"""
        import google.generativeai as genai
        
        genai.configure(api_key=settings.GEMINI_API_KEY)
        model = genai.GenerativeModel(settings.GEMINI_MODEL)
        
        response = await asyncio.to_thread(
            model.generate_content,
            prompt,
            generation_config={
                "temperature": temperature or settings.GEMINI_TEMPERATURE,
                "max_output_tokens": max_tokens or settings.GEMINI_MAX_TOKENS,
            }
        )
        
        return {
            "content": response.text,
            "tokens": response.usage_metadata.total_token_count if hasattr(response, 'usage_metadata') else 0,
            "cost": 0.01,  # Estimated
        }
        
    async def _generate_openai(self, prompt: str, temperature: float = None, max_tokens: int = None) -> Dict:
        """Generate with OpenAI"""
        from openai import AsyncOpenAI
        
        client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)
        
        response = await client.chat.completions.create(
            model=settings.OPENAI_MODEL,
            messages=[{"role": "user", "content": prompt}],
            temperature=temperature or settings.OPENAI_TEMPERATURE,
            max_tokens=max_tokens or settings.OPENAI_MAX_TOKENS,
        )
        
        return {
            "content": response.choices[0].message.content,
            "tokens": response.usage.total_tokens,
            "cost": response.usage.total_tokens * 0.00001,  # Rough estimate
        }
        
    async def _generate_anthropic(self, prompt: str, temperature: float = None, max_tokens: int = None) -> Dict:
        """Generate with Anthropic Claude"""
        from anthropic import AsyncAnthropic
        
        client = AsyncAnthropic(api_key=settings.ANTHROPIC_API_KEY)
        
        response = await client.messages.create(
            model=settings.ANTHROPIC_MODEL,
            max_tokens=max_tokens or settings.ANTHROPIC_MAX_TOKENS,
            temperature=temperature or settings.ANTHROPIC_TEMPERATURE,
            messages=[{"role": "user", "content": prompt}]
        )
        
        return {
            "content": response.content[0].text,
            "tokens": response.usage.input_tokens + response.usage.output_tokens,
            "cost": 0.015,  # Estimated
        }
