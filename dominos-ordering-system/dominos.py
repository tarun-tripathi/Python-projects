"""Domino's Ordering System.

An end-to-end food ordering workflow.

  * OOP design         - MenuItem, Customer, Order and OrderService classes
  * Exception handling - custom exceptions with clear user messages
  * File I/O           - menu loaded from menu.csv, receipts written to receipts/
  * SQL persistence    - menu, customers and orders stored in SQLite
"""
import csv
import os
import sqlite3
from dataclasses import dataclass
from datetime import datetime

DB_FILE = "dominos.db"
MENU_FILE = "menu.csv"
RECEIPT_DIR = "receipts"
GST_RATE = 0.05
DELIVERY_FEE = 40
FREE_DELIVERY_ABOVE = 500


class OrderError(Exception):
    """Base class for all ordering problems."""


class MenuItemNotFound(OrderError):
    pass


class InvalidQuantity(OrderError):
    pass


class EmptyOrder(OrderError):
    pass


@dataclass(frozen=True)
class MenuItem:
    item_id: int
    name: str
    category: str
    price: float


@dataclass
class Customer:
    name: str
    phone: str
    address: str
    customer_id: int = None

    def __post_init__(self):
        self.name = self.name.strip()
        self.phone = self.phone.strip()
        if not self.name:
            raise OrderError("Customer name is required")
        if not (self.phone.isdigit() and len(self.phone) == 10):
            raise OrderError("Phone number must be exactly 10 digits")
        if not self.address.strip():
            raise OrderError("Delivery address is required")


class Order:
    def __init__(self, customer):
        self.customer = customer
        self.lines = []          # list of (MenuItem, quantity)

    def add(self, item, quantity):
        if not isinstance(quantity, int) or not 1 <= quantity <= 20:
            raise InvalidQuantity("Quantity must be a whole number from 1 to 20")
        for index, (existing, qty) in enumerate(self.lines):
            if existing.item_id == item.item_id:
                self.lines[index] = (existing, qty + quantity)
                return
        self.lines.append((item, quantity))

    @property
    def subtotal(self):
        return round(sum(item.price * qty for item, qty in self.lines), 2)

    @property
    def tax(self):
        return round(self.subtotal * GST_RATE, 2)

    @property
    def delivery(self):
        return 0 if self.subtotal >= FREE_DELIVERY_ABOVE or not self.lines else DELIVERY_FEE

    @property
    def total(self):
        return round(self.subtotal + self.tax + self.delivery, 2)


# ------------------------------------------------------------ persistence --
class Database:
    SCHEMA = """
    CREATE TABLE IF NOT EXISTS menu (
        item_id INTEGER PRIMARY KEY, name TEXT UNIQUE NOT NULL,
        category TEXT NOT NULL, price REAL NOT NULL CHECK (price > 0));
    CREATE TABLE IF NOT EXISTS customers (
        customer_id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL,
        phone TEXT UNIQUE NOT NULL, address TEXT NOT NULL);
    CREATE TABLE IF NOT EXISTS orders (
        order_id INTEGER PRIMARY KEY AUTOINCREMENT,
        customer_id INTEGER NOT NULL REFERENCES customers(customer_id),
        placed_at TEXT NOT NULL, subtotal REAL, tax REAL, delivery REAL, total REAL);
    CREATE TABLE IF NOT EXISTS order_items (
        order_id INTEGER NOT NULL REFERENCES orders(order_id),
        item_id INTEGER NOT NULL REFERENCES menu(item_id),
        quantity INTEGER NOT NULL CHECK (quantity > 0), unit_price REAL NOT NULL);
    """

    def __init__(self, path=DB_FILE):
        self.conn = sqlite3.connect(path)
        self.conn.execute("PRAGMA foreign_keys = ON")
        self.conn.executescript(self.SCHEMA)

    def load_menu_from_csv(self, path=MENU_FILE):
        try:
            with open(path, newline="", encoding="utf-8") as f:
                rows = list(csv.DictReader(f))
        except FileNotFoundError:
            raise OrderError(f"Menu file '{path}' not found") from None
        with self.conn:
            for row in rows:
                self.conn.execute(
                    "INSERT INTO menu (name, category, price) VALUES (?, ?, ?) "
                    "ON CONFLICT(name) DO UPDATE SET category = excluded.category, price = excluded.price",
                    (row["name"], row["category"], float(row["price"])),
                )

    def menu(self):
        rows = self.conn.execute("SELECT item_id, name, category, price FROM menu ORDER BY item_id")
        return [MenuItem(*row) for row in rows]

    def get_item(self, item_id):
        row = self.conn.execute("SELECT item_id, name, category, price FROM menu WHERE item_id = ?", (item_id,)).fetchone()
        if row is None:
            raise MenuItemNotFound(f"No menu item with number {item_id}")
        return MenuItem(*row)

    def save_order(self, order):
        if not order.lines:
            raise EmptyOrder("Add at least one item before placing the order")
        customer = order.customer
        with self.conn:      # one transaction: all rows are saved or none
            self.conn.execute(
                "INSERT INTO customers (name, phone, address) VALUES (?, ?, ?) "
                "ON CONFLICT(phone) DO UPDATE SET name = excluded.name, address = excluded.address",
                (customer.name, customer.phone, customer.address),
            )
            customer.customer_id = self.conn.execute(
                "SELECT customer_id FROM customers WHERE phone = ?", (customer.phone,)
            ).fetchone()[0]
            cursor = self.conn.execute(
                "INSERT INTO orders (customer_id, placed_at, subtotal, tax, delivery, total) VALUES (?, ?, ?, ?, ?, ?)",
                (customer.customer_id, datetime.now().isoformat(timespec="seconds"),
                 order.subtotal, order.tax, order.delivery, order.total),
            )
            order_id = cursor.lastrowid
            self.conn.executemany(
                "INSERT INTO order_items (order_id, item_id, quantity, unit_price) VALUES (?, ?, ?, ?)",
                [(order_id, item.item_id, qty, item.price) for item, qty in order.lines],
            )
        return order_id

    def orders_for_phone(self, phone):
        return self.conn.execute(
            "SELECT o.order_id, o.placed_at, o.total FROM orders o "
            "JOIN customers c ON c.customer_id = o.customer_id WHERE c.phone = ? ORDER BY o.order_id",
            (phone,),
        ).fetchall()

    def close(self):
        self.conn.close()


