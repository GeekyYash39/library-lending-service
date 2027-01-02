
from library.models import Book, Copy, Loan


class SqliteBookRepository:
    def __init__(self, database):
        self.database = database

    def add(self, book: Book) -> None:
        connection = self.database.connect()

        try:
            connection.execute(
                """
                INSERT OR REPLACE INTO books (isbn, title, author)
                VALUES (?, ?, ?)
                """,
                (book.isbn, book.title, book.author),
            )
            connection.commit()
        finally:
            connection.close()

    def get(self, isbn: str) -> Book | None:
        connection = self.database.connect()

        try:
            row = connection.execute(
                "SELECT * FROM books WHERE isbn = ?",
                (isbn,),
            ).fetchone()

            if row is None:
                return None

            return Book(
                title=row["title"],
                author=row["author"],
                isbn=row["isbn"],
            )
        finally:
            connection.close()

    def list(self) -> list[Book]:
        connection = self.database.connect()

        try:
            rows = connection.execute(
                "SELECT * FROM books"
            ).fetchall()

            return [
                Book(
                    title=row["title"],
                    author=row["author"],
                    isbn=row["isbn"],
                )
                for row in rows
            ]
        finally:
            connection.close()


class SqliteCopyRepository:
    def __init__(self, database, book_repository):
        self.database = database
        self.book_repository = book_repository

    def add(self, copy: Copy) -> None:
        connection = self.database.connect()

        try:
            connection.execute(
                """
                INSERT OR REPLACE INTO copies
                (copy_id, isbn, is_available)
                VALUES (?, ?, ?)
                """,
                (
                    copy.copy_id,
                    copy.book.isbn,
                    int(copy.is_available),
                ),
            )
            connection.commit()
        finally:
            connection.close()

    def get(self, copy_id: str) -> Copy | None:
        connection = self.database.connect()

        try:
            row = connection.execute(
                "SELECT * FROM copies WHERE copy_id = ?",
                (copy_id,),
            ).fetchone()

            if row is None:
                return None

            book = self.book_repository.get(row["isbn"])

            return Copy(
                copy_id=row["copy_id"],
                book=book,
                is_available=bool(row["is_available"]),
            )
        finally:
            connection.close()

    def list(self) -> list[Copy]:
        connection = self.database.connect()

        try:
            rows = connection.execute(
                "SELECT * FROM copies"
            ).fetchall()

            copies = []

            for row in rows:
                book = self.book_repository.get(row["isbn"])

                copies.append(
                    Copy(
                        copy_id=row["copy_id"],
                        book=book,
                        is_available=bool(row["is_available"]),
                    )
                )

            return copies
        finally:
            connection.close()
    
    def checkout_available(self, isbn: str):
        connection = self.database.connect()

        try:
            connection.execute("BEGIN IMMEDIATE")

            row = connection.execute(
                """
                SELECT copy_id
                FROM copies
                WHERE isbn = ? AND is_available = 1
                LIMIT 1
                """,
                (isbn,),
            ).fetchone()

            if row is None:
                connection.rollback()
                return None

            copy_id = row["copy_id"]

            connection.execute(
                """
                UPDATE copies
                SET is_available = 0
                WHERE copy_id = ? AND is_available = 1
                """,
                (copy_id,),
            )

            connection.commit()

            return self.get(copy_id)

        except Exception:
            connection.rollback()
            raise

        finally:
            connection.close()

    def update(self, copy: Copy) -> None:
        connection = self.database.connect()

        try:
            connection.execute(
                """
                UPDATE copies
                SET is_available = ?
                WHERE copy_id = ?
                """,
                (int(copy.is_available), copy.copy_id),
            )
            connection.commit()
        finally:
            connection.close()



class SqliteLoanRepository:
    def __init__(self, database, copy_repository):
        self.database = database
        self.copy_repository = copy_repository

    def add(self, loan: Loan) -> None:
        connection = self.database.connect()

        try:
            connection.execute(
                """
                INSERT OR REPLACE INTO loans
                (loan_id, copy_id, borrower_name, due_date, returned)
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    loan.loan_id,
                    loan.copy.copy_id,
                    loan.borrower_name,
                    loan.due_date.isoformat(),
                    int(loan.returned),
                ),
            )
            connection.commit()
        finally:
            connection.close()

    def get(self, loan_id: str) -> Loan | None:
        connection = self.database.connect()

        try:
            row = connection.execute(
                "SELECT * FROM loans WHERE loan_id = ?",
                (loan_id,),
            ).fetchone()

            if row is None:
                return None

            copy = self.copy_repository.get(row["copy_id"])

            from datetime import date

            return Loan(
                loan_id=row["loan_id"],
                copy=copy,
                borrower_name=row["borrower_name"],
                due_date=date.fromisoformat(row["due_date"]),
                returned=bool(row["returned"]),
            )
        finally:
            connection.close()

    def list(self) -> list[Loan]:
        connection = self.database.connect()

        try:
            rows = connection.execute(
                "SELECT loan_id FROM loans"
            ).fetchall()

            return [
                self.get(row["loan_id"])
                for row in rows
            ]
        finally:
            connection.close()
    
    def update(self, loan: Loan) -> None:
        connection = self.database.connect()

        try:
            connection.execute(
                """
                UPDATE loans
                SET borrower_name = ?,
                    due_date = ?,
                    returned = ?
                WHERE loan_id = ?
                """,
                (
                    loan.borrower_name,
                    loan.due_date.isoformat(),
                    int(loan.returned),
                    loan.loan_id,
                ),
            )
            connection.commit()
        finally:
            connection.close()

