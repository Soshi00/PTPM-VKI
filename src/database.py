import sqlite3

class TriangleDatabase:
    def __init__(self, db_name=":memory:"):
        self.conn = sqlite3.connect(db_name)
        self.cursor = self.conn.cursor()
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
            a_f, b_f, c_f = float(a), float(b), float(c)
            self.cursor.execute(
                "INSERT INTO triangles (a, b, c, t_type, coords, err_msg) VALUES (?, ?, ?, ?, ?, ?)",
                (a_f, b_f, c_f, t_type, str(coords), err_msg)
            )
            self.conn.commit()
            return True
        except (sqlite3.IntegrityError, ValueError):
            # Если ввели буквы, не сохраняем в БД, просто возвращаем False
            return False

    def get_record(self, a, b, c):
        try:
            a_f, b_f, c_f = float(a), float(b), float(c)
            self.cursor.execute(
                "SELECT t_type, coords, err_msg FROM triangles WHERE a=? AND b=? AND c=?",
                (a_f, b_f, c_f)
            )
            return self.cursor.fetchone()
        except ValueError:
            # Если это не числа, значит в БД такого точно нет
            return None

    def delete_record(self, a, b, c):
        try:
            a_f, b_f, c_f = float(a), float(b), float(c)
            self.cursor.execute(
                "DELETE FROM triangles WHERE a=? AND b=? AND c=?",
                (a_f, b_f, c_f)
            )
            self.conn.commit()
        except ValueError:
            pass