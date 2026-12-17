
from datetime import date, timedelta

import pytest

from library.models import Book, Copy
from library.store import (
    BookRepository,
    CopyRepository,
    LoanRepository
)

from library.library_service import (
    LibraryService,
    NoCopyAvailableError,
    LoanNotFoundError,
    LoanAlreadyReturnedError,
    BookNotFoundError
)


def create_service():
    book_repo = BookRepository()
    copy_repo = CopyRepository()
    loan_repo = LoanRepository()

    book = Book(
        title="Python Programming",
        author="John Smith",
        isbn="12345"
    )

    copy = Copy(
        copy_id="C001",
        book=book
    )

    book_repo.add(book)
    copy_repo.add(copy)

    service = LibraryService(
        book_repo,
        copy_repo,
        loan_repo
    )

    return service, copy, loan_repo


def test_successful_checkout():
    service, copy, loan_repo = create_service()

    loan = service.checkout("12345", "Yash")

    assert loan.borrower_name == "Yash"
    assert loan.due_date == date.today() + timedelta(days=14)
    assert loan.returned is False
    assert copy.is_available is False
    assert loan_repo.get(loan.loan_id) == loan


def test_checkout_with_no_copies_available():
    service, copy, loan_repo = create_service()

    # First checkout takes the only available copy
    service.checkout("12345", "Yash")

    # Second checkout must fail
    with pytest.raises(NoCopyAvailableError):
        service.checkout("12345", "Rahul")


def test_successful_return():
    service, copy, loan_repo = create_service()

    loan = service.checkout("12345", "Yash")

    returned_loan = service.return_copy(loan.loan_id)

    assert returned_loan.returned is True
    assert copy.is_available is True


def test_return_already_returned_loan():
    service, copy, loan_repo = create_service()

    loan = service.checkout("12345", "Yash")

    service.return_copy(loan.loan_id)

    with pytest.raises(LoanAlreadyReturnedError):
        service.return_copy(loan.loan_id)


def test_return_invalid_loan():
    service, copy, loan_repo = create_service()

    with pytest.raises(LoanNotFoundError):
        service.return_copy("INVALID-ID")


def test_checkout_invalid_isbn():
    service, copy, loan_repo = create_service()

    with pytest.raises(BookNotFoundError):
        service.checkout("INVALID-ISBN", "Yash")

def test_list_overdue_loans():
    service, copy, loan_repo = create_service()

    loan = service.checkout("12345", "Yash")

    # Use a fixed date after the loan's due date
    fake_today = loan.due_date + timedelta(days=1)

    overdue = service.list_overdue(fake_today)

    assert len(overdue) == 1
    assert overdue[0].loan_id == loan.loan_id


def test_list_overdue_excludes_returned_loans():
    service, copy, loan_repo = create_service()

    loan = service.checkout("12345", "Yash")

    service.return_copy(loan.loan_id)

    fake_today = loan.due_date + timedelta(days=1)

    overdue = service.list_overdue(fake_today)

    assert len(overdue) == 0

