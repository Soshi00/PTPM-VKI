import sqlite3


class DatabaseRepository:
    """
    Репозиторий для работы с SQLite.
    Хранит сообщения/книги в таблице comments.
    """

    def __init__(self, db_path: str):
        # Подключаемся к БД (файл или ':memory:').
        self.connection = sqlite3.connect(db_path)
        # Позволяет обращаться к столбцам по имени: row["name"].
        self.connection.row_factory = sqlite3.Row

        # Создаём таблицу, если её нет.
        # id — первичный ключ (уникальный).
        # name — строка до 256 символов.
        # message — строка до 8096 символов.
        self.connection.execute(
            """
            CREATE TABLE IF NOT EXISTS comments (
                id INTEGER PRIMARY KEY,
                name TEXT NOT NULL CHECK(length(name) <= 256),
                message TEXT NOT NULL CHECK(length(message) <= 8096)
            )
            """
        )
        self.connection.commit()

    @staticmethod
    def _check_id(comment_id):
        # Проверка: ID должен быть именно int (True/False не пройдут).
        if type(comment_id) is not int:
            raise TypeError("ID должен быть целым числом.")

    @staticmethod
    def _check_text(value, limit, field):
        # Проверка: значение должно быть строкой.
        if not isinstance(value, str):
            raise TypeError(f"{field}: ожидается строка.")
        # Проверка длины строки.
        if len(value) > limit:
            raise ValueError(f"{field}: максимум {limit} символов.")

    def add(self, comment_id: int, name: str, message: str) -> bool:
        # Валидация перед вставкой.
        self._check_id(comment_id)
        self._check_text(name, 256, "Название")
        self._check_text(message, 8096, "Цена/сообщение")

        # with connection = транзакция: либо всё применится, либо откатится.
        with self.connection:
            self.connection.execute(
                "INSERT INTO comments (id, name, message) VALUES (?, ?, ?)",
                (comment_id, name, message)
            )
        return True

    def get_by_id(self, comment_id: int):
        # Получаем одну запись по ID.
        self._check_id(comment_id)
        row = self.connection.execute(
            "SELECT id, name, message FROM comments WHERE id = ?",
            (comment_id,)
        ).fetchone()
        # Если запись есть — возвращаем словарь, иначе None.
        return dict(row) if row else None

    def get_by_name(self, username: str):
        # Получаем все записи с заданным name.
        self._check_text(username, 256, "Название")
        rows = self.connection.execute(
            "SELECT id, name, message FROM comments WHERE name = ? ORDER BY id",
            (username,)
        ).fetchall()
        return [dict(r) for r in rows]

    def update(self, comment_id: int, new_message: str) -> bool:
        # Меняем message у записи с указанным ID.
        self._check_id(comment_id)
        self._check_text(new_message, 8096, "Цена/сообщение")

        with self.connection:
            cursor = self.connection.execute(
                "UPDATE comments SET message = ? WHERE id = ?",
                (new_message, comment_id)
            )
        # rowcount > 0 означает, что запись была найдена и обновлена.
        return cursor.rowcount > 0

    def delete(self, comment_id: int) -> bool:
        # Удаляем запись по ID.
        self._check_id(comment_id)
        with self.connection:
            cursor = self.connection.execute(
                "DELETE FROM comments WHERE id = ?",
                (comment_id,)
            )
        # True, если запись существовала и была удалена.
        return cursor.rowcount > 0

    def close(self):
        # Закрываем соединение с БД.
        self.connection.close()