# ---------------------------------------------------------------- receipts --
def write_receipt(order_id, order, folder=RECEIPT_DIR):
    os.makedirs(folder, exist_ok=True)
    path = os.path.join(folder, f"order_{order_id:05d}.txt")
    lines = [
        "PIZZA ORDERING SYSTEM (demo receipt)",
        f"Order #{order_id:05d}   {datetime.now():%d-%m-%Y %H:%M}",
        f"Customer: {order.customer.name}  ({order.customer.phone})",
        f"Deliver to: {order.customer.address}",
        "-" * 44,
    ]
    for item, qty in order.lines:
        lines.append(f"{item.name:<24}{qty:>3} x {item.price:>7.2f} = {item.price * qty:>8.2f}")
    lines += [
        "-" * 44,
        f"{'Subtotal':<34}{order.subtotal:>10.2f}",
        f"{'GST (5%)':<34}{order.tax:>10.2f}",
        f"{'Delivery':<34}{order.delivery:>10.2f}",
        f"{'TOTAL':<34}{order.total:>10.2f}",
    ]
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    return path


# --------------------------------------------------------------------- CLI --
def print_menu(db):
    print("\n--- MENU ---")
    current = None
    for item in db.menu():
        if item.category != current:
            current = item.category
            print(f"\n{current}")
        print(f"  {item.item_id}. {item.name:<20} Rs {item.price:>6.2f}")


def main():
    db = Database()
    db.load_menu_from_csv()
    print("Welcome to Domino's (demo)")
    try:
        customer = Customer(input("Your name: "), input("Phone (10 digits): "), input("Delivery address: "))
    except OrderError as err:
        print(f"Cannot start order: {err}")
        return
    order = Order(customer)
    while True:
        print_menu(db)
        choice = input("\nItem number to add (or 'done'): ").strip().lower()
        if choice == "done":
            break
        try:
            item = db.get_item(int(choice))
            order.add(item, int(input(f"Quantity of {item.name}: ")))
            print(f"Added. Current subtotal: Rs {order.subtotal:.2f}")
        except ValueError:
            print("Please enter numbers only.")
        except OrderError as err:
            print(f"Error: {err}")
    try:
        order_id = db.save_order(order)
    except OrderError as err:
        print(f"Order not placed: {err}")
        return
    print(f"\nOrder #{order_id:05d} placed. Total: Rs {order.total:.2f}")
    print(f"Receipt saved to {write_receipt(order_id, order)}")
    db.close()


if __name__ == "__main__":
    main()
