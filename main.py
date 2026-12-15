import argparse
import html
import webbrowser
from pathlib import Path

from src.database import DatabaseRepository
from src.parser import BooksParser


def build_report(books, source_url: str) -> str:
    """
    Собирает HTML-отчёт по распарсенным книгам.
    Экранируем данные через html.escape, чтобы не сломать разметку.
    """
    rows = ""
    for b in books:
        rows += f"""
        <tr>
            <td>{b['id']}</td>
            <td>{html.escape(b['name'])}</td>
            <td>{html.escape(b['message'])}</td>
        </tr>
        """

    return f"""<!DOCTYPE html>
<html lang="ru">
<head>
    <meta charset="utf-8">
    <title>Результат парсинга</title>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 24px; }}
        table {{ border-collapse: collapse; width: 100%; }}
        th, td {{ border: 1px solid #ccc; padding: 8px; text-align: left; }}
        th {{ background: #f2f2f2; }}
        a {{ color: #1a73e8; }}
    </style>
</head>
<body>
    <h1>Результат парсинга</h1>
    <p>Источник: <a href="{html.escape(source_url)}">{html.escape(source_url)}</a></p>
    <p>Найдено книг: {len(books)}</p>
    <table>
        <thead>
            <tr><th>ID</th><th>Название</th><th>Цена</th></tr>
        </thead>
        <tbody>
            {rows}
        </tbody>
    </table>
</body>
</html>
"""


def open_in_browser(path: Path):
    """
    Открывает локальный HTML-файл в браузере по умолчанию.
    Используем file:// URI, чтобы браузер не искал файл в интернете.
    """
    url = path.resolve().as_uri()
    print(f"Открываю в браузере: {url}")
    webbrowser.open(url)


def main(argv=None):
    parser = argparse.ArgumentParser(description="Парсер книг + отчёт в браузере")
    parser.add_argument("--url", default="https://books.toscrape.com/")
    parser.add_argument("--db", default="books.db")
    parser.add_argument(
        "--open", action="store_true",
        help="Открыть HTML-отчёт в браузере"
    )
    parser.add_argument(
        "--report", default="result.html",
        help="Имя файла отчёта"
    )
    args = parser.parse_args(argv)

    book_parser = BooksParser()
    repo = None

    try:
        # 1. Парсим страницу
        books = book_parser.parse_page(args.url)
        print(f"Найдено книг: {len(books)}")

        # 2. Сохраняем в БД
        repo = DatabaseRepository(args.db)
        added = book_parser.save_to_db(books, repo)
        print(f"Добавлено в базу: {added}")

        # 3. Генерируем HTML-отчёт
        report_path = Path(args.report)
        report_path.write_text(build_report(books, args.url), encoding="utf-8")
        print(f"Отчёт сохранён: {report_path.resolve()}")

        # 4. Переход в браузер (если передан --open)
        if args.open:
            open_in_browser(report_path)

        return 0

    except Exception as e:
        print(f"Ошибка: {e}")
        return 1

    finally:
        if repo:
            repo.close()


if __name__ == "__main__":
    raise SystemExit(main())