"""Useful decorators for async operations"""

import asyncio
import functools
import time
from typing import Callable, Any
from loguru import logger


def async_retry(max_retries: int = 3, delay: float = 1.0, backoff: float = 2.0):
    """
    Retry decorator for async functions

    Args:
        max_retries: Maximum number of retry attempts
        delay: Initial delay between retries (seconds)
        backoff: Multiplier for delay on each retry
    """
    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        async def wrapper(*args, **kwargs) -> Any:
            current_delay = delay
            last_exception = None

            for attempt in range(max_retries):
                try:
                    return await func(*args, **kwargs)
                except Exception as e:
                    last_exception = e
                    if attempt < max_retries - 1:
                        logger.warning(
                            f"{func.__name__} failed (attempt {attempt + 1}/{max_retries}): {str(e)}. "
                            f"Retrying in {current_delay}s..."
                        )
                        await asyncio.sleep(current_delay)
                        current_delay *= backoff
                    else:
                        logger.error(
                            f"{func.__name__} failed after {max_retries} attempts: {str(e)}"
                        )

            raise last_exception

        return wrapper
    return decorator


def retry(max_retries: int = 3, delay: float = 1.0):
    """Retry decorator for sync functions"""
    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args, **kwargs) -> Any:
            last_exception = None

            for attempt in range(max_retries):
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    last_exception = e
                    if attempt < max_retries - 1:
                        logger.warning(f"{func.__name__} failed, retrying in {delay}s...")
                        time.sleep(delay)

            raise last_exception

        return wrapper
    return decorator


def rate_limit(calls: int = 10, period: float = 1.0):
    """
    Rate limiting decorator

    Args:
        calls: Number of calls allowed
        period: Time period in seconds
    """
    def decorator(func: Callable) -> Callable:
        call_times = []

        @functools.wraps(func)
        async def wrapper(*args, **kwargs) -> Any:
            nonlocal call_times

            now = time.time()
            # Remove old calls outside the period
            call_times = [t for t in call_times if now - t < period]

            if len(call_times) >= calls:
                # Wait until we can make another call
                sleep_time = period - (now - call_times[0])
                if sleep_time > 0:
                    await asyncio.sleep(sleep_time)
                    call_times = call_times[1:]

            call_times.append(time.time())
            return await func(*args, **kwargs)

        return wrapper
    return decorator
