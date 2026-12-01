import sqlite3

class TriangleDatabase:
    def __init__(self, db_name=":memory:"):
        self.conn = sqlite3.connect(db_name)
        self.cursor = self.conn.cursor()
        # Создаем таблицу
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS triangles (
                a REAL, b REAL, c REAL, 
                t_type TEXT, coords TEXT, err_msg TEXT,
                PRIMARY KEY (a, b, c)
            )
        ''')
        self.conn.commit()

    def add_record(self, a, b, c, t_type, coords, err_msg):
        try:
            self.cursor.execute(
                "INSERT INTO triangles (a, b, c, t_type, coords, err_msg) VALUES (?, ?, ?, ?, ?, ?)",
                (float(a), float(b), float(c), t_type, str(coords), err_msg)
            )
            self.conn.commit()
            return True
        except sqlite3.IntegrityError:
            return False

    def get_record(self, a, b, c):
        self.cursor.execute(
            "SELECT t_type, coords, err_msg FROM triangles WHERE a=? AND b=? AND c=?",
            (float(a), float(b), float(c))
        )
        return self.cursor.fetchone()

    def delete_record(self, a, b, c):
        self.cursor.execute(
            "DELETE FROM triangles WHERE a=? AND b=? AND c=?",
            (float(a), float(b), float(c))
        )
        self.conn.commit()