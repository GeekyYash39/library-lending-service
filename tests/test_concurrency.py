
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier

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


def test_two_concurrent_checkouts_for_last_copy(tmp_path):
    # Create a real temporary SQLite database.
    database = Database(str(tmp_path / "concurrency_test.db"))
    database.initialize()

    books = SqliteBookRepository(database)
    copies = SqliteCopyRepository(database, books)
    loans = SqliteLoanRepository(database, copies)

    service = LibraryService(books, copies, loans)

    # Add one book with exactly one available copy.
    book = Book(
        title="Python Programming",
        author="John Smith",
        isbn="RACE001",
    )

    books.add(book)

    copies.add(
        Copy(
            copy_id="RACECOPY001",
            book=book,
            is_available=True,
        )
    )

    # Make both threads start checkout together.
    start_barrier = Barrier(2)

    def attempt_checkout(borrower):
        start_barrier.wait()

        try:
            loan = service.checkout("RACE001", borrower)
            return ("success", loan.loan_id)

        except NoCopyAvailableError:
            return ("failed", None)

    # Run two checkout attempts simultaneously.
    with ThreadPoolExecutor(max_workers=2) as executor:
        future_one = executor.submit(
            attempt_checkout,
            "User One",
        )

        future_two = executor.submit(
            attempt_checkout,
            "User Two",
        )

        results = [
            future_one.result(),
            future_two.result(),
        ]

    successes = [
        result for result in results
        if result[0] == "success"
    ]

    failures = [
        result for result in results
        if result[0] == "failed"
    ]

    # Exactly one checkout must succeed.
    assert len(successes) == 1

    # Exactly one checkout must fail.
    assert len(failures) == 1

    # Only one loan must exist in SQLite.
    assert len(loans.list()) == 1

    # The only copy must now be unavailable.
    assert copies.get("RACECOPY001").is_available is False
