"""
Scryfall API Client for MTG Master Suite.

Provides comprehensive interface to Scryfall API with rate limiting,
error handling, and async support for optimal performance.

Documentation: https://scryfall.com/docs/api
"""

import asyncio
import json
import time
from typing import Dict, List, Optional, Any, AsyncGenerator
from urllib.parse import urlencode
import httpx
from httpx import AsyncClient, Response
import logging
from datetime import datetime, timedelta

from ..core.config import get_settings

# Configure logging
logger = logging.getLogger(__name__)

class ScryfallError(Exception):
    """Base exception for Scryfall API errors."""
    pass

class ScryfallRateLimitError(ScryfallError):
    """Raised when rate limit is exceeded."""
    pass

class ScryfallNotFoundError(ScryfallError):
    """Raised when resource is not found."""
    pass

class ScryfallClient:
    """
    Async Scryfall API client with rate limiting and error handling.
    
    Implements proper rate limiting (50-100 requests per second max),
    automatic retries, and comprehensive error handling.
    """
    
    BASE_URL = "https://api.scryfall.com"
    
    # Rate limiting configuration
    MAX_REQUESTS_PER_SECOND = 10  # Conservative rate to avoid issues
    RETRY_DELAYS = [1, 2, 4, 8]  # Exponential backoff delays
    MAX_RETRIES = 4
    
    def __init__(self):
        self.settings = get_settings()
        self._client: Optional[AsyncClient] = None
        self._request_times: List[float] = []
        self._session_lock = asyncio.Lock()
    
    async def __aenter__(self):
        """Async context manager entry."""
        await self._ensure_client()
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit."""
        if self._client:
            await self._client.aclose()
            self._client = None
    
    async def _ensure_client(self):
        """Ensure HTTP client is initialized."""
        if not self._client:
            self._client = AsyncClient(
                base_url=self.BASE_URL,
                timeout=httpx.Timeout(30.0),
                headers={
                    "User-Agent": f"MTG-Master-Suite/0.1.0 ({self.settings.app_name})",
                    "Accept": "application/json"
                },
                follow_redirects=True
            )
    
    async def _rate_limit_wait(self):
        """Implement rate limiting by waiting if necessary."""
        async with self._session_lock:
            now = time.time()
            
            # Remove old request times (older than 1 second)
            self._request_times = [t for t in self._request_times if now - t < 1.0]
            
            # If we've made too many requests recently, wait
            if len(self._request_times) >= self.MAX_REQUESTS_PER_SECOND:
                sleep_time = 1.0 - (now - self._request_times[0])
                if sleep_time > 0:
                    logger.debug(f"Rate limiting: sleeping for {sleep_time:.2f}s")
                    await asyncio.sleep(sleep_time)
            
            # Record this request time
            self._request_times.append(now)
    
    async def _make_request(
        self, 
        method: str, 
        endpoint: str, 
        params: Optional[Dict[str, Any]] = None,
        **kwargs
    ) -> Dict[str, Any]:
        """
        Make HTTP request with rate limiting and error handling.
        
        Args:
            method: HTTP method (GET, POST, etc.)
            endpoint: API endpoint path
            params: Query parameters
            **kwargs: Additional arguments for httpx
        
        Returns:
            Parsed JSON response
        
        Raises:
            ScryfallError: For API errors
            ScryfallRateLimitError: For rate limit issues
            ScryfallNotFoundError: For 404 errors
        """
        await self._ensure_client()
        await self._rate_limit_wait()
        
        url = endpoint
        if params:
            # Clean up None values
            clean_params = {k: v for k, v in params.items() if v is not None}
            if clean_params:
                url = f"{endpoint}?{urlencode(clean_params)}"
        
        for attempt in range(self.MAX_RETRIES + 1):
            try:
                logger.debug(f"Making request: {method} {url} (attempt {attempt + 1})")
                
                response: Response = await self._client.request(method, url, **kwargs)
                
                # Handle different response codes
                if response.status_code == 200:
                    return response.json()
                elif response.status_code == 404:
                    raise ScryfallNotFoundError(f"Resource not found: {url}")
                elif response.status_code == 429:
                    # Rate limited - wait and retry
                    retry_after = int(response.headers.get("Retry-After", 1))
                    logger.warning(f"Rate limited, waiting {retry_after}s before retry")
                    await asyncio.sleep(retry_after)
                    raise ScryfallRateLimitError("Rate limit exceeded")
                elif response.status_code >= 500:
                    # Server error - retry with backoff
                    if attempt < self.MAX_RETRIES:
                        wait_time = self.RETRY_DELAYS[min(attempt, len(self.RETRY_DELAYS) - 1)]
                        logger.warning(f"Server error {response.status_code}, retrying in {wait_time}s")
                        await asyncio.sleep(wait_time)
                        continue
                    else:
                        raise ScryfallError(f"Server error: {response.status_code}")
                else:
                    # Client error
                    try:
                        error_data = response.json()
                        error_msg = error_data.get("details", f"HTTP {response.status_code}")
                    except:
                        error_msg = f"HTTP {response.status_code}"
                    raise ScryfallError(f"API error: {error_msg}")
                
            except (ScryfallRateLimitError, httpx.TimeoutException, httpx.ConnectError) as e:
                if attempt < self.MAX_RETRIES:
                    wait_time = self.RETRY_DELAYS[min(attempt, len(self.RETRY_DELAYS) - 1)]
                    logger.warning(f"Request failed ({e}), retrying in {wait_time}s")
                    await asyncio.sleep(wait_time)
                    continue
                else:
                    raise ScryfallError(f"Request failed after {self.MAX_RETRIES} retries: {e}")
            except ScryfallError:
                # Don't retry API errors
                raise
        
        raise ScryfallError("Max retries exceeded")
    
    # Card Search Methods
    
    async def search_cards(
        self,
        query: str,
        unique: str = "cards",
        order: str = "name",
        dir: str = "auto",
        include_extras: bool = False,
        include_multilingual: bool = False,
        include_variations: bool = False,
        page: int = 1
    ) -> Dict[str, Any]:
        """
        Search for Magic cards.
        
        Args:
            query: Scryfall search query
            unique: Strategy for omitting similar cards
            order: Field to sort by
            dir: Sort direction
            include_extras: Include extra cards
            include_multilingual: Include multilingual cards
            include_variations: Include variations
            page: Page number (1-indexed)
        
        Returns:
            Search results with cards and metadata
        """
        params = {
            "q": query,
            "unique": unique,
            "order": order,
            "dir": dir,
            "include_extras": include_extras,
            "include_multilingual": include_multilingual,
            "include_variations": include_variations,
            "page": page
        }
        
        return await self._make_request("GET", "/cards/search", params)
    
    async def search_cards_all(
        self,
        query: str,
        unique: str = "cards",
        **kwargs
    ) -> AsyncGenerator[Dict[str, Any], None]:
        """
        Search for all cards matching query, yielding results page by page.
        
        Args:
            query: Scryfall search query
            unique: Strategy for omitting similar cards
            **kwargs: Additional search parameters
        
        Yields:
            Individual card data dictionaries
        """
        page = 1
        has_more = True
        
        while has_more:
            try:
                result = await self.search_cards(query, unique=unique, page=page, **kwargs)
                
                # Yield each card
                for card in result.get("data", []):
                    yield card
                
                # Check if there are more pages
                has_more = result.get("has_more", False)
                page += 1
                
                # Small delay between pages to be respectful
                if has_more:
                    await asyncio.sleep(0.1)
                    
            except ScryfallNotFoundError:
                # No results found
                break
    
    async def get_card_by_id(self, card_id: str) -> Dict[str, Any]:
        """Get a card by its Scryfall ID."""
        return await self._make_request("GET", f"/cards/{card_id}")
    
    async def get_card_by_multiverse_id(self, multiverse_id: int) -> Dict[str, Any]:
        """Get a card by its Multiverse ID."""
        return await self._make_request("GET", f"/cards/multiverse/{multiverse_id}")
    
    async def get_card_by_mtgo_id(self, mtgo_id: int) -> Dict[str, Any]:
        """Get a card by its MTGO ID."""
        return await self._make_request("GET", f"/cards/mtgo/{mtgo_id}")
    
    async def get_card_by_arena_id(self, arena_id: int) -> Dict[str, Any]:
        """Get a card by its Arena ID."""
        return await self._make_request("GET", f"/cards/arena/{arena_id}")
    
    async def get_card_by_name(
        self, 
        name: str, 
        set_code: Optional[str] = None,
        exact: bool = False
    ) -> Dict[str, Any]:
        """
        Get a card by name.
        
        Args:
            name: Card name
            set_code: Optional set code for specific printing
            exact: Whether to use exact name matching
        
        Returns:
            Card data
        """
        if exact:
            endpoint = "/cards/named"
            params = {"exact": name}
        else:
            endpoint = "/cards/named"
            params = {"fuzzy": name}
        
        if set_code:
            params["set"] = set_code
        
        return await self._make_request("GET", endpoint, params)
    
    async def get_random_card(self, query: Optional[str] = None) -> Dict[str, Any]:
        """
        Get a random card, optionally matching a query.
        
        Args:
            query: Optional search query to filter random results
        
        Returns:
            Random card data
        """
        params = {"q": query} if query else None
        return await self._make_request("GET", "/cards/random", params)
    
    async def autocomplete_card_name(self, query: str, include_extras: bool = False) -> Dict[str, Any]:
        """
        Get autocomplete suggestions for card names.
        
        Args:
            query: Partial card name
            include_extras: Include extra cards in suggestions
        
        Returns:
            Autocomplete suggestions
        """
        params = {
            "q": query,
            "include_extras": include_extras
        }
        return await self._make_request("GET", "/cards/autocomplete", params)
    
    # Set Methods
    
    async def get_sets(self) -> Dict[str, Any]:
        """Get all Magic sets."""
        return await self._make_request("GET", "/sets")
    
    async def get_set_by_code(self, set_code: str) -> Dict[str, Any]:
        """Get a set by its code."""
        return await self._make_request("GET", f"/sets/{set_code}")
    
    async def get_set_by_id(self, set_id: str) -> Dict[str, Any]:
        """Get a set by its Scryfall ID."""
        return await self._make_request("GET", f"/sets/{set_id}")
    
    # Bulk Data Methods
    
    async def get_bulk_data(self) -> Dict[str, Any]:
        """Get information about bulk data downloads."""
        return await self._make_request("GET", "/bulk-data")
    
    async def download_bulk_data(self, bulk_data_info: Dict[str, Any]) -> AsyncGenerator[bytes, None]:
        """
        Download bulk data file.
        
        Args:
            bulk_data_info: Bulk data info from get_bulk_data()
        
        Yields:
            File content in chunks
        """
        download_url = bulk_data_info["download_uri"]
        
        await self._ensure_client()
        
        async with self._client.stream("GET", download_url) as response:
            response.raise_for_status()
            async for chunk in response.aiter_bytes():
                yield chunk
    
    # Rulings Methods
    
    async def get_card_rulings(self, card_id: str) -> Dict[str, Any]:
        """Get rulings for a card by its Scryfall ID."""
        return await self._make_request("GET", f"/cards/{card_id}/rulings")
    
    # Symbology Methods
    
    async def get_card_symbols(self) -> Dict[str, Any]:
        """Get all card symbols."""
        return await self._make_request("GET", "/symbology")
    
    async def parse_mana_cost(self, cost: str) -> Dict[str, Any]:
        """
        Parse a mana cost string.
        
        Args:
            cost: Mana cost string (e.g., "{2}{U}{R}")
        
        Returns:
            Parsed mana cost information
        """
        params = {"cost": cost}
        return await self._make_request("GET", "/symbology/parse-mana", params)
    
    # Catalog Methods
    
    async def get_catalog(self, catalog_type: str) -> Dict[str, Any]:
        """
        Get catalog data.
        
        Args:
            catalog_type: Type of catalog (card-names, artist-names, etc.)
        
        Returns:
            Catalog data
        """
        return await self._make_request("GET", f"/catalog/{catalog_type}")

# Singleton instance for easy access
_scryfall_client: Optional[ScryfallClient] = None

async def get_scryfall_client() -> ScryfallClient:
    """Get or create the global Scryfall client instance."""
    global _scryfall_client
    if _scryfall_client is None:
        _scryfall_client = ScryfallClient()
    return _scryfall_client
