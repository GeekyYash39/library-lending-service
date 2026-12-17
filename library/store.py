
from typing import Optional

from library.models import Book, Copy, Loan


class BookRepository:
    def __init__(self):
        self._books = {}

    def add(self, book: Book) -> None:
        self._books[book.isbn] = book

    def get(self, isbn: str) -> Optional[Book]:
        return self._books.get(isbn)

    def list(self) -> list[Book]:
        return list(self._books.values())


class CopyRepository:
    def __init__(self):
        self._copies = {}

    def add(self, copy: Copy) -> None:
        self._copies[copy.copy_id] = copy

    def get(self, copy_id: str) -> Optional[Copy]:
        return self._copies.get(copy_id)

    def list(self) -> list[Copy]:
        return list(self._copies.values())


class LoanRepository:
    def __init__(self):
        self._loans = {}

    def add(self, loan: Loan) -> None:
        self._loans[loan.loan_id] = loan

    def get(self, loan_id: str) -> Optional[Loan]:
        return self._loans.get(loan_id)

    def list(self) -> list[Loan]:
        return list(self._loans.values())
