import unittest
import sys
import os

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from src.parser import ForumParser
from src.database import DatabaseRepository


class TestParser(unittest.TestCase):
    def setUp(self):
        self.parser = ForumParser()
        fixture_path = os.path.join(os.path.dirname(__file__), 'fixture.html')
        with open(fixture_path, 'r', encoding='utf-8') as f:
            self.html_content = f.read()

    def test_parse_page_from_html(self):
        posts = self.parser.parse_page(html_content=self.html_content)
        self.assertEqual(len(posts), 2)
        self.assertEqual(posts[0]["id"], 101)
        self.assertEqual(posts[0]["name"], "Ivan")
        self.assertIn("<b>мир</b>", posts[0]["message"])

    def test_parse_page_second_post(self):
        posts = self.parser.parse_page(html_content=self.html_content)
        self.assertEqual(posts[1]["id"], 102)
        self.assertEqual(posts[1]["name"], "Petr")

    def test_save_to_db(self):
        posts = self.parser.parse_page(html_content=self.html_content)
        db = DatabaseRepository(':memory:')
        saved = self.parser.save_to_db(posts, db)
        self.assertEqual(saved, 2)
        self.assertIsNotNone(db.get_by_id(101))
        self.assertIsNotNone(db.get_by_id(102))


if __name__ == '__main__':
    unittest.main()