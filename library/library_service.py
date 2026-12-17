
from datetime import date, timedelta
from uuid import uuid4

from library.models import Loan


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
        # Find the requested book
        book = self.book_repository.get(isbn)

        if book is None:
            raise BookNotFoundError(f"Book with ISBN {isbn} not found")

        # Find an available copy belonging to this book
        available_copy = None

        for copy in self.copy_repository.list():
            if copy.book.isbn == isbn and copy.is_available:
                available_copy = copy
                break

        if available_copy is None:
            raise NoCopyAvailableError(
                f"No available copies for ISBN {isbn}"
            )

        # Mark the copy as unavailable
        available_copy.is_available = False

        # Create a loan with a 14-day due date
        loan = Loan(
            loan_id=uuid4().hex,
            copy=available_copy,
            borrower_name=borrower_name,
            due_date=date.today() + timedelta(days=14)
        )

        self.loan_repository.add(loan)

        return loan

    def return_copy(self, loan_id: str) -> Loan:
        # Find the loan
        loan = self.loan_repository.get(loan_id)

        if loan is None:
            raise LoanNotFoundError(
                f"Loan with ID {loan_id} not found"
            )

        # Prevent returning an already returned loan
        if loan.returned:
            raise LoanAlreadyReturnedError(
                f"Loan {loan_id} has already been returned"
            )

        # Update loan and copy status
        loan.returned = True
        loan.copy.is_available = True

        return loan

    def list_overdue(self, today: date) -> list[Loan]:
        """
        Return all loans whose due date has passed
        and which have not yet been returned.
        """
        overdue_loans = []

        for loan in self.loan_repository.list():
            if loan.due_date < today and not loan.returned:
                overdue_loans.append(loan)

        return overdue_loans
