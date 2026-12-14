# Banking System

An object-oriented account management application. It models savings and current accounts, processes customer transactions securely, and shows the four pillars of OOP in a small, readable codebase.

## Features

- Open savings or current accounts through a `Bank`
- Deposit, withdraw and transfer between accounts
- Savings accounts keep a minimum balance and earn monthly interest
- Current accounts allow an overdraft but charge a monthly fee
- Custom exceptions for invalid amounts and insufficient funds
- Every account keeps a transaction history

## OOP concepts demonstrated

| Concept | How it is used |
|:--|:--|
| **Encapsulation** | Balance is stored privately and exposed through a read-only property. It can only change through `deposit`, `withdraw` and `transfer`, which validate every amount. |
| **Inheritance** | `SavingsAccount` and `CurrentAccount` inherit shared behaviour from the abstract `Account` class. |
| **Polymorphism** | `withdraw` and `month_end` are called the same way on every account, but each type applies its own rules (minimum balance vs overdraft, interest vs fee). |
| **Abstraction** | `Account` is an abstract base class and cannot be instantiated directly. |

## Account rules

| | Savings | Current |
|:--|:--|:--|
| Withdrawal rule | Balance must stay at Rs 500 or more | Can go down to Rs -10,000 (overdraft) |
| Month end | Interest of 4% a year, added monthly | Fee of Rs 100 |

## Run it

```bash
python banking.py      # runs a short demo
```

## Run the tests

```bash
python -m unittest -v
```

## Project structure

```
banking.py        Account, SavingsAccount, CurrentAccount, Bank and a demo
test_banking.py   unit tests
```
