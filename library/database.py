
import sqlite3


class Database:
    def __init__(self, db_path="library.db"):
        self.db_path = db_path

    def connect(self):
        connection = sqlite3.connect(
            self.db_path,
            timeout=10,
        )

        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")

        return connection

    def initialize(self):
        connection = self.connect()

        try:
            connection.executescript(
                """
                CREATE TABLE IF NOT EXISTS books (
                    isbn TEXT PRIMARY KEY,
                    title TEXT NOT NULL,
                    author TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS copies (
                    copy_id TEXT PRIMARY KEY,
                    isbn TEXT NOT NULL,
                    is_available INTEGER NOT NULL DEFAULT 1,
                    FOREIGN KEY (isbn)
                        REFERENCES books(isbn)
                );

                CREATE TABLE IF NOT EXISTS loans (
                    loan_id TEXT PRIMARY KEY,
                    copy_id TEXT NOT NULL,
                    borrower_name TEXT NOT NULL,
                    due_date TEXT NOT NULL,
                    returned INTEGER NOT NULL DEFAULT 0,
                    FOREIGN KEY (copy_id)
                        REFERENCES copies(copy_id)
                );

                CREATE INDEX IF NOT EXISTS idx_copies_isbn
                ON copies(isbn);

                CREATE INDEX IF NOT EXISTS idx_loans_copy_id
                ON loans(copy_id);
                """
            )

            connection.commit()

        finally:
            connection.close()
