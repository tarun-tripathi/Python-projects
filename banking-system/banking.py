"""Banking System.

An object-oriented account management application.

  * Encapsulation  - balances are private and only change through methods
  * Inheritance    - SavingsAccount and CurrentAccount extend Account
  * Polymorphism   - each account type applies its own withdrawal rules and
                     month-end processing behind the same method names
"""
from abc import ABC, abstractmethod
from itertools import count


class InsufficientFundsError(Exception):
    """Raised when a withdrawal would break an account's rules."""


class InvalidAmountError(ValueError):
    """Raised for zero, negative or non-numeric amounts."""


class Account(ABC):
    _numbers = count(1001)

    def __init__(self, owner, opening_balance=0.0):
        self.owner = owner
        self.number = next(Account._numbers)
        self._balance = 0.0          # private by convention: use the methods
        self._transactions = []
        if opening_balance:
            self.deposit(opening_balance)

    # -- encapsulated state
    @property
    def balance(self):
        return round(self._balance, 2)

    @property
    def transactions(self):
        return tuple(self._transactions)     # read-only view

    @staticmethod
    def _check_amount(amount):
        if isinstance(amount, bool) or not isinstance(amount, (int, float)) or amount <= 0:
            raise InvalidAmountError("Amount must be a positive number")

    def _record(self, kind, amount):
        self._transactions.append((kind, round(amount, 2), self.balance))

    # -- shared behaviour
    def deposit(self, amount):
        self._check_amount(amount)
        self._balance += amount
        self._record("deposit", amount)

    def withdraw(self, amount):
        self._check_amount(amount)
        if not self._can_withdraw(amount):
            raise InsufficientFundsError(f"{self.kind} {self.number}: cannot withdraw {amount:,.2f}")
        self._balance -= amount
        self._record("withdrawal", amount)

    def transfer(self, other, amount):
        self.withdraw(amount)
        other.deposit(amount)

    # -- polymorphic behaviour, each subclass decides
    @property
    @abstractmethod
    def kind(self):
        ...

    @abstractmethod
    def _can_withdraw(self, amount):
        ...

    @abstractmethod
    def month_end(self):
        """Apply this account type's monthly interest or fees."""

    def __str__(self):
        return f"{self.kind} #{self.number} | {self.owner} | Rs {self.balance:,.2f}"


class SavingsAccount(Account):
    MIN_BALANCE = 500
    MONTHLY_INTEREST = 0.04 / 12

    @property
    def kind(self):
        return "Savings"

    def _can_withdraw(self, amount):
        return self._balance - amount >= self.MIN_BALANCE

    def month_end(self):
        interest = self._balance * self.MONTHLY_INTEREST
        self._balance += interest
        self._record("interest", interest)


class CurrentAccount(Account):
    OVERDRAFT_LIMIT = 10000
    MONTHLY_FEE = 100

    @property
    def kind(self):
        return "Current"

    def _can_withdraw(self, amount):
        return self._balance - amount >= -self.OVERDRAFT_LIMIT

    def month_end(self):
        self._balance -= self.MONTHLY_FEE
        self._record("fee", self.MONTHLY_FEE)


class Bank:
    def __init__(self, name):
        self.name = name
        self._accounts = {}

    def open_account(self, kind, owner, opening_balance=0.0):
        types = {"savings": SavingsAccount, "current": CurrentAccount}
        try:
            account = types[kind.lower()](owner, opening_balance)
        except KeyError:
            raise ValueError("Account type must be 'savings' or 'current'") from None
        self._accounts[account.number] = account
        return account

    def find(self, number):
        try:
            return self._accounts[number]
        except KeyError:
            raise KeyError(f"No account with number {number}") from None

    def run_month_end(self):
        for account in self._accounts.values():
            account.month_end()    # polymorphism: same call, different behaviour

    def net_position(self):
        return round(sum(a.balance for a in self._accounts.values()), 2)


def demo():
    bank = Bank("Demo Bank")
    asha = bank.open_account("savings", "Asha", 10000)
    ravi = bank.open_account("current", "Ravi", 2000)
    print(asha, ravi, sep="\n")

    asha.transfer(ravi, 3000)
    print("\nAfter Asha transfers Rs 3,000 to Ravi:")
    print(asha, ravi, sep="\n")

    try:
        asha.withdraw(7000)
    except InsufficientFundsError as err:
        print(f"\nBlocked: {err}")

    ravi.withdraw(14000)
    print(f"\nRavi uses the overdraft: {ravi}")

    bank.run_month_end()
    print("\nAfter month-end processing (interest vs. fee):")
    print(asha, ravi, sep="\n")
    print(f"\nNet position across all accounts: Rs {bank.net_position():,.2f}")


if __name__ == "__main__":
    demo()
