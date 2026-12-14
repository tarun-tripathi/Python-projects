# Domino's Ordering System

An end-to-end food ordering workflow in Python: pick items from a menu, place an order, store everything in a SQL database and get a printed receipt.

> Educational project. It is not affiliated with or endorsed by Domino's.

## Features

- Menu loaded from `menu.csv` into a SQLite database
- Customer details validated (10-digit phone, required name and address)
- Order with quantity limits, merged duplicate lines, 5% GST and delivery fee (free above Rs 500)
- Orders, customers and order items saved to SQL tables in a single transaction
- Receipt for every order written to the `receipts/` folder
- Clear error messages instead of crashes

## Concepts demonstrated

| Concept | Where |
|:--|:--|
| **OOP design** | `MenuItem`, `Customer`, `Order` (pricing logic) and `Database` (persistence) each have one job |
| **Exception handling** | Custom exceptions: `OrderError`, `MenuItemNotFound`, `InvalidQuantity`, `EmptyOrder` |
| **File I/O** | Reads `menu.csv`, writes receipt text files |
| **SQL persistence** | Four related tables with primary and foreign keys, constraints, joins and transactions |

## Database design

```
menu(item_id, name, category, price)
customers(customer_id, name, phone, address)
orders(order_id, customer_id -> customers, placed_at, subtotal, tax, delivery, total)
order_items(order_id -> orders, item_id -> menu, quantity, unit_price)
```

Example query for a customer's order history:

```sql
SELECT o.order_id, o.placed_at, o.total
FROM orders o JOIN customers c ON c.customer_id = o.customer_id
WHERE c.phone = '9876543210'
ORDER BY o.order_id;
```

## Run it

```bash
python dominos.py
```

The database file `dominos.db` and the `receipts/` folder are created automatically.

## Run the tests

```bash
python -m unittest -v
```

## Sample receipt

```
PIZZA ORDERING SYSTEM (demo receipt)
Order #00001   14-12-2026 17:23
Customer: Asha  (9876543210)
Deliver to: 12 MG Road
--------------------------------------------
Margherita                2 x  199.00 =   398.00
Coke 500ml                3 x   60.00 =   180.00
--------------------------------------------
Subtotal                              578.00
GST (5%)                               28.90
Delivery                                0.00
TOTAL                                 606.90
```
