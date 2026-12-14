import os
import tempfile
import unittest

from dominos import (Customer, Database, EmptyOrder, InvalidQuantity, MenuItemNotFound, Order, OrderError,
                     write_receipt)


class DominosTests(unittest.TestCase):
    def setUp(self):
        self.db = Database(":memory:")
        self.db.load_menu_from_csv("menu.csv")
        self.customer = Customer("Asha", "9876543210", "12 MG Road, Bengaluru")

    def tearDown(self):
        self.db.close()

    def test_menu_loaded_from_csv(self):
        self.assertEqual(len(self.db.menu()), 7)
        self.assertEqual(self.db.get_item(1).name, "Margherita")

    def test_unknown_item(self):
        with self.assertRaises(MenuItemNotFound):
            self.db.get_item(999)

    def test_pricing_with_delivery_fee_and_tax(self):
        order = Order(self.customer)
        order.add(self.db.get_item(1), 1)        # 199
        self.assertEqual(order.subtotal, 199)
        self.assertEqual(order.tax, 9.95)
        self.assertEqual(order.delivery, 40)
        self.assertEqual(order.total, 248.95)

    def test_free_delivery_above_threshold(self):
        order = Order(self.customer)
        order.add(self.db.get_item(4), 2)        # 858
        self.assertEqual(order.delivery, 0)

    def test_same_item_merges_lines(self):
        order = Order(self.customer)
        order.add(self.db.get_item(1), 1)
        order.add(self.db.get_item(1), 2)
        self.assertEqual(order.lines[0][1], 3)
        self.assertEqual(len(order.lines), 1)

    def test_quantity_validation(self):
        order = Order(self.customer)
        for bad in (0, -1, 21, "2", 1.5):
            with self.assertRaises(InvalidQuantity):
                order.add(self.db.get_item(1), bad)

    def test_customer_validation(self):
        with self.assertRaises(OrderError):
            Customer("A", "12345", "Somewhere")
        with self.assertRaises(OrderError):
            Customer("", "9876543210", "Somewhere")

    def test_empty_order_rejected(self):
        with self.assertRaises(EmptyOrder):
            self.db.save_order(Order(self.customer))

    def test_order_is_persisted(self):
        order = Order(self.customer)
        order.add(self.db.get_item(2), 2)
        order.add(self.db.get_item(7), 1)
        order_id = self.db.save_order(order)
        history = self.db.orders_for_phone("9876543210")
        self.assertEqual(history[0][0], order_id)
        self.assertEqual(history[0][2], order.total)
        count = self.db.conn.execute("SELECT COUNT(*) FROM order_items WHERE order_id = ?", (order_id,)).fetchone()[0]
        self.assertEqual(count, 2)

    def test_receipt_file(self):
        order = Order(self.customer)
        order.add(self.db.get_item(1), 1)
        with tempfile.TemporaryDirectory() as folder:
            path = write_receipt(1, order, folder)
            self.assertTrue(os.path.exists(path))
            with open(path, encoding="utf-8") as f:
                self.assertIn("TOTAL", f.read())


if __name__ == "__main__":
    unittest.main()
