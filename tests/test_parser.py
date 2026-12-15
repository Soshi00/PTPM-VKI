import unittest
from pathlib import Path
from src.database import DatabaseRepository
from src.parser import BooksParser

ROOT = Path(__file__).resolve().parents[1]


class TestParser(unittest.TestCase):
    def setUp(self):
        # Парсер и HTML-фикстура (офлайн, без сети).
        self.parser = BooksParser()
        self.html = (ROOT / "tests" / "fixtures" / "books.html").read_text(encoding="utf-8")

    def test_parse_html(self):
        # Из фикстуры должно извлечься 2 книги.
        books = self.parser.parse_html(self.html)
        self.assertEqual(len(books), 2)
        self.assertEqual(books[0]["name"], "Book One")
        self.assertEqual(books[0]["message"], "£10.00")
        self.assertEqual(books[1]["name"], "Book Two")

    def test_save_to_db(self):
        # Парсим и сохраняем в :memory: БД.
        books = self.parser.parse_html(self.html)
        db = DatabaseRepository(":memory:")
        try:
            saved = self.parser.save_to_db(books, db)
            self.assertEqual(saved, 2)
            # Повторное сохранение не добавляет дубликаты.
            self.assertEqual(self.parser.save_to_db(books, db), 0)
        finally:
            db.close()

    def test_parse_empty_html(self):
        # Пустая страница — пустой список.
        self.assertEqual(self.parser.parse_html("<html><body></body></html>"), [])


if __name__ == "__main__":
    unittest.main()