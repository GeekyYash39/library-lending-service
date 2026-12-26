
from datetime import date, timedelta
from uuid import uuid4

from library.models import Book, Loan


class NoCopyAvailableError(Exception):
    """Raised when no available copy exists for a book."""


class LoanNotFoundError(Exception):
    """Raised when the requested loan does not exist."""


class LoanAlreadyReturnedError(Exception):
    """Raised when attempting to return an already returned loan."""


class BookNotFoundError(Exception):
    """Raised when the requested book does not exist."""


class LibraryService:
    def __init__(self, book_repository, copy_repository, loan_repository):
        self.book_repository = book_repository
        self.copy_repository = copy_repository
        self.loan_repository = loan_repository

    def checkout(self, isbn: str, borrower_name: str) -> Loan:
        book = self.book_repository.get(isbn)

        if book is None:
            raise BookNotFoundError(f"Book with ISBN {isbn} not found")

        available_copy = None

        for copy in self.copy_repository.list():
            if copy.book.isbn == isbn and copy.is_available:
                available_copy = copy
                break

        if available_copy is None:
            raise NoCopyAvailableError(
                f"No available copies for ISBN {isbn}"
            )

        available_copy.is_available = False

        loan = Loan(
            loan_id=uuid4().hex,
            copy=available_copy,
            borrower_name=borrower_name,
            due_date=date.today() + timedelta(days=14)
        )

        self.loan_repository.add(loan)

        return loan

    def return_copy(self, loan_id: str) -> Loan:
        loan = self.loan_repository.get(loan_id)

        if loan is None:
            raise LoanNotFoundError(
                f"Loan with ID {loan_id} not found"
            )

        if loan.returned:
            raise LoanAlreadyReturnedError(
                f"Loan {loan_id} has already been returned"
            )

        loan.returned = True
        loan.copy.is_available = True

        return loan

    def list_overdue(self, today: date) -> list[Loan]:
        overdue_loans = []

        for loan in self.loan_repository.list():
            if loan.due_date < today and not loan.returned:
                overdue_loans.append(loan)

        return overdue_loans

    def search_books(self, query: str) -> list[Book]:
        query = query.strip().lower()

        if not query:
            return []

        results = []

        for book in self.book_repository.list():
            title = book.title.lower()
            author = book.author.lower()

            score = 0

            if title == query:
                score += 10

            if query in title:
                score += 5

            if query in author:
                score += 3

            if score > 0:
                results.append((score, book))

        results.sort(key=lambda item: item[0], reverse=True)

        return [book for score, book in results[:10]]
