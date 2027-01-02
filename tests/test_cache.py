
from library.database import Database
from library.library_service import LibraryService
from library.models import Book, Copy
from library.sqlite_store import (
    SqliteBookRepository,
    SqliteCopyRepository,
    SqliteLoanRepository,
)


def test_repeated_search_uses_cache(tmp_path):
    database = Database(str(tmp_path / "cache_test.db"))
    database.initialize()

    books = SqliteBookRepository(database)
    copies = SqliteCopyRepository(database, books)
    loans = SqliteLoanRepository(database, copies)

    book = Book(
        title="Python Programming",
        author="John Smith",
        isbn="CACHE001",
    )

    books.add(book)
    copies.add(
        Copy(
            copy_id="CACHECOPY001",
            book=book,
        )
    )

    service = LibraryService(books, copies, loans)

    # Count actual database-backed list calls.
    original_list = books.list
    call_count = 0

    def counted_list():
        nonlocal call_count
        call_count += 1
        return original_list()

    books.list = counted_list

    first_result = service.search_books("python")
    second_result = service.search_books("python")

    assert first_result == second_result
    assert len(first_result) == 1

    # The database should be queried only once.
    assert call_count == 1

    # One cache miss and one cache hit.
    assert service.search_cache.stats()["misses"] == 1
    assert service.search_cache.stats()["hits"] == 1
