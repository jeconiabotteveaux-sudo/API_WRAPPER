# from config import ZohoConfig
# from api.crm import ZohoCRMClient
# from api.bigin import ZohoBiginClient
# from models.contact import Contact
# from models.account import Account
# from utils.exceptions import ZohoAPIError, ZohoNotFoundError
#
# config = ZohoConfig()
#
# # ── Switch to Bigin ──────────────────────────────────────────────────────────
# # crm = ZohoCRMClient(config)   ← your account is Bigin, not CRM
# client = ZohoBiginClient(config)
#
# try:
#     # Fetch all contacts
#     print("\n=== Contacts ===")
#     contacts = client.get_contacts()
#     for c in contacts:
#         print(f"  {c.First_Name} {c.Last_Name} — {c.Email}")
#
#     # Fetch all accounts
#     print(f"\n=== Accounts ===")
#     accounts = client.get_accounts()
#     for a in accounts:
#         print(f"  {a.Account_Name} — {a.Website}")
#
# except ZohoNotFoundError as e:
#     print(f"Not found: {e}")
# except ZohoAPIError as e:
#     print(f"API error {e.status_code}: {e}")

# cli.py — Interactive CRUD CLI for Zoho Bigin
# Run with: python cli.py

from config import ZohoConfig
from api.bigin import ZohoBiginClient
from models.contact import Contact
from models.account import Account
from utils.exceptions import ZohoAPIError, ZohoNotFoundError


# ── Helpers ──────────────────────────────────────────────────────────────────

def print_header(title: str):
    print(f"\n{'='*55}")
    print(f"  {title}")
    print(f"{'='*55}")

def print_menu(title: str, options: dict):
    print_header(title)
    for key, label in options.items():
        print(f"  [{key}] {label}")
    print(f"{'='*55}")

def prompt(label: str) -> str:
    while True:
        value = input(f"  {label}: ").strip()
        if value:
            return value
        print("  ⚠️  This field is required.")

def prompt_optional(label: str):
    value = input(f"  {label} (optional, press Enter to skip): ").strip()
    return value or None

def confirm(message: str) -> bool:
    answer = input(f"\n  ⚠️  {message} [y/N]: ").strip().lower()
    return answer == "y"

def pick_from_list(items: list, label_fn) -> tuple:
    """Show a numbered list and return (index, item) of user's pick."""
    for i, item in enumerate(items, 1):
        print(f"  [{i}] {label_fn(item)}")
    selection = input("\n  Enter number (0 to cancel): ").strip()
    if not selection.isdigit():
        return None, None
    idx = int(selection)
    if idx == 0:
        return None, None
    if not (1 <= idx <= len(items)):
        print("  ❌ Invalid selection.")
        return None, None
    return idx - 1, items[idx - 1]

def contact_label(c: Contact) -> str:
    return f"{c.First_Name or ''} {c.Last_Name} | {c.Email or 'no email'} | {c.Title or 'no title'}"

def account_label(a: Account) -> str:
    return f"{a.Account_Name} | {a.Phone or 'no phone'} | {a.Website or 'no website'}"


# ── Contact CRUD ─────────────────────────────────────────────────────────────

def contacts_menu(client: ZohoBiginClient):
    while True:
        print_menu("CONTACTS", {
            "1": "List all contacts",
            "2": "Search contacts",
            "3": "Create a new contact",
            "4": "Update a contact",
            "5": "Delete a contact",
            "0": "Back to main menu",
        })
        choice = input("  Choose: ").strip()

        if choice == "1":
            list_contacts(client)
        elif choice == "2":
            search_contacts(client)
        elif choice == "3":
            create_contact(client)
        elif choice == "4":
            update_contact(client)
        elif choice == "5":
            delete_contact(client)
        elif choice == "0":
            break
        else:
            print("  ❌ Invalid choice.")


def list_contacts(client: ZohoBiginClient):
    print_header("ALL CONTACTS")
    try:
        contacts = client.get_contacts()
        if not contacts:
            print("  No contacts found.")
            return
        print(f"  Found {len(contacts)} contact(s):\n")
        for i, c in enumerate(contacts, 1):
            print(f"  [{i}] {contact_label(c)}")
    except ZohoAPIError as e:
        print(f"  ❌ Error: {e}")


def search_contacts(client: ZohoBiginClient):
    print_header("SEARCH CONTACTS")
    print_menu("Search by", {
        "1": "Email",
        "2": "Phone",
        "3": "Name (Last Name contains)",
        "4": "Keyword (full-text search)",
        "0": "Cancel",
    })
    choice = input("  Choose: ").strip()

    try:
        if choice == "1":
            val = prompt("Email")
            results = client.search_contacts(email=val)
        elif choice == "2":
            val = prompt("Phone")
            results = client.search_contacts(phone=val)
        elif choice == "3":
            val = prompt("Last Name (partial ok)")
            results = client.search_contacts(name=val)
        elif choice == "4":
            val = prompt("Keyword")
            results = client.search_contacts(word=val)
        elif choice == "0":
            return
        else:
            print("  ❌ Invalid choice.")
            return

        if not results:
            print(f"\n  No contacts found matching your search.")
            return

        print(f"\n  Found {len(results)} result(s):\n")
        for i, c in enumerate(results, 1):
            print(f"  [{i}] {contact_label(c)}")

    except ZohoAPIError as e:
        print(f"  ❌ API Error: {e}")
    except ValueError as e:
        print(f"  ❌ {e}")


