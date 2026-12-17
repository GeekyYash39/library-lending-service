
from datetime import date

from library.models import Book, Copy, Loan
from library.store import (
    BookRepository,
    CopyRepository,
    LoanRepository
)


def test_book_repository():
    repo = BookRepository()
    book = Book("Python", "John", "12345")

    repo.add(book)

    assert repo.get("12345") == book
    assert len(repo.list()) == 1


def test_copy_repository():
    repo = CopyRepository()
    book = Book("Python", "John", "12345")
    copy = Copy("C001", book)

    repo.add(copy)

    assert repo.get("C001") == copy
    assert len(repo.list()) == 1


def test_loan_repository():
    repo = LoanRepository()
    book = Book("Python", "John", "12345")
    copy = Copy("C001", book)

    loan = Loan(
        "L001",
        copy,
        "Yash",
        date(2027, 1, 1)
    )

    repo.add(loan)

    assert repo.get("L001") == loan
    assert len(repo.list()) == 1

def test_book_repository_missing_book():
    repo = BookRepository()

    assert repo.get("UNKNOWN") is None
    assert repo.list() == []


def test_copy_repository_missing_copy():
    repo = CopyRepository()

    assert repo.get("UNKNOWN") is None
    assert repo.list() == []


def test_loan_repository_missing_loan():
    repo = LoanRepository()

    assert repo.get("UNKNOWN") is None
    assert repo.list() == []

