import unittest

from atm import authenticate, change_pin, check_balance, create_account, deposit, mini_statement, parse_amount, withdraw


class ATMTests(unittest.TestCase):
    def setUp(self):
        self.acc = create_account("Test", "1234", 5000)

    def test_pin_success_and_lockout(self):
        self.assertTrue(authenticate(self.acc, read_pin=lambda _: "1234"))
        answers = iter(["0000", "1111", "2222"])
        self.assertFalse(authenticate(self.acc, read_pin=lambda _: next(answers)))

    def test_deposit_and_balance(self):
        deposit(self.acc, 250.5)
        self.assertEqual(check_balance(self.acc), 5250.5)

    def test_withdraw_rules(self):
        withdraw(self.acc, 1000)
        self.assertEqual(self.acc["balance"], 4000)
        with self.assertRaises(ValueError):
            withdraw(self.acc, 99999)

    def test_daily_limit(self):
        rich = create_account("Rich", "1234", 100000)
        withdraw(rich, 15000)
        with self.assertRaises(ValueError):
            withdraw(rich, 6000)

    def test_amount_parsing(self):
        self.assertEqual(parse_amount("100.456"), 100.46)
        for bad in ("abc", "0", "-5"):
            with self.assertRaises(ValueError):
                parse_amount(bad)

    def test_change_pin(self):
        change_pin(self.acc, "1234", "9876")
        self.assertEqual(self.acc["pin"], "9876")
        with self.assertRaises(ValueError):
            change_pin(self.acc, "0000", "1111")
        with self.assertRaises(ValueError):
            change_pin(self.acc, "9876", "12")

    def test_statement(self):
        self.assertEqual(mini_statement(self.acc), "No transactions yet.")
        deposit(self.acc, 100)
        self.assertIn("Deposit", mini_statement(self.acc))


if __name__ == "__main__":
    unittest.main()
