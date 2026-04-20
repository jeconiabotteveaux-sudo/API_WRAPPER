# api/base.py
import requests
from auth.oauth import ZohoOAuth
from config import ZohoConfig
from utils.exceptions import (
    ZohoAPIError, ZohoNotFoundError, ZohoRateLimitError
)


class ZohoBaseClient:
    """
    Base HTTP client for Zoho Bigin/CRM APIs.
    Handles requests, error parsing, and automatic token injection.
    """

    def __init__(self, config: ZohoConfig = None):
        self.config = config or ZohoConfig()
        self.oauth = ZohoOAuth(self.config)
        self.base_url = self.config.api_base_url
        self.session = requests.Session()

    def _request(self, method: str, endpoint: str, **kwargs) -> dict:
        url = f"{self.base_url}/{endpoint.lstrip('/')}"
        headers = self.oauth.get_headers()
        headers.update(kwargs.pop("headers", {}))

        response = self.session.request(
            method, url, headers=headers, timeout=15, **kwargs
        )

        return self._handle_response(response)

    def _handle_response(self, response: requests.Response) -> dict:
        """
        Parse the response and raise appropriate exceptions on error.
        Handles Bigin-specific edge cases:
          - 204 No Content  → empty result (search returned nothing)
          - 200 with errors → Zoho wraps errors inside data[]
          - 401             → auth failure
          - 429             → rate limit
        """

        # ── 204 No Content (search returned no results) ───────────────────────
        if response.status_code == 204:
            return {"data": []}

        # ── Rate limit ────────────────────────────────────────────────────────
        if response.status_code == 429:
            raise ZohoRateLimitError(
                "Rate limit exceeded. Wait a moment and retry.",
                status_code=429
            )

        # ── Auth failure ──────────────────────────────────────────────────────
        if response.status_code == 401:
            raise ZohoAPIError(
                "Unauthorized — check your OAuth credentials or refresh token.",
                status_code=401
            )

        # ── Empty body guard (some Bigin endpoints return empty on delete) ────
        if not response.text or not response.text.strip():
            # Treat empty body on 2xx as success
            if response.ok:
                return {"status": "success"}
            raise ZohoAPIError(
                f"Empty response with status {response.status_code}",
                status_code=response.status_code
            )

        # ── Parse JSON ────────────────────────────────────────────────────────
        try:
            data = response.json()
        except ValueError:
            raise ZohoAPIError(
                f"Non-JSON response ({response.status_code}): {response.text[:200]}",
                status_code=response.status_code
            )

        # ── Zoho wraps per-record errors inside data[] even on HTTP 200 ───────
        if "data" in data and isinstance(data["data"], list):
            errors = [
                r for r in data["data"]
                if isinstance(r, dict) and r.get("status") == "error"
            ]
            if errors:
                first  = errors[0]
                code   = first.get("code", "")
                message = first.get("message", "Unknown error")
                if code in ("INVALID_DATA", "RECORD_NOT_FOUND"):
                    raise ZohoNotFoundError(message, code=code)
                raise ZohoAPIError(message, status_code=response.status_code, code=code)

        # ── Top-level HTTP error with JSON body ───────────────────────────────
        if not response.ok:
            message = data.get("message", response.text[:200])
            code    = data.get("code", "")
            raise ZohoAPIError(message, status_code=response.status_code, code=code)

        return data

    # ── Convenience HTTP methods ──────────────────────────────────────────────

    def get(self, endpoint: str, params: dict = None) -> dict:
        return self._request("GET", endpoint, params=params)

    def post(self, endpoint: str, json: dict = None) -> dict:
        return self._request("POST", endpoint, json=json)

    def put(self, endpoint: str, json: dict = None) -> dict:
        return self._request("PUT", endpoint, json=json)

    def delete(self, endpoint: str, params: dict = None) -> dict:
        return self._request("DELETE", endpoint, params=params)