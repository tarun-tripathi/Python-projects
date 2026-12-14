# ATM System

A modular banking simulator in Python. PIN authentication, balance checks, deposits and withdrawals, built from small reusable functions instead of one long script.

## Features

- PIN login with 3 attempts, then the card is blocked
- Check balance, deposit and withdraw with validation (no negative amounts, no overdraft)
- Daily withdrawal limit of Rs 20,000
- Mini statement of the last 5 transactions
- Change PIN (must be exactly 4 digits)

## Concepts demonstrated

- Modular design: each action is its own function (`authenticate`, `deposit`, `withdraw`, `change_pin`)
- Separation of logic from input/output, so functions take values and return results
- Dependency injection: `authenticate` accepts a `read_pin` function, which lets tests simulate typing
- Exception handling for invalid input and business-rule violations

## Run it

```bash
python atm.py
```

The demo account uses PIN `1234` and a starting balance of Rs 10,000.

## Run the tests

```bash
python -m unittest -v
```

## Project structure

```
atm.py        functions and the command-line menu
test_atm.py   unit tests
```
