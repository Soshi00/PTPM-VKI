import unittest
import sys
import os
import sqlite3

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from src.database import DatabaseRepository


class TestDatabase(unittest.TestCase):
    def setUp(self):
        self.db = DatabaseRepository(':memory:')

    # --- add ---
    def test_add_success(self):
        self.assertTrue(self.db.add(1, "Alice", "Hello"))
        self.assertIsNotNone(self.db.get_by_id(1))

    def test_add_duplicate_id_raises(self):
        self.db.add(1, "Alice", "Hello")
        with self.assertRaises(sqlite3.IntegrityError):
            self.db.add(1, "Bob", "Hi")

    def test_add_long_name(self):
        self.assertFalse(self.db.add(1, "A" * 257, "Hello"))

    def test_add_long_message(self):
        self.assertFalse(self.db.add(1, "Alice", "B" * 8097))

    # --- get_by_id ---
    def test_get_by_id_exists(self):
        self.db.add(1, "Alice", "Hello")
        self.assertEqual(self.db.get_by_id(1)["name"], "Alice")

    def test_get_by_id_not_exists(self):
        self.assertIsNone(self.db.get_by_id(999))

    # --- get_by_name ---
    def test_get_by_name_exists(self):
        self.db.add(1, "Alice", "Hello")
        self.db.add(2, "Alice", "World")
        self.assertEqual(len(self.db.get_by_name("Alice")), 2)

    def test_get_by_name_not_exists(self):
        self.assertEqual(self.db.get_by_name("NoOne"), [])

    # --- update ---
    def test_update_success(self):
        self.db.add(1, "Alice", "Hello")
        self.assertTrue(self.db.update(1, "New message"))
        self.assertEqual(self.db.get_by_id(1)["message"], "New message")

    def test_update_not_exists(self):
        self.assertFalse(self.db.update(999, "New message"))

    # --- delete ---
    def test_delete_success(self):
        self.db.add(1, "Alice", "Hello")
        self.assertTrue(self.db.delete(1))
        self.assertIsNone(self.db.get_by_id(1))

    def test_delete_not_exists(self):
        self.assertFalse(self.db.delete(999))


if __name__ == '__main__':
    unittest.main()