import sqlite3
import unittest
from src.database import DatabaseRepository


class TestDatabase(unittest.TestCase):
    def setUp(self):
        # Перед каждым тестом — новая БД в оперативной памяти.
        self.db = DatabaseRepository(":memory:")

    def tearDown(self):
        # После теста закрываем соединение.
        self.db.close()

    # --- add ---
    def test_add_success(self):
        # Успешное добавление.
        self.assertTrue(self.db.add(1, "Book A", "£10"))
        self.assertIsNotNone(self.db.get_by_id(1))

    def test_add_duplicate_id(self):
        # Повторный ID должен вызвать IntegrityError.
        self.db.add(1, "Book A", "£10")
        with self.assertRaises(sqlite3.IntegrityError):
            self.db.add(1, "Book B", "£20")

    def test_add_long_name(self):
        # Имя длиннее 256 символов — ошибка ValueError.
        with self.assertRaises(ValueError):
            self.db.add(1, "A" * 257, "£10")

    def test_add_wrong_type(self):
        # Неверный тип ID — TypeError.
        with self.assertRaises(TypeError):
            self.db.add("1", "Book", "£10")

    # --- get_by_id ---
    def test_get_by_id_exists(self):
        self.db.add(1, "Book A", "£10")
        self.assertEqual(self.db.get_by_id(1)["name"], "Book A")

    def test_get_by_id_not_exists(self):
        # Если записи нет — None.
        self.assertIsNone(self.db.get_by_id(999))

    # --- get_by_name ---
    def test_get_by_name_exists(self):
        self.db.add(1, "Book A", "£10")
        self.db.add(2, "Book A", "£20")
        self.assertEqual(len(self.db.get_by_name("Book A")), 2)

    def test_get_by_name_not_exists(self):
        # Неизвестное имя — пустой список.
        self.assertEqual(self.db.get_by_name("NoBook"), [])

    # --- update ---
    def test_update_success(self):
        self.db.add(1, "Book A", "£10")
        self.assertTrue(self.db.update(1, "£15"))
        self.assertEqual(self.db.get_by_id(1)["message"], "£15")

    def test_update_not_exists(self):
        # Обновление несуществующей записи — False.
        self.assertFalse(self.db.update(999, "£15"))

    # --- delete ---
    def test_delete_success(self):
        self.db.add(1, "Book A", "£10")
        self.assertTrue(self.db.delete(1))
        self.assertIsNone(self.db.get_by_id(1))

    def test_delete_not_exists(self):
        # Удаление несуществующей записи — False.
        self.assertFalse(self.db.delete(999))


if __name__ == "__main__":
    unittest.main()