def create_contact(client: ZohoBiginClient):
    print_header("CREATE CONTACT")
    print("  Fill in the contact details:\n")

    last_name    = prompt("Last Name")
    first_name   = prompt_optional("First Name")
    email        = prompt_optional("Email")
    mobile       = prompt_optional("Mobile")
    title        = prompt_optional("Title")
    account_name = prompt_optional("Account Name (must exist in Bigin)")

    contact = Contact(
        Last_Name=last_name,
        First_Name=first_name,
        Email=email,
        Mobile=mobile,
        Title=title,
        Account_Name=account_name,
    )

    try:
        result = client.upsert_contact(contact, check_field="Email")
        action = result.get("data", [{}])[0].get("action", "processed")
        print(f"\n  ✅ Contact {action} successfully!")
        print(f"     Name  : {first_name or ''} {last_name}")
        print(f"     Email : {email or 'not provided'}")
    except ZohoAPIError as e:
        print(f"  ❌ Error: {e}")


def update_contact(client: ZohoBiginClient):
    print_header("UPDATE CONTACT")
    try:
        contacts = client.get_contacts()
        if not contacts:
            print("  No contacts found.")
            return

        print("  Select a contact to update:\n")
        _, selected = pick_from_list(contacts, contact_label)
        if selected is None:
            return

        print(f"\n  Updating: {selected.First_Name} {selected.Last_Name}")
        print("  Press Enter to keep the current value.\n")

        first_name = input(f"  First Name [{selected.First_Name or ''}]: ").strip() or selected.First_Name
        last_name  = input(f"  Last Name  [{selected.Last_Name}]: ").strip()       or selected.Last_Name
        email      = input(f"  Email      [{selected.Email or ''}]: ").strip()      or selected.Email
        mobile     = input(f"  Mobile     [{selected.Mobile or ''}]: ").strip()     or selected.Mobile
        title      = input(f"  Title      [{selected.Title or ''}]: ").strip()      or selected.Title

        updated = Contact(
            Last_Name=last_name,
            First_Name=first_name,
            Email=email,
            Mobile=mobile,
            Title=title,
        )

        client.update_contact(selected.record_id, updated)
        print(f"\n  ✅ Contact updated successfully!")

    except ZohoAPIError as e:
        print(f"  ❌ Error: {e}")


def delete_contact(client: ZohoBiginClient):
    print_header("DELETE CONTACT")
    try:
        contacts = client.get_contacts()
        if not contacts:
            print("  No contacts found.")
            return

        print("  Select a contact to delete:\n")
        _, selected = pick_from_list(contacts, contact_label)
        if selected is None:
            return

        if not selected.record_id:
            print("  ❌ Contact ID missing — cannot delete.")
            return

        if confirm(f"Delete '{selected.First_Name} {selected.Last_Name}'? This cannot be undone."):
            result = client.delete_contact(selected.record_id)
            # Check Bigin's delete response
            deleted = result.get("data", [{}])
            if deleted and deleted[0].get("code") == "SUCCESS":
                print(f"  ✅ Contact deleted successfully.")
            else:
                print(f"  ✅ Delete request sent. Response: {result}")
        else:
            print("  Cancelled.")

    except ZohoAPIError as e:
        print(f"  ❌ Error: {e}")


# ── Account CRUD ─────────────────────────────────────────────────────────────

def accounts_menu(client: ZohoBiginClient):
    while True:
        print_menu("ACCOUNTS", {
            "1": "List all accounts",
            "2": "Search accounts",
            "3": "Create a new account",
            "4": "Update an account",
            "5": "Delete an account",
            "0": "Back to main menu",
        })
        choice = input("  Choose: ").strip()

        if choice == "1":
            list_accounts(client)
        elif choice == "2":
            search_accounts(client)
        elif choice == "3":
            create_account(client)
        elif choice == "4":
            update_account(client)
        elif choice == "5":
            delete_account(client)
        elif choice == "0":
            break
        else:
            print("  ❌ Invalid choice.")


def list_accounts(client: ZohoBiginClient):
    print_header("ALL ACCOUNTS")
    try:
        accounts = client.get_accounts()
        if not accounts:
            print("  No accounts found.")
            return
        print(f"  Found {len(accounts)} account(s):\n")
        for i, a in enumerate(accounts, 1):
            print(f"  [{i}] {account_label(a)}")
    except ZohoAPIError as e:
        print(f"  ❌ Error: {e}")


