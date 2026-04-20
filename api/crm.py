from api.base import ZohoBaseClient
from models.contact import Contact
from models.account import Account
from typing import Optional


class ZohoCRMClient(ZohoBaseClient):
    """
    High-level wrapper for Zoho CRM.
    Covers Contacts, Accounts, Leads, Deals.
    """

    # ── Contacts ────────────────────────────────────────────────────────────

    def get_contacts(self, page: int = 1, per_page: int = 200) -> list[Contact]:
        data = self.get("Contacts", params={"page": page, "per_page": per_page})
        return [Contact.from_api(r) for r in data.get("data", [])]

    def get_contact(self, contact_id: str) -> Contact:
        data = self.get(f"Contacts/{contact_id}")
        return Contact.from_api(data["data"][0])

    def create_contact(self, contact: Contact) -> dict:
        payload = {"data": [contact.to_dict()]}
        return self.post("Contacts", json=payload)

    def update_contact(self, contact_id: str, contact: Contact) -> dict:
        payload = {"data": [contact.to_dict()]}
        return self.put(f"Contacts/{contact_id}", json=payload)

    def delete_contact(self, contact_id: str) -> dict:
        return self.delete(f"Contacts/{contact_id}")

    def upsert_contact(self, contact: Contact, check_field: str = "Email") -> dict:
        """Insert or update based on a duplicate-check field."""
        payload = {
            "data": [contact.to_dict()],
            "duplicate_check_fields": [check_field],
        }
        return self.post("Contacts/upsert", json=payload)

    def search_contacts(self, email: str = None, phone: str = None,
                        word: str = None) -> list[Contact]:
        params = {}
        if email: params["email"] = email
        if phone: params["phone"] = phone
        if word:  params["word"] = word
        data = self.get("Contacts/search", params=params)
        return [Contact.from_api(r) for r in data.get("data", [])]

    # ── Accounts ─────────────────────────────────────────────────────────────

    def get_accounts(self, page: int = 1, per_page: int = 200) -> list[Account]:
        data = self.get("Accounts", params={"page": page, "per_page": per_page})
        return [Account.from_api(r) for r in data.get("data", [])]

    def get_account(self, account_id: str) -> Account:
        data = self.get(f"Accounts/{account_id}")
        return Account.from_api(data["data"][0])

    def create_account(self, account: Account) -> dict:
        payload = {"data": [account.to_dict()]}
        return self.post("Accounts", json=payload)

    def update_account(self, account_id: str, account: Account) -> dict:
        payload = {"data": [account.to_dict()]}
        return self.put(f"Accounts/{account_id}", json=payload)

    def delete_account(self, account_id: str) -> dict:
        return self.delete(f"Accounts/{account_id}")

    def upsert_account(self, account: Account, check_field: str = "Account_Name") -> dict:
        payload = {
            "data": [account.to_dict()],
            "duplicate_check_fields": [check_field],
        }
        return self.post("Accounts/upsert", json=payload)

    # ── Leads ────────────────────────────────────────────────────────────────

    def get_leads(self, page: int = 1, per_page: int = 200) -> list[dict]:
        data = self.get("Leads", params={"page": page, "per_page": per_page})
        return data.get("data", [])

    def create_lead(self, lead_data: dict) -> dict:
        return self.post("Leads", json={"data": [lead_data]})

    # ── Deals ─────────────────────────────────────────────────────────────────

    def get_deals(self, page: int = 1, per_page: int = 200) -> list[dict]:
        data = self.get("Deals", params={"page": page, "per_page": per_page})
        return data.get("data", [])

    def create_deal(self, deal_data: dict) -> dict:
        return self.post("Deals", json={"data": [deal_data]})

    # ── Generic ───────────────────────────────────────────────────────────────

    def get_module(self, module: str, page: int = 1, per_page: int = 200) -> list[dict]:
        """Fetch any CRM module by name."""
        data = self.get(module, params={"page": page, "per_page": per_page})
        return data.get("data", [])