import zlib
import requests
from bs4 import BeautifulSoup


class BooksParser:
    """
    Парсер книжного каталога books.toscrape.com.
    Извлекает название, цену и ссылку, преобразует в словари
    и сохраняет в БД через DatabaseRepository.
    """

    def __init__(self, headers=None):
        # Заголовок User-Agent, чтобы сайт не блокировал запрос.
        self.headers = headers or {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                          "AppleWebKit/537.36 (KHTML, like Gecko) "
                          "Chrome/120.0.0.0 Safari/537.36"
        }

    def parse_page(self, url: str = "https://books.toscrape.com/"):
        # Скачиваем страницу по URL.
        response = requests.get(url, headers=self.headers, timeout=10)
        # Если статус 4xx/5xx — будет ошибка.
        response.raise_for_status()
        # Разбираем HTML через parse_html.
        return self.parse_html(response.text)

    def parse_html(self, html: str):
        # BeautifulSoup + lxml строят дерево DOM.
        soup = BeautifulSoup(html, "lxml")
        books = []

        # Ищем все карточки товаров.
        for card in soup.select("article.product_pod"):
            # Ссылка/название книги.
            title_tag = card.select_one("h3 a[title]")
            # Цена.
            price_tag = card.select_one("p.price_color")
            # Если карточка неполная — пропускаем.
            if not title_tag or not price_tag:
                continue

            title = title_tag["title"].strip()
            price = price_tag.get_text(strip=True)

            # Стабильный числовой ID из названия (crc32 одинаков при каждом запуске).
            book_id = zlib.crc32(title.encode("utf-8")) % 10**9

            books.append({
                "id": book_id,
                "name": title,      # для таблицы comments
                "message": price,   # цена вместо message
            })
        return books

    def save_to_db(self, books, repository):
        # Сохраняем только новые записи (проверяем по ID).
        added = 0
        for book in books:
            if repository.get_by_id(book["id"]) is None:
                repository.add(book["id"], book["name"], book["message"])
                added += 1
        return added