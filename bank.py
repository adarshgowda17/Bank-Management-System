"""
Bank Management System
======================
Features:
  - Create accounts (Savings / Checking)
  - Deposit & Withdraw
  - Transfer between accounts
  - View transaction history
  - View all accounts (admin)
  - Delete account
  - Interest calculation for savings accounts
"""

import datetime
import uuid


# ─────────────────────────────────────────────
# Data layer (in-memory)
# ─────────────────────────────────────────────

accounts: dict = {}          # account_number -> Account dict
transactions: list = []      # flat log of all transactions


# ─────────────────────────────────────────────
# Helpers
# ─────────────────────────────────────────────

def _now() -> str:
    return datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def _new_account_number() -> str:
    return str(uuid.uuid4())[:8].upper()


def _log(account_number: str, t_type: str, amount: float, note: str = "") -> None:
    transactions.append({
        "id": str(uuid.uuid4())[:6].upper(),
        "account": account_number,
        "type": t_type,
        "amount": amount,
        "timestamp": _now(),
        "note": note,
    })


def _print_separator(char: str = "─", width: int = 55) -> None:
    print(char * width)


def _print_header(title: str) -> None:
    _print_separator()
    print(f"  {title}")
    _print_separator()


# ─────────────────────────────────────────────
# Core operations
# ─────────────────────────────────────────────

def create_account() -> None:
    _print_header("Create New Account")
    name = input("  Full name          : ").strip()
    if not name:
        print("  [!] Name cannot be empty.")
        return

    print("  Account type       : 1) Savings  2) Checking")
    acc_type_choice = input("  Choice             : ").strip()
    acc_type = "Savings" if acc_type_choice == "1" else "Checking"

    initial_str = input("  Initial deposit (₹): ").strip()
    try:
        initial = float(initial_str)
        if initial < 0:
            raise ValueError
    except ValueError:
        print("  [!] Invalid amount.")
        return

    acc_number = _new_account_number()
    accounts[acc_number] = {
        "number": acc_number,
        "name": name,
        "type": acc_type,
        "balance": initial,
        "created": _now(),
    }
    _log(acc_number, "OPEN", initial, "Account opened")

    print(f"\n  ✓ Account created successfully!")
    print(f"  Account Number : {acc_number}")
    print(f"  Holder         : {name}")
    print(f"  Type           : {acc_type}")
    print(f"  Balance        : ₹{initial:,.2f}")


def _get_account(prompt: str = "  Account number : ") -> dict | None:
    acc_no = input(prompt).strip().upper()
    acc = accounts.get(acc_no)
    if not acc:
        print(f"  [!] Account '{acc_no}' not found.")
    return acc


def deposit() -> None:
    _print_header("Deposit")
    acc = _get_account()
    if not acc:
        return

    amt_str = input("  Amount to deposit (₹): ").strip()
    try:
        amt = float(amt_str)
        if amt <= 0:
            raise ValueError
    except ValueError:
        print("  [!] Enter a positive amount.")
        return

    acc["balance"] += amt
    _log(acc["number"], "DEPOSIT", amt)
    print(f"  ✓ ₹{amt:,.2f} deposited.  New balance: ₹{acc['balance']:,.2f}")


def withdraw() -> None:
    _print_header("Withdraw")
    acc = _get_account()
    if not acc:
        return

    amt_str = input("  Amount to withdraw (₹): ").strip()
    try:
        amt = float(amt_str)
        if amt <= 0:
            raise ValueError
    except ValueError:
        print("  [!] Enter a positive amount.")
        return

    if amt > acc["balance"]:
        print(f"  [!] Insufficient funds. Available: ₹{acc['balance']:,.2f}")
        return

    acc["balance"] -= amt
    _log(acc["number"], "WITHDRAWAL", amt)
    print(f"  ✓ ₹{amt:,.2f} withdrawn.  New balance: ₹{acc['balance']:,.2f}")


def transfer() -> None:
    _print_header("Transfer Funds")
    from_acc = _get_account("  From account : ")
    if not from_acc:
        return
    to_acc = _get_account("  To account   : ")
    if not to_acc:
        return
    if from_acc["number"] == to_acc["number"]:
        print("  [!] Cannot transfer to the same account.")
        return

    amt_str = input("  Amount (₹)   : ").strip()
    try:
        amt = float(amt_str)
        if amt <= 0:
            raise ValueError
    except ValueError:
        print("  [!] Enter a positive amount.")
        return

    if amt > from_acc["balance"]:
        print(f"  [!] Insufficient funds. Available: ₹{from_acc['balance']:,.2f}")
        return

    from_acc["balance"] -= amt
    to_acc["balance"] += amt
    note = f"Transfer to {to_acc['number']}"
    _log(from_acc["number"], "TRANSFER_OUT", amt, note)
    _log(to_acc["number"], "TRANSFER_IN", amt, f"Transfer from {from_acc['number']}")

    print(f"  ✓ ₹{amt:,.2f} transferred from {from_acc['number']} → {to_acc['number']}")
    print(f"    {from_acc['name']} balance: ₹{from_acc['balance']:,.2f}")
    print(f"    {to_acc['name']} balance : ₹{to_acc['balance']:,.2f}")


