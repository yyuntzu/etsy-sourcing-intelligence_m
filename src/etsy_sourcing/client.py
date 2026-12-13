from __future__ import annotations
import time
import requests
from typing import Any, Dict, Iterable, Optional
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type
from .settings import Settings

class EtsyAPIError(RuntimeError):
    pass


class EtsyQuotaExceeded(EtsyAPIError):
    """Etsy's daily request budget has been exhausted."""


class EtsyThrottled(EtsyAPIError):
    """Etsy's short-term rate limit interrupted a request."""

class EtsyClient:
    BASE_URL = "https://openapi.etsy.com/v3/application"

    def __init__(self, settings: Settings, timeout: int = 30, *, request_interval: float = 0):
        settings.validate_etsy()
        self.settings = settings
        self.timeout = timeout
        self.request_interval = request_interval
        self.next_request = 0.0
        self.session = requests.Session()
        self.session.headers.update({
            "x-api-key": settings.x_api_key,
            "Accept": "application/json",
            "User-Agent": "etsy-sourcing-intelligence-mvp/0.1",
        })
        # The listing-search and shop-detail endpoints used by this client are
        # public application endpoints. Do not attach an optional OAuth token:
        # an expired or malformed token would override otherwise valid API-key
        # authentication. Add bearer auth only when implementing a scoped,
        # member-authorized endpoint.

    @retry(stop=stop_after_attempt(4), wait=wait_exponential(multiplier=1, min=1, max=10),
           retry=retry_if_exception_type((requests.Timeout, requests.ConnectionError, EtsyThrottled)), reraise=True)
    def _get(self, path: str, params: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        url = f"{self.BASE_URL}{path}"
        if self.request_interval:
            time.sleep(max(0.0, self.next_request - time.monotonic()))
            self.next_request = time.monotonic() + self.request_interval
        r = self.session.get(url, params=params or {}, timeout=self.timeout)
        if r.status_code == 429:
            if r.headers.get("x-remaining-today") == "0":
                raise EtsyQuotaExceeded("Etsy's daily request budget is exhausted.")
            delay = r.headers.get("Retry-After", "")
            try:
                retry_after = float(delay)
            except ValueError:
                retry_after = 0
            if retry_after > 60:
                raise EtsyQuotaExceeded(f"Etsy requested a retry after {retry_after:g} seconds.")
            self.next_request = max(self.next_request, time.monotonic() + retry_after)
            if retry_after and not self.request_interval:
                time.sleep(retry_after)
            raise EtsyThrottled("Etsy temporarily rate-limited the request (HTTP 429).")
        if r.status_code >= 400:
            raise EtsyAPIError(f"Etsy API request failed: {r.status_code} {url}\n{r.text[:1000]}")
        return r.json()

    def find_active_listings(self, *, keywords: str, limit: int = 100, offset: int = 0,
                             sort_on: str = "score", sort_order: str = "desc",
                             buyer_country: str = "US", currency: str = "USD",
                             is_safe: bool = True, shop_location: Optional[str] = None,
                             min_price: Optional[float] = None, max_price: Optional[float] = None) -> Dict[str, Any]:
        params: Dict[str, Any] = {
            "keywords": keywords,
            "limit": min(max(limit, 1), 100),
            "offset": max(offset, 0),
            "sort_on": sort_on,
            "sort_order": sort_order,
            "buyer_country": buyer_country,
            "currency": currency,
            "is_safe": str(is_safe).lower(),
        }
        for k, v in {"shop_location": shop_location, "min_price": min_price, "max_price": max_price}.items():
            if v is not None:
                params[k] = v
        return self._get("/listings/active", params=params)

    def iter_active_listings(self, *, keywords: str, page_size: int = 100, max_pages: int = 3, **kwargs: Any) -> Iterable[Dict[str, Any]]:
        offset = 0
        for _ in range(max_pages):
            payload = self.find_active_listings(keywords=keywords, limit=page_size, offset=offset, **kwargs)
            results = payload.get("results", [])
            if not results:
                break
            yield from results
            if len(results) < page_size:
                break
            offset += page_size

    def get_shop(self, shop_id: int) -> Dict[str, Any]:
        return self._get(f"/shops/{shop_id}")
