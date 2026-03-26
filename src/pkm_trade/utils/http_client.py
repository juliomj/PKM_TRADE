from __future__ import annotations

import time
from typing import Any

import httpx
from cachetools import TTLCache
from tenacity import retry, retry_if_exception_type, stop_after_attempt, wait_exponential

from pkm_trade.config.settings import settings


class TokenBucketRateLimiter:
    def __init__(self, rate_per_second: float):
        self.min_interval = 1.0 / max(rate_per_second, 0.01)
        self._last_call = 0.0

    def wait(self) -> None:
        elapsed = time.monotonic() - self._last_call
        if elapsed < self.min_interval:
            time.sleep(self.min_interval - elapsed)
        self._last_call = time.monotonic()


class CachedHttpClient:
    def __init__(self) -> None:
        self.client = httpx.Client(timeout=settings.request_timeout_seconds, headers={"User-Agent": settings.user_agent})
        self.cache: TTLCache[str, str] = TTLCache(maxsize=512, ttl=settings.cache_ttl_seconds)
        self.limiter = TokenBucketRateLimiter(settings.rate_limit_per_second)

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=1, max=8),
        retry=retry_if_exception_type(httpx.HTTPError),
        reraise=True,
    )
    def get(self, url: str, params: dict[str, Any] | None = None) -> str:
        key = f"{url}:{params}"
        if key in self.cache:
            return self.cache[key]

        self.limiter.wait()
        response = self.client.get(url, params=params)
        response.raise_for_status()
        self.cache[key] = response.text
        return response.text
