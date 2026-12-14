import sqlite3

class DatabaseRepository:
    """
    Репозиторий для работы с SQLite.
    Принимает путь к файлу БД или ':memory:' для тестов.
    """

    def __init__(self, db_path=':memory:'):
        # Подключаемся к БД. ':memory:' — база живет в оперативной памяти,
        # удобно для тестов: быстро и не остается файлов на диске.
        self.conn = sqlite3.connect(db_path)
        self.cursor = self.conn.cursor()

        # Создаем таблицу comments, если ее еще нет.
        # id — первичный ключ (уникальный).
        # name — строка не длиннее 256 символов.
        # message — строка не длиннее 8096 символов (может содержать HTML).
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS comments (
                id INTEGER PRIMARY KEY,
                name TEXT NOT NULL CHECK(length(name) <= 256),
                message TEXT NOT NULL CHECK(length(message) <= 8096)
            )
        ''')
        self.conn.commit()

    def get_by_id(self, comment_id: int):
        # Ищем одну запись по id.
        self.cursor.execute(
            "SELECT id, name, message FROM comments WHERE id = ?",
            (comment_id,)
        )
        row = self.cursor.fetchone()

        # Если запись найдена — возвращаем словарь.
        # Если нет — None.
        if row:
            return {"id": row[0], "name": row[1], "message": row[2]}
        return None

    def get_by_name(self, username: str):
        # Ищем все записи конкретного пользователя.
        self.cursor.execute(
            "SELECT id, name, message FROM comments WHERE name = ?",
            (username,)
        )
        rows = self.cursor.fetchall()

        # Превращаем список кортежей в список словарей.
        return [{"id": r[0], "name": r[1], "message": r[2]} for r in rows]

    def add(self, comment_id: int, username: str, message: str):
        # Проверяем типы: id должен быть int, name и message — str.
        if not isinstance(comment_id, int):
            return False
        if not isinstance(username, str) or not isinstance(message, str):
            return False

        # Проверяем ограничения длины на стороне Python.
        if len(username) > 256 or len(message) > 8096:
            return False

        # Вставляем запись. Если id уже есть — SQLite выбросит IntegrityError.
        # В тестах это проверяется через assertRaises.
        self.cursor.execute(
            "INSERT INTO comments (id, name, message) VALUES (?, ?, ?)",
            (comment_id, username, message)
        )
        self.conn.commit()
        return True

    def update(self, comment_id: int, new_message: str):
        # Проверяем тип и длину нового сообщения.
        if not isinstance(new_message, str) or len(new_message) > 8096:
            return False

        # Обновляем message у записи с заданным id.
        self.cursor.execute(
            "UPDATE comments SET message = ? WHERE id = ?",
            (new_message, comment_id)
        )
        self.conn.commit()

        # rowcount > 0 — значит, запись была найдена и обновлена.
        return self.cursor.rowcount > 0

    def delete(self, comment_id: int):
        # Удаляем запись по id.
        self.cursor.execute(
            "DELETE FROM comments WHERE id = ?",
            (comment_id,)
        )
        self.conn.commit()

        # rowcount > 0 — запись существовала и была удалена.
        return self.cursor.rowcount > 0