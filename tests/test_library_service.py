
from datetime import date

from library.models import Book, Copy, Loan


def test_create_book():
    book = Book(
        title="Python Programming",
        author="John Smith",
        isbn="9781234567890"
    )

    assert book.title == "Python Programming"
    assert book.author == "John Smith"
    assert book.isbn == "9781234567890"


def test_create_copy():
    book = Book("Python Programming", "John Smith", "12345")
    copy = Copy("C001", book)

    assert copy.copy_id == "C001"
    assert copy.is_available is True


def test_create_loan():
    book = Book("Python Programming", "John Smith", "12345")
    copy = Copy("C001", book)

    loan = Loan(
        loan_id="L001",
        copy=copy,
        borrower_name="Yash",
        due_date=date(2026, 12, 31)
    )

    assert loan.loan_id == "L001"
    assert loan.borrower_name == "Yash"
    assert loan.returned is False
