# auth/oauth.py
import time
import requests
from config import ZohoConfig
from utils.exceptions import ZohoAuthError


class ZohoOAuth:
    def __init__(self, config: ZohoConfig):
        self.config = config
        self._access_token: str | None = None
        self._token_expires_at: float = 0

    @property
    def access_token(self) -> str:
        if self._is_token_expired():
            self._refresh_token()
        return self._access_token

    def _is_token_expired(self) -> bool:
        return time.time() >= (self._token_expires_at - 60)

    def _refresh_token(self):
        url = f"{self.config.accounts_url}/oauth/v2/token"
        params = {
            "client_id":     self.config.CLIENT_ID,
            "client_secret": self.config.CLIENT_SECRET,
            "refresh_token": self.config.REFRESH_TOKEN,
            "grant_type":    "refresh_token",   # ← must be "refresh_token" not "authorization_code"
        }

        print(f"[OAuth] Refreshing token from {url}")
        print(f"[OAuth] Using refresh token: {self.config.REFRESH_TOKEN[:20]}...")

        try:
            response = requests.post(url, params=params, timeout=10)
            data = response.json()
        except requests.RequestException as e:
            raise ZohoAuthError(f"Network error during token refresh: {e}")

        print(f"[OAuth] Response: {data}")

        if "access_token" not in data:
            error = data.get("error", "unknown")
            hints = {
                "invalid_code":    ".env has a GRANT token, not a REFRESH token. Re-run bootstrap.py and copy the REFRESH token.",
                "invalid_client":  "CLIENT_ID or CLIENT_SECRET is wrong.",
                "access_denied":   "Refresh token was revoked. Re-run bootstrap.py.",
                "invalid_grant":   "Refresh token is invalid or expired. Re-run bootstrap.py.",
            }
            hint = hints.get(error, "Check your .env values.")
            raise ZohoAuthError(
                f"\n❌ Token refresh failed — error: '{error}'"
                f"\n   Hint: {hint}"
                f"\n   Full response: {data}"
            )

        self._access_token = data["access_token"]
        self._token_expires_at = time.time() + data.get("expires_in", 3600)
        print(f"[OAuth] ✅ New access token obtained, expires in {data.get('expires_in', 3600)}s")

    def get_headers(self) -> dict:
        return {
            "Authorization": f"Zoho-oauthtoken {self.access_token}",
            "Content-Type":  "application/json",
        }