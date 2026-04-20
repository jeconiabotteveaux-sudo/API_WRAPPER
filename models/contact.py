# models/contact.py
from dataclasses import dataclass, asdict
from typing import Optional


@dataclass
class Contact:
    Last_Name: str
    First_Name: Optional[str] = None
    Email: Optional[str] = None
    Phone: Optional[str] = None
    Mobile: Optional[str] = None
    Title: Optional[str] = None
    Department: Optional[str] = None
    Account_Name: Optional[str] = None
    record_id: Optional[str] = None   # Bigin record ID — stored as record_id (not _id)

    def to_dict(self) -> dict:
        """Serialize to Zoho API payload — drop None and record_id."""
        result = {}
        for k, v in asdict(self).items():
            if k == "record_id":        # never send this to the API
                continue
            if v is None:
                continue
            if k == "Account_Name":     # Bigin expects a lookup object
                result[k] = {"name": v}
            else:
                result[k] = v
        return result

    @classmethod
    def from_api(cls, data: dict) -> "Contact":
        """Deserialize from a Zoho Bigin API response record."""
        account = data.get("Account_Name")
        return cls(
            Last_Name=data.get("Last_Name", ""),
            First_Name=data.get("First_Name"),
            Email=data.get("Email"),
            Phone=data.get("Phone"),
            Mobile=data.get("Mobile"),
            Title=data.get("Title"),
            Department=data.get("Department"),
            Account_Name=account.get("name") if isinstance(account, dict) else account,
            record_id=data.get("id"),   # capture the Bigin record ID
        )