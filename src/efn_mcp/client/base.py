"""Async HTTP client for EFN with retry logic and connection pooling."""

import httpx
from tenacity import (
    retry,
    retry_if_exception_type,
    stop_after_attempt,
    wait_exponential,
)

from .endpoints import BASE_URL
from .exceptions import EFNAPIError, EFNNotFoundError


def _is_retryable(exception: BaseException) -> bool:
    """Check if an exception is retryable."""
    if isinstance(exception, httpx.TimeoutException):
        return True
    if isinstance(exception, httpx.ConnectError):
        return True
    if isinstance(exception, EFNAPIError) and exception.status_code:
        return exception.status_code >= 500
    return False


class EFNClient:
    """Async HTTP client for EFN with automatic retry on transient failures."""

    def __init__(
        self,
        base_url: str = BASE_URL,
        timeout: float = 30.0,
    ):
        self._base_url = base_url
        self._timeout = timeout
        self._client: httpx.AsyncClient | None = None

    async def __aenter__(self) -> "EFNClient":
        self._client = httpx.AsyncClient(
            base_url=self._base_url,
            timeout=self._timeout,
            headers={
                "User-Agent": "EFN-MCP/0.1 (MCP Server; +https://github.com/efn-mcp)",
                "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
                "Accept-Language": "sv-SE,sv;q=0.9,en;q=0.5",
            },
            follow_redirects=True,
            limits=httpx.Limits(max_connections=10, max_keepalive_connections=5),
        )
        return self

    async def __aexit__(self, *args) -> None:
        if self._client:
            await self._client.aclose()
            self._client = None

    @retry(
        retry=retry_if_exception_type((httpx.TimeoutException, httpx.ConnectError)),
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=2, min=2, max=10),
        reraise=True,
    )
    async def get(self, path: str) -> httpx.Response:
        """Make a GET request with automatic retry on transient failures.

        Args:
            path: URL path relative to base URL

        Returns:
            httpx.Response object

        Raises:
            EFNNotFoundError: If resource returns 404
            EFNAPIError: For other HTTP errors
        """
        if not self._client:
            raise RuntimeError("Client not initialized. Use 'async with' context manager.")

        response = await self._client.get(path)

        if response.status_code == 404:
            raise EFNNotFoundError(f"{self._base_url}{path}")
        if response.status_code >= 400:
            raise EFNAPIError(
                f"HTTP {response.status_code} for {path}: {response.text[:200]}",
                status_code=response.status_code,
            )

        return response

    async def get_text(self, path: str) -> str:
        """Get response body as text."""
        response = await self.get(path)
        return response.text

    async def get_bytes(self, path: str) -> bytes:
        """Get response body as bytes."""
        response = await self.get(path)
        return response.content
