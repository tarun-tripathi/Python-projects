import unittest

from banking import Account, Bank, CurrentAccount, InsufficientFundsError, InvalidAmountError, SavingsAccount


class BankingTests(unittest.TestCase):
    def test_encapsulation_balance_is_read_only(self):
        acc = SavingsAccount("A", 1000)
        with self.assertRaises(AttributeError):
            acc.balance = 1_000_000
        with self.assertRaises(AttributeError):
            acc.transactions.append(("hack", 1, 1))

    def test_inheritance(self):
        self.assertTrue(issubclass(SavingsAccount, Account))
        self.assertTrue(issubclass(CurrentAccount, Account))
        with self.assertRaises(TypeError):
            Account("abstract")

    def test_savings_minimum_balance(self):
        acc = SavingsAccount("A", 1000)
        acc.withdraw(500)
        with self.assertRaises(InsufficientFundsError):
            acc.withdraw(1)

    def test_current_overdraft(self):
        acc = CurrentAccount("B", 1000)
        acc.withdraw(11000)
        self.assertEqual(acc.balance, -10000)
        with self.assertRaises(InsufficientFundsError):
            acc.withdraw(1)

    def test_polymorphic_month_end(self):
        bank = Bank("Test")
        s = bank.open_account("savings", "A", 12000)
        c = bank.open_account("current", "B", 5000)
        bank.run_month_end()
        self.assertEqual(s.balance, 12040.0)   # 4% / 12 interest
        self.assertEqual(c.balance, 4900.0)    # fee

    def test_transfer(self):
        bank = Bank("Test")
        a = bank.open_account("savings", "A", 5000)
        b = bank.open_account("current", "B", 0)
        a.transfer(b, 1000)
        self.assertEqual((a.balance, b.balance), (4000, 1000))

    def test_invalid_amounts(self):
        acc = CurrentAccount("A")
        for bad in (0, -5, "100", True):
            with self.assertRaises(InvalidAmountError):
                acc.deposit(bad)

    def test_unique_account_numbers_and_lookup(self):
        bank = Bank("Test")
        a = bank.open_account("savings", "A")
        b = bank.open_account("savings", "B")
        self.assertNotEqual(a.number, b.number)
        self.assertIs(bank.find(a.number), a)
        with self.assertRaises(KeyError):
            bank.find(1)
        with self.assertRaises(ValueError):
            bank.open_account("gold", "C")


if __name__ == "__main__":
    unittest.main()