def check_balance() -> None:
    _print_header("Account Details")
    acc = _get_account()
    if not acc:
        return

    print(f"  Account Number : {acc['number']}")
    print(f"  Holder         : {acc['name']}")
    print(f"  Type           : {acc['type']}")
    print(f"  Balance        : ₹{acc['balance']:,.2f}")
    print(f"  Opened         : {acc['created']}")


def transaction_history() -> None:
    _print_header("Transaction History")
    acc = _get_account()
    if not acc:
        return

    acc_txns = [t for t in transactions if t["account"] == acc["number"]]
    if not acc_txns:
        print("  No transactions found.")
        return

    print(f"  {'ID':<8} {'Type':<15} {'Amount':>12}  {'Date & Time'}")
    _print_separator()
    for t in acc_txns:
        sign = "-" if t["type"] in ("WITHDRAWAL", "TRANSFER_OUT") else "+"
        print(f"  {t['id']:<8} {t['type']:<15} {sign}₹{t['amount']:>10,.2f}  {t['timestamp']}")
        if t["note"]:
            print(f"  {'':8} → {t['note']}")


def apply_interest() -> None:
    """Apply a simple annual interest rate to all Savings accounts."""
    _print_header("Apply Interest (Savings Accounts)")
    rate_str = input("  Annual interest rate % (e.g. 4): ").strip()
    try:
        rate = float(rate_str) / 100
        if rate < 0:
            raise ValueError
    except ValueError:
        print("  [!] Invalid rate.")
        return

    updated = 0
    for acc in accounts.values():
        if acc["type"] == "Savings":
            interest = round(acc["balance"] * rate, 2)
            acc["balance"] += interest
            _log(acc["number"], "INTEREST", interest, f"{rate_str}% annual interest")
            updated += 1

    print(f"  ✓ Interest applied to {updated} savings account(s).")


def list_all_accounts() -> None:
    _print_header("All Accounts")
    if not accounts:
        print("  No accounts exist yet.")
        return

    print(f"  {'No.':<10} {'Name':<20} {'Type':<12} {'Balance':>14}")
    _print_separator()
    for acc in accounts.values():
        print(f"  {acc['number']:<10} {acc['name']:<20} {acc['type']:<12} ₹{acc['balance']:>12,.2f}")


def delete_account() -> None:
    _print_header("Delete Account")
    acc = _get_account()
    if not acc:
        return

    if acc["balance"] > 0:
        print(f"  [!] Cannot delete — account has ₹{acc['balance']:,.2f} balance.")
        print("      Please withdraw all funds first.")
        return

    confirm = input(f"  Delete account {acc['number']} ({acc['name']})? [yes/no]: ").strip().lower()
    if confirm == "yes":
        del accounts[acc["number"]]
        print("  ✓ Account deleted.")
    else:
        print("  Cancelled.")


# ─────────────────────────────────────────────
# Menu
# ─────────────────────────────────────────────

MENU = """
╔═══════════════════════════════════════╗
║       BANK MANAGEMENT SYSTEM         ║
╠═══════════════════════════════════════╣
║  1. Create account                   ║
║  2. Deposit                          ║
║  3. Withdraw                         ║
║  4. Transfer                         ║
║  5. Check balance / Account details  ║
║  6. Transaction history              ║
║  7. Apply interest (savings)         ║
║  8. List all accounts                ║
║  9. Delete account                   ║
║  0. Exit                             ║
╚═══════════════════════════════════════╝"""

ACTIONS = {
    "1": create_account,
    "2": deposit,
    "3": withdraw,
    "4": transfer,
    "5": check_balance,
    "6": transaction_history,
    "7": apply_interest,
    "8": list_all_accounts,
    "9": delete_account,
}


def main() -> None:
    print("\n  Welcome to Python Bank Management System")
    while True:
        print(MENU)
        choice = input("  Select option: ").strip()
        if choice == "0":
            print("\n  Thank you for banking with us. Goodbye!\n")
            break
        action = ACTIONS.get(choice)
        if action:
            print()
            action()
            print()
        else:
            print("  [!] Invalid option. Please choose 0–9.")


if __name__ == "__main__":
    main()