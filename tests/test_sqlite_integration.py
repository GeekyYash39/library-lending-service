

import pytest

from library.database import Database
from library.library_service import (
    LibraryService,
    NoCopyAvailableError,
)
from library.models import Book, Copy
from library.sqlite_store import (
    SqliteBookRepository,
    SqliteCopyRepository,
    SqliteLoanRepository,
)


@pytest.fixture
def sqlite_service(tmp_path):
    database_path = tmp_path / "test_library.db"

    database = Database(str(database_path))
    database.initialize()

    book_repository = SqliteBookRepository(database)
    copy_repository = SqliteCopyRepository(
        database,
        book_repository,
    )
    loan_repository = SqliteLoanRepository(
        database,
        copy_repository,
    )

    service = LibraryService(
        book_repository,
        copy_repository,
        loan_repository,
    )

    return (
        service,
        book_repository,
        copy_repository,
        loan_repository,
    )


def test_sqlite_checkout_and_return_persistence(sqlite_service):
    service, books, copies, loans = sqlite_service

    book = Book(
        title="Python Programming",
        author="John Smith",
        isbn="TEST001",
    )

    books.add(book)

    copy = Copy(
        copy_id="COPY001",
        book=book,
        is_available=True,
    )

    copies.add(copy)

    loan = service.checkout("TEST001", "Test User")

    # Verify checkout was saved in SQLite.
    saved_copy = copies.get("COPY001")
    saved_loan = loans.get(loan.loan_id)

    assert saved_copy.is_available is False
    assert saved_loan is not None
    assert saved_loan.returned is False

    # Return the book.
    service.return_copy(loan.loan_id)

    # Verify return was saved in SQLite.
    returned_copy = copies.get("COPY001")
    returned_loan = loans.get(loan.loan_id)

    assert returned_copy.is_available is True
    assert returned_loan.returned is True


def test_sqlite_sold_out_book(sqlite_service):
    service, books, copies, _loans = sqlite_service

    book = Book(
        title="Java Programming",
        author="James Wilson",
        isbn="TEST002",
    )

    books.add(book)

    copy = Copy(
        copy_id="COPY002",
        book=book,
        is_available=True,
    )

    copies.add(copy)

    # First checkout should succeed.
    service.checkout("TEST002", "User One")

    # Second checkout should fail because no copies remain.
    with pytest.raises(NoCopyAvailableError):
        service.checkout("TEST002", "User Two")
