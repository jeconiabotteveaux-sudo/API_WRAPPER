# api/bigin.py
from api.base import ZohoBaseClient
from models.contact import Contact
from models.account import Account


class ZohoBiginClient(ZohoBaseClient):
    """
    Full CRUD wrapper for Zoho Bigin.
    Modules: Contacts, Accounts, Pipelines, Products, Tasks, Events, Calls
    """

    # ── Contacts ─────────────────────────────────────────────────────────────

    def get_contacts(self, page: int = 1, per_page: int = 200) -> list[Contact]:
        data = self.get("Contacts", params={"page": page, "per_page": per_page})
        return [Contact.from_api(r) for r in data.get("data", [])]

    def get_contact(self, contact_id: str) -> Contact:
        data = self.get(f"Contacts/{contact_id}")
        return Contact.from_api(data["data"][0])

    def create_contact(self, contact: Contact) -> dict:
        return self.post("Contacts", json={"data": [contact.to_dict()]})

    def update_contact(self, contact_id: str, contact: Contact) -> dict:
        return self.put(f"Contacts/{contact_id}", json={"data": [contact.to_dict()]})

    def delete_contact(self, contact_id: str) -> dict:
        """
        Bigin delete requires ids as a comma-separated query param.
        DELETE /bigin/v1/Contacts?ids=123456
        """
        return self.delete("Contacts", params={"ids": contact_id})

    def upsert_contact(self, contact: Contact, check_field: str = "Email") -> dict:
        payload = {
            "data": [contact.to_dict()],
            "duplicate_check_fields": [check_field],
        }
        return self.post("Contacts/upsert", json=payload)

    def search_contacts(self, email: str = None, phone: str = None,
                        word: str = None, name: str = None) -> list[Contact]:
        """
        Bigin search endpoint.
        Supports: email, phone, word (full-text), name (Last_Name contains)
        GET /bigin/v1/Contacts/search?email=x  or  ?word=x
        """
        params = {}
        if email:
            params["email"] = email
        elif phone:
            params["phone"] = phone
        elif name:
            # Bigin supports 'criteria' for field-level search
            params["criteria"] = f"(Last_Name:contains:{name})"
        elif word:
            params["word"] = word
        else:
            raise ValueError("Provide at least one search parameter: email, phone, name, or word")

        try:
            data = self.get("Contacts/search", params=params)
            return [Contact.from_api(r) for r in data.get("data", [])]
        except Exception as e:
            # Return empty list if no results (Bigin returns 204 or error on no match)
            if "no content" in str(e).lower() or "204" in str(e):
                return []
            raise

    # ── Accounts ─────────────────────────────────────────────────────────────

    def get_accounts(self, page: int = 1, per_page: int = 200) -> list[Account]:
        data = self.get("Accounts", params={"page": page, "per_page": per_page})
        return [Account.from_api(r) for r in data.get("data", [])]

    def get_account(self, account_id: str) -> Account:
        data = self.get(f"Accounts/{account_id}")
        return Account.from_api(data["data"][0])

    def create_account(self, account: Account) -> dict:
        return self.post("Accounts", json={"data": [account.to_dict()]})

    def update_account(self, account_id: str, account: Account) -> dict:
        return self.put(f"Accounts/{account_id}", json={"data": [account.to_dict()]})

    def delete_account(self, account_id: str) -> dict:
        """
        Bigin delete requires ids as a comma-separated query param.
        DELETE /bigin/v1/Accounts?ids=123456
        """
        return self.delete("Accounts", params={"ids": account_id})

    def upsert_account(self, account: Account, check_field: str = "Account_Name") -> dict:
        payload = {
            "data": [account.to_dict()],
            "duplicate_check_fields": [check_field],
        }
        return self.post("Accounts/upsert", json=payload)

    def search_accounts(self, name: str = None, phone: str = None,
                        word: str = None) -> list[Account]:
        """
        Bigin search endpoint for Accounts.
        Supports: name (Account_Name contains), phone, word (full-text)
        GET /bigin/v1/Accounts/search?criteria=(Account_Name:contains:x)
        """
        params = {}
        if name:
            params["criteria"] = f"(Account_Name:contains:{name})"
        elif phone:
            params["phone"] = phone
        elif word:
            params["word"] = word
        else:
            raise ValueError("Provide at least one search parameter: name, phone, or word")

        try:
            data = self.get("Accounts/search", params=params)
            return [Account.from_api(r) for r in data.get("data", [])]
        except Exception as e:
            if "no content" in str(e).lower() or "204" in str(e):
                return []
            raise

    # ── Pipelines (Deals) ─────────────────────────────────────────────────────

    def get_pipelines(self, page: int = 1, per_page: int = 200) -> list[dict]:
        data = self.get("Pipelines", params={"page": page, "per_page": per_page})
        return data.get("data", [])

    def create_pipeline(self, pipeline_data: dict) -> dict:
        return self.post("Pipelines", json={"data": [pipeline_data]})