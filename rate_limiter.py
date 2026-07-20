# rate_limiter.py - Adaptive rate limiter that adjusts delay based on server response times and Retry-After headers
import time
from typing import Optional

from config import INITIAL_DELAY, MAX_DELAY, DELAY_ADJUST_FACTOR
from logger import logger


# Adaptive rate limiter
class AdaptiveRateLimiter:
    def __init__(self, initial_delay=INITIAL_DELAY, max_delay=MAX_DELAY, adjust_factor=DELAY_ADJUST_FACTOR):
        self.current_delay = initial_delay
        self.max_delay = max_delay
        self.adjust_factor = adjust_factor

    def update(self, response_time: float, retry_after: Optional[int] = None):
        """Adjust delay based on server response time or Retry-After header."""
        if retry_after is not None and retry_after > 0:
            # Respect server's requested delay
            self.current_delay = min(self.max_delay, retry_after)
            logger.debug(f"Rate limiter: Retry-After={retry_after}s, delay set to {self.current_delay}s")
        else:
            # Adaptive: if response was fast, reduce delay; if slow, increase
            target = self.current_delay
            if response_time < 0.5:
                target *= 0.9
            elif response_time > 2.0:
                target *= 1.2
            target = max(0.5, min(self.max_delay, target))
            # Smooth change
            self.current_delay = self.current_delay * (1 - self.adjust_factor) + target * self.adjust_factor
            logger.debug(f"Rate limiter: response={response_time:.2f}s, new delay={self.current_delay:.2f}s")

    def wait(self):
        time.sleep(self.current_delay)
