
from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel

from library.config import create_repositories
from library.library_service import (
    BookNotFoundError,
    LibraryService,
    LoanNotFoundError,
    NoCopyAvailableError,
)
from library.models import Book
from library.seed import seed_library

# --------------------------------------------------
# 1. Create FastAPI application
# --------------------------------------------------

app = FastAPI(
    title="Library Lending Service API",
    description="API for managing books, copies and library loans",
    version="3.0.0",
)


# --------------------------------------------------
# 2. Initialize repositories using configuration
# --------------------------------------------------

book_repository, copy_repository, loan_repository = (
    create_repositories()
)


# --------------------------------------------------
# 3. Initialize LibraryService
# --------------------------------------------------

library_service = LibraryService(
    book_repository,
    copy_repository,
    loan_repository,
)


# --------------------------------------------------
# 4. Seed sample books only when database is empty
# --------------------------------------------------

if not book_repository.list():
    seed_library(
        book_repository,
        copy_repository,
    )


# --------------------------------------------------
# 5. Request model for checkout
# --------------------------------------------------

class CheckoutRequest(BaseModel):
    isbn: str
    borrower_name: str


# --------------------------------------------------
# 6. Convert Book object into dictionary
# --------------------------------------------------

def book_to_dict(book: Book):
    return {
        "title": book.title,
        "author": book.author,
        "isbn": book.isbn,
    }


# --------------------------------------------------
# 7. Convert Loan object into dictionary
# --------------------------------------------------

def loan_to_dict(loan):
    return {
        "loan_id": loan.loan_id,
        "book": book_to_dict(loan.copy.book),
        "copy_id": loan.copy.copy_id,
        "borrower_name": loan.borrower_name,
        "due_date": loan.due_date.isoformat(),
        "returned": loan.returned,
    }


# --------------------------------------------------
# 8. GET all books with pagination
# --------------------------------------------------

@app.get("/books")
def get_books(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
):
    books = book_repository.list()

    start = (page - 1) * page_size
    end = start + page_size

    paginated_books = books[start:end]

    return [
        book_to_dict(book)
        for book in paginated_books
    ]


# --------------------------------------------------
# 9. GET book search results
# --------------------------------------------------

@app.get("/books/search")
def search_books(q: str):
    books = library_service.search_books(q)

    return [
        book_to_dict(book)
        for book in books
    ]


# --------------------------------------------------
# 10. POST checkout
# --------------------------------------------------

@app.post("/checkout")
def checkout_book(request: CheckoutRequest):
    try:
        loan = library_service.checkout(
            request.isbn,
            request.borrower_name,
        )

        return loan_to_dict(loan)

    except NoCopyAvailableError as error:
        raise HTTPException(
            status_code=409,
            detail=str(error),
        ) from error

    except BookNotFoundError as error:
        raise HTTPException(
            status_code=404,
            detail=str(error),
        ) from error


# --------------------------------------------------
# 11. POST return a book
# --------------------------------------------------

@app.post("/return/{loan_id}")
def return_book(loan_id: str):
    try:
        loan = library_service.return_copy(loan_id)

        return loan_to_dict(loan)

    except LoanNotFoundError as error:
        raise HTTPException(
            status_code=404,
            detail=str(error),
        ) from error


# --------------------------------------------------
# 12. GET loan details
# --------------------------------------------------

@app.get("/loans/{loan_id}")
def get_loan(loan_id: str):
    loan = loan_repository.get(loan_id)

    if loan is None:
        raise HTTPException(
            status_code=404,
            detail="Loan not found",
        )

    return loan_to_dict(loan)