def search_accounts(client: ZohoBiginClient):
    print_header("SEARCH ACCOUNTS")
    print_menu("Search by", {
        "1": "Account Name (contains)",
        "2": "Phone",
        "3": "Keyword (full-text search)",
        "0": "Cancel",
    })
    choice = input("  Choose: ").strip()

    try:
        if choice == "1":
            val = prompt("Account Name (partial ok)")
            results = client.search_accounts(name=val)
        elif choice == "2":
            val = prompt("Phone")
            results = client.search_accounts(phone=val)
        elif choice == "3":
            val = prompt("Keyword")
            results = client.search_accounts(word=val)
        elif choice == "0":
            return
        else:
            print("  ❌ Invalid choice.")
            return

        if not results:
            print(f"\n  No accounts found matching your search.")
            return

        print(f"\n  Found {len(results)} result(s):\n")
        for i, a in enumerate(results, 1):
            print(f"  [{i}] {account_label(a)}")

    except ZohoAPIError as e:
        print(f"  ❌ API Error: {e}")
    except ValueError as e:
        print(f"  ❌ {e}")


def create_account(client: ZohoBiginClient):
    print_header("CREATE ACCOUNT")
    print("  Fill in the account details:\n")

    name     = prompt("Account Name")
    phone    = prompt_optional("Phone")
    website  = prompt_optional("Website")
    industry = prompt_optional("Industry")
    city     = prompt_optional("Billing City")
    country  = prompt_optional("Billing Country")

    account = Account(
        Account_Name=name,
        Phone=phone,
        Website=website,
        Industry=industry,
        Billing_City=city,
        Billing_Country=country,
    )

    try:
        result = client.upsert_account(account, check_field="Account_Name")
        action = result.get("data", [{}])[0].get("action", "processed")
        print(f"\n  ✅ Account {action} successfully!")
        print(f"     Name : {name}")
    except ZohoAPIError as e:
        print(f"  ❌ Error: {e}")


def update_account(client: ZohoBiginClient):
    print_header("UPDATE ACCOUNT")
    try:
        accounts = client.get_accounts()
        if not accounts:
            print("  No accounts found.")
            return

        print("  Select an account to update:\n")
        _, selected = pick_from_list(accounts, account_label)
        if selected is None:
            return

        print(f"\n  Updating: {selected.Account_Name}")
        print("  Press Enter to keep the current value.\n")

        name     = input(f"  Account Name    [{selected.Account_Name}]: ").strip()    or selected.Account_Name
        phone    = input(f"  Phone           [{selected.Phone or ''}]: ").strip()     or selected.Phone
        website  = input(f"  Website         [{selected.Website or ''}]: ").strip()   or selected.Website
        industry = input(f"  Industry        [{selected.Industry or ''}]: ").strip()  or selected.Industry
        country  = input(f"  Billing Country [{selected.Billing_Country or ''}]: ").strip() or selected.Billing_Country

        updated = Account(
            Account_Name=name,
            Phone=phone,
            Website=website,
            Industry=industry,
            Billing_Country=country,
        )

        client.update_account(selected.record_id, updated)
        print(f"\n  ✅ Account updated successfully!")

    except ZohoAPIError as e:
        print(f"  ❌ Error: {e}")


def delete_account(client: ZohoBiginClient):
    print_header("DELETE ACCOUNT")
    try:
        accounts = client.get_accounts()
        if not accounts:
            print("  No accounts found.")
            return

        print("  Select an account to delete:\n")
        _, selected = pick_from_list(accounts, account_label)
        if selected is None:
            return

        if not selected.record_id:
            print("  ❌ Account ID missing — cannot delete.")
            return

        if confirm(f"Delete '{selected.Account_Name}'? This cannot be undone."):
            result = client.delete_account(selected.record_id)
            deleted = result.get("data", [{}])
            if deleted and deleted[0].get("code") == "SUCCESS":
                print(f"  ✅ Account deleted successfully.")
            else:
                print(f"  ✅ Delete request sent. Response: {result}")
        else:
            print("  Cancelled.")

    except ZohoAPIError as e:
        print(f"  ❌ Error: {e}")


# ── Main Menu ─────────────────────────────────────────────────────────────────

def main():
    print_header("Zoho Bigin CLI — CRUD Manager")
    try:
        config = ZohoConfig()
        client = ZohoBiginClient(config)
    except SystemExit:
        return

    while True:
        print_menu("MAIN MENU", {
            "1": "Contacts",
            "2": "Accounts",
            "0": "Exit",
        })
        choice = input("  Choose: ").strip()

        if choice == "1":
            contacts_menu(client)
        elif choice == "2":
            accounts_menu(client)
        elif choice == "0":
            print("\n  👋 Goodbye!\n")
            break
        else:
            print("  ❌ Invalid choice. Try again.")


if __name__ == "__main__":
    main()