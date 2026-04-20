# models/account.py
from dataclasses import dataclass, asdict
from typing import Optional


@dataclass
class Account:
    Account_Name: str
    Phone: Optional[str] = None
    Website: Optional[str] = None
    Industry: Optional[str] = None
    Billing_City: Optional[str] = None
    Billing_Country: Optional[str] = None
    Description: Optional[str] = None
    record_id: Optional[str] = None   # Bigin record ID — stored as record_id (not _id)

    def to_dict(self) -> dict:
        """Serialize to Zoho API payload — drop None and record_id."""
        return {
            k: v
            for k, v in asdict(self).items()
            if v is not None and k != "record_id"
        }

    @classmethod
    def from_api(cls, data: dict) -> "Account":
        """Deserialize from a Zoho Bigin API response record."""
        return cls(
            Account_Name=data.get("Account_Name", ""),
            Phone=data.get("Phone"),
            Website=data.get("Website"),
            Industry=data.get("Industry"),
            Billing_City=data.get("Billing_City"),
            Billing_Country=data.get("Billing_Country"),
            Description=data.get("Description"),
            record_id=data.get("id"),   # capture the Bigin record ID
        )