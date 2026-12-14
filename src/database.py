import sqlite3

class DatabaseRepository:
    def __init__(self, db_path=':memory:'):
        self.conn = sqlite3.connect(db_path)
        self.cursor = self.conn.cursor()
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS comments (
                id INTEGER PRIMARY KEY,
                name TEXT NOT NULL CHECK(length(name) <= 256),
                message TEXT NOT NULL CHECK(length(message) <= 8096)
            )
        ''')
        self.conn.commit()

    def get_by_id(self, comment_id: int):
        self.cursor.execute(
            "SELECT id, name, message FROM comments WHERE id = ?",
            (comment_id,)
        )
        row = self.cursor.fetchone()
        if row:
            return {"id": row[0], "name": row[1], "message": row[2]}
        return None

    def get_by_name(self, username: str):
        self.cursor.execute(
            "SELECT id, name, message FROM comments WHERE name = ?",
            (username,)
        )
        rows = self.cursor.fetchall()
        return [{"id": r[0], "name": r[1], "message": r[2]} for r in rows]

    def add(self, comment_id: int, username: str, message: str):
        if not isinstance(comment_id, int):
            return False
        if not isinstance(username, str) or not isinstance(message, str):
            return False
        if len(username) > 256 or len(message) > 8096:
            return False
        # При дублировании id возникнет sqlite3.IntegrityError
        self.cursor.execute(
            "INSERT INTO comments (id, name, message) VALUES (?, ?, ?)",
            (comment_id, username, message)
        )
        self.conn.commit()
        return True

    def update(self, comment_id: int, new_message: str):
        if not isinstance(new_message, str) or len(new_message) > 8096:
            return False
        self.cursor.execute(
            "UPDATE comments SET message = ? WHERE id = ?",
            (new_message, comment_id)
        )
        self.conn.commit()
        return self.cursor.rowcount > 0

    def delete(self, comment_id: int):
        self.cursor.execute(
            "DELETE FROM comments WHERE id = ?",
            (comment_id,)
        )
        self.conn.commit()
        return self.cursor.rowcount > 0