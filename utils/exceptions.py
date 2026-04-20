class ZohoAuthError(Exception):
    """Raised when OAuth token refresh fails."""
    pass

class ZohoAPIError(Exception):
    """Raised when an API call returns an error."""
    def __init__(self, message, status_code=None, code=None):
        super().__init__(message)
        self.status_code = status_code
        self.code = code

class ZohoNotFoundError(ZohoAPIError):
    """Raised when a record is not found."""
    pass

class ZohoRateLimitError(ZohoAPIError):
    """Raised when API rate limit is exceeded."""
    pass