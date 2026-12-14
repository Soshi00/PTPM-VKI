import requests
from bs4 import BeautifulSoup

class ForumParser:
    def __init__(self, headers=None):
        self.headers = headers or {
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/120.0.0.0 Safari/537.36"
            )
        }

    def parse_page(self, url: str = None, html_content: str = None):
        if url:
            response = requests.get(url, headers=self.headers)
            response.raise_for_status()
            html = response.text
        elif html_content:
            html = html_content
        else:
            raise ValueError("Передай url или html_content")

        soup = BeautifulSoup(html, "lxml")
        posts = []

        for post in soup.find_all("div", class_="post"):
            try:
                post_id = int(post.get("data-id"))
                name_tag = post.find("span", class_="username")
                message_tag = post.find("div", class_="message")
                if not name_tag or not message_tag:
                    continue
                name = name_tag.text.strip()
                message = message_tag.decode_contents()
                posts.append({
                    "id": post_id,
                    "name": name,
                    "message": message
                })
            except (AttributeError, ValueError, TypeError):
                continue

        return posts

    def save_to_db(self, parsed_data, repository):
        saved = 0
        for item in parsed_data:
            try:
                if repository.add(item["id"], item["name"], item["message"]):
                    saved += 1
            except Exception:
                continue
        return saved