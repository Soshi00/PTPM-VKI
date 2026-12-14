import requests
from bs4 import BeautifulSoup

class ForumParser:
    """
    Парсер HTML-страницы форума.
    Умеет работать по URL или по готовому HTML-тексту (для тестов).
    """

    def __init__(self, headers=None):
        # Заголовки нужны, чтобы сайт не блокировал запрос.
        # User-Agent имитирует обычный браузер.
        self.headers = headers or {
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/120.0.0.0 Safari/537.36"
            )
        }

    def parse_page(self, url: str = None, html_content: str = None):
        # Два режима работы:
        # 1) по url — скачиваем страницу через requests;
        # 2) по html_content — берем готовый HTML (используется в тестах).
        if url:
            response = requests.get(url, headers=self.headers)
            response.raise_for_status()  # ошибка, если HTTP-статус не 200
            html = response.text
        elif html_content:
            html = html_content
        else:
            raise ValueError("Передай url или html_content")

        # Разбираем HTML с помощью BeautifulSoup и парсера lxml.
        soup = BeautifulSoup(html, "lxml")
        posts = []

        # Ищем все блоки с классом post.
        for post in soup.find_all("div", class_="post"):
            try:
                # ID поста лежит в атрибуте data-id.
                post_id = int(post.get("data-id"))

                # Имя автора — внутри span с классом username.
                name_tag = post.find("span", class_="username")

                # Текст сообщения — внутри div с классом message.
                message_tag = post.find("div", class_="message")

                # Если чего-то не нашли — пропускаем битый пост.
                if not name_tag or not message_tag:
                    continue

                name = name_tag.text.strip()

                # decode_contents() сохраняет внутреннюю HTML-разметку,
                # а не просто текст. Это важно по заданию.
                message = message_tag.decode_contents()

                posts.append({
                    "id": post_id,
                    "name": name,
                    "message": message
                })
            except (AttributeError, ValueError, TypeError):
                # Если пост битый (нет data-id или он не число) — пропускаем.
                continue

        return posts

    def save_to_db(self, parsed_data, repository):
        # Сохраняем каждый распарсенный пост через репозиторий.
        saved = 0
        for item in parsed_data:
            try:
                if repository.add(item["id"], item["name"], item["message"]):
                    saved += 1
            except Exception:
                # Например, дубликат id — просто пропускаем.
                continue
        return saved