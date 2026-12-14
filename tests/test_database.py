import unittest
import sys
import os
import sqlite3

# Добавляем корень проекта в sys.path, чтобы unittest видел пакет src.
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from src.database import DatabaseRepository


class TestDatabase(unittest.TestCase):
    def setUp(self):
        # Перед каждым тестом создаем новую БД в памяти.
        # Так тесты независимы друг от друга.
        self.db = DatabaseRepository(':memory:')

    # --- Тесты для add ---

    def test_add_success(self):
        # Успешное добавление.
        self.assertTrue(self.db.add(1, "Alice", "Hello"))
        self.assertIsNotNone(self.db.get_by_id(1))

    def test_add_duplicate_id_raises(self):
        # Дубликат id должен вызвать IntegrityError (PRIMARY KEY).
        self.db.add(1, "Alice", "Hello")
        with self.assertRaises(sqlite3.IntegrityError):
            self.db.add(1, "Bob", "Hi")

    def test_add_long_name(self):
        # Имя длиннее 256 символов не должно добавляться.
        self.assertFalse(self.db.add(1, "A" * 257, "Hello"))

    def test_add_long_message(self):
        # Сообщение длиннее 8096 символов не должно добавляться.
        self.assertFalse(self.db.add(1, "Alice", "B" * 8097))

    # --- Тесты для get_by_id ---

    def test_get_by_id_exists(self):
        self.db.add(1, "Alice", "Hello")
        self.assertEqual(self.db.get_by_id(1)["name"], "Alice")

    def test_get_by_id_not_exists(self):
        # Если записи нет — возвращается None.
        self.assertIsNone(self.db.get_by_id(999))

    # --- Тесты для get_by_name ---

    def test_get_by_name_exists(self):
        self.db.add(1, "Alice", "Hello")
        self.db.add(2, "Alice", "World")
        # У Alice две записи.
        self.assertEqual(len(self.db.get_by_name("Alice")), 2)

    def test_get_by_name_not_exists(self):
        # Если пользователя нет — пустой список.
        self.assertEqual(self.db.get_by_name("NoOne"), [])

    # --- Тесты для update ---

    def test_update_success(self):
        self.db.add(1, "Alice", "Hello")
        self.assertTrue(self.db.update(1, "New message"))
        self.assertEqual(self.db.get_by_id(1)["message"], "New message")

    def test_update_not_exists(self):
        # Обновление несуществующей записи возвращает False.
        self.assertFalse(self.db.update(999, "New message"))

    # --- Тесты для delete ---

    def test_delete_success(self):
        self.db.add(1, "Alice", "Hello")
        self.assertTrue(self.db.delete(1))
        self.assertIsNone(self.db.get_by_id(1))

    def test_delete_not_exists(self):
        # Удаление несуществующей записи возвращает False.
        self.assertFalse(self.db.delete(999))


if __name__ == '__main__':
    unittest.main()