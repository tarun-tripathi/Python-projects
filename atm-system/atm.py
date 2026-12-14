"""ATM System.

A modular banking simulator. Every operation is a small reusable function
that works on an account dictionary, so the logic can be tested without a
keyboard.
"""

MAX_PIN_ATTEMPTS = 3
DAILY_WITHDRAWAL_LIMIT = 20000


def create_account(name, pin, balance=0.0):
    return {"name": name, "pin": str(pin), "balance": float(balance), "withdrawn_today": 0.0, "history": []}


def authenticate(account, read_pin=input, max_attempts=MAX_PIN_ATTEMPTS):
    """Ask for the PIN up to max_attempts times. Return True if it matches."""
    for attempt in range(1, max_attempts + 1):
        if read_pin("Enter your 4-digit PIN: ").strip() == account["pin"]:
            return True
        remaining = max_attempts - attempt
        if remaining:
            print(f"Incorrect PIN. {remaining} attempt(s) left.")
    print("Too many wrong attempts. Card blocked.")
    return False


def parse_amount(text):
    try:
        amount = float(text)
    except ValueError:
        raise ValueError("Please enter a valid number") from None
    if amount <= 0:
        raise ValueError("Amount must be greater than zero")
    return round(amount, 2)


def check_balance(account):
    return account["balance"]


def deposit(account, amount):
    account["balance"] += amount
    account["history"].append(("Deposit", amount, account["balance"]))
    return account["balance"]


def withdraw(account, amount):
    if amount > account["balance"]:
        raise ValueError("Insufficient balance")
    if account["withdrawn_today"] + amount > DAILY_WITHDRAWAL_LIMIT:
        raise ValueError(f"Daily limit of Rs {DAILY_WITHDRAWAL_LIMIT:,} exceeded")
    account["balance"] -= amount
    account["withdrawn_today"] += amount
    account["history"].append(("Withdrawal", amount, account["balance"]))
    return account["balance"]


def change_pin(account, old_pin, new_pin):
    if old_pin != account["pin"]:
        raise ValueError("Current PIN is incorrect")
    if not (new_pin.isdigit() and len(new_pin) == 4):
        raise ValueError("New PIN must be exactly 4 digits")
    account["pin"] = new_pin


def mini_statement(account, last=5):
    rows = account["history"][-last:]
    if not rows:
        return "No transactions yet."
    return "\n".join(f"{kind:<11} Rs {amount:>10,.2f}   Balance Rs {balance:>10,.2f}" for kind, amount, balance in rows)


def main():
    account = create_account("Demo User", "1234", 10000)
    print("Welcome to the ATM (demo PIN is 1234)")
    if not authenticate(account):
        return
    while True:
        print("\n1. Check balance\n2. Deposit\n3. Withdraw\n4. Mini statement\n5. Change PIN\n6. Exit")
        choice = input("Choose: ").strip()
        try:
            if choice == "1":
                print(f"Balance: Rs {check_balance(account):,.2f}")
            elif choice == "2":
                print(f"New balance: Rs {deposit(account, parse_amount(input('Amount: '))):,.2f}")
            elif choice == "3":
                print(f"New balance: Rs {withdraw(account, parse_amount(input('Amount: '))):,.2f}")
            elif choice == "4":
                print(mini_statement(account))
            elif choice == "5":
                change_pin(account, input("Current PIN: ").strip(), input("New PIN: ").strip())
                print("PIN changed.")
            elif choice == "6":
                print("Thank you. Please take your card.")
                break
            else:
                print("Invalid option.")
        except ValueError as err:
            print(f"Error: {err}")


if __name__ == "__main__":
    main()
