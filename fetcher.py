# fetcher.py - Fetch web content with retry logic and adaptive rate limiting
import time
from typing import Optional

import requests

from config import MAX_RETRIES, REQUEST_TIMEOUT
from logger import logger
from rate_limiter import AdaptiveRateLimiter


# Fetch with retry & adaptive rate limiting
def fetch_with_retry_and_throttle(url: str, rate_limiter: AdaptiveRateLimiter) -> Optional[str]:
    """Fetch with retries, measure response time, and update rate limiter."""
    for attempt in range(MAX_RETRIES):
        start_time = time.time()
        try:
            resp = requests.get(url, timeout=REQUEST_TIMEOUT)
            response_time = time.time() - start_time
            # Check for Retry-After header
            retry_after = None
            if resp.status_code == 429 or resp.status_code == 503:
                retry_after = int(resp.headers.get("Retry-After", "1"))
                logger.warning(f"Rate limited on {url}. Retry-After: {retry_after}s")
            resp.raise_for_status()
            # Update rate limiter with this successful response
            rate_limiter.update(response_time, retry_after)
            return resp.text
        except requests.exceptions.RequestException as e:
            response_time = time.time() - start_time
            logger.warning(f"Attempt {attempt + 1}/{MAX_RETRIES} failed for {url}: {e}")
            if attempt == MAX_RETRIES - 1:
                break
            wait = 2 ** attempt  # exponential backoff for retries
            time.sleep(wait)
    logger.error(f"All retries exhausted for {url}")
    return None
