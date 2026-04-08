"""Custom exceptions for EFN client."""


class EFNAPIError(Exception):
    """Base exception for EFN API errors."""

    def __init__(self, message: str, status_code: int | None = None):
        self.status_code = status_code
        super().__init__(message)


class EFNNotFoundError(EFNAPIError):
    """Raised when a requested resource is not found (404)."""

    def __init__(self, url: str):
        super().__init__(f"Resource not found: {url}", status_code=404)


class EFNPaywallError(EFNAPIError):
    """Raised when content is behind a paywall."""

    def __init__(self, url: str):
        super().__init__(
            f"Content requires EFN subscription: {url}", status_code=403
        )
