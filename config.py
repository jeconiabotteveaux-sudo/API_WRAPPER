# config.py
import os
from dotenv import load_dotenv

load_dotenv()


class ZohoConfig:
    CLIENT_ID     = os.getenv("ZOHO_CLIENT_ID")
    CLIENT_SECRET = os.getenv("ZOHO_CLIENT_SECRET")
    REFRESH_TOKEN = os.getenv("ZOHO_REFRESH_TOKEN")
    REGION        = os.getenv("ZOHO_REGION", "com")
    PRODUCT       = os.getenv("ZOHO_PRODUCT", "bigin")

    def __init__(self):
        self._validate()

    def _validate(self):
        errors = []

        if not self.CLIENT_ID:
            errors.append("ZOHO_CLIENT_ID is missing from .env")

        if not self.CLIENT_SECRET:
            errors.append("ZOHO_CLIENT_SECRET is missing from .env")

        if not self.REFRESH_TOKEN:
            errors.append("ZOHO_REFRESH_TOKEN is missing from .env")

        if self.REFRESH_TOKEN == "WILL_BE_FILLED_AFTER_BOOTSTRAP":
            errors.append("ZOHO_REFRESH_TOKEN is still the placeholder — run bootstrap.py first")

        if self.REGION not in ["com", "eu", "in", "com.au", "jp", "ca", "sa"]:
            errors.append(f"ZOHO_REGION '{self.REGION}' is invalid — must be one of: com, eu, in, com.au, jp, ca, sa")

        if self.PRODUCT not in ["crm", "bigin"]:
            errors.append(f"ZOHO_PRODUCT '{self.PRODUCT}' is invalid — must be 'crm' or 'bigin'")

        if errors:
            print("\n❌ Configuration errors found:")
            for e in errors:
                print(f"   - {e}")
            print("\n👉 Fix your .env file and try again.\n")
            raise SystemExit(1)

        print(f"✅ Config loaded — Product: {self.PRODUCT.upper()} | Region: {self.REGION} | API: {self.api_base_url}")

    @property
    def accounts_url(self):
        """OAuth token endpoint — always accounts.zoho.{region}"""
        return f"https://accounts.zoho.{self.REGION}"

    @property
    def api_base_url(self):
        """REST API base URL — depends on product"""
        if self.PRODUCT == "bigin":
            return f"https://www.zohoapis.{self.REGION}/bigin/v1"
        return f"https://www.zohoapis.{self.REGION}/crm/v6"

    @property
    def oauth_token_url(self):
        """Full OAuth token URL for convenience"""
        return f"{self.accounts_url}/oauth/v2/token"

    def __repr__(self):
        return (
            f"ZohoConfig("
            f"product={self.PRODUCT}, "
            f"region={self.REGION}, "
            f"api={self.api_base_url})"
        )