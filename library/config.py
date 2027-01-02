
import os

from library.database import Database
from library.sqlite_store import (
    SqliteBookRepository,
    SqliteCopyRepository,
    SqliteLoanRepository,
)
from library.store import (
    BookRepository,
    CopyRepository,
    LoanRepository,
)


def create_repositories():
    storage_backend = os.getenv(
        "STORAGE_BACKEND",
        "memory",
    ).lower()

    if storage_backend == "sqlite":
        database = Database(
            os.getenv("DATABASE_PATH", "library.db")
        )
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

        return (
            book_repository,
            copy_repository,
            loan_repository,
        )

    if storage_backend == "memory":
        return (
            BookRepository(),
            CopyRepository(),
            LoanRepository(),
        )

    raise ValueError(
        f"Unsupported storage backend: {storage_backend}"
    )
