
from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel

from library.library_service import (
    BookNotFoundError,
    LibraryService,
    LoanNotFoundError,
    NoCopyAvailableError,
)
from library.models import Book
from library.seed import seed_library
from library.store import (
    BookRepository,
    CopyRepository,
    LoanRepository,
)

# Create FastAPI application
app = FastAPI(
    title="Library Lending Service API",
    description="API for managing books and library loans",
    version="1.0.0",
)


# Initialize repositories
book_repository = BookRepository()
copy_repository = CopyRepository()
loan_repository = LoanRepository()


# Initialize library service
library_service = LibraryService(
    book_repository,
    copy_repository,
    loan_repository,
)
seed_library(book_repository, copy_repository)

# Request model for checkout
class CheckoutRequest(BaseModel):
    isbn: str
    borrower_name: str


# Convert Book object into dictionary
def book_to_dict(book: Book):
    return {
        "title": book.title,
        "author": book.author,
        "isbn": book.isbn,
    }


# Convert Loan object into dictionary
def loan_to_dict(loan):
    return {
        "loan_id": loan.loan_id,
        "book": book_to_dict(loan.copy.book),
        "copy_id": loan.copy.copy_id,
        "borrower_name": loan.borrower_name,
        "due_date": loan.due_date.isoformat(),
        "returned": loan.returned,
    }


# GET all books
@app.get("/books")
def get_books(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
):
    books = book_repository.list()

    start = (page - 1) * page_size
    end = start + page_size

    paginated_books = books[start:end]

    return [book_to_dict(book) for book in paginated_books]


# GET book search results
@app.get("/books/search")
def search_books(q: str):
    books = library_service.search_books(q)
    return [book_to_dict(book) for book in books]


# POST checkout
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


# POST return a book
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


# GET loan details
@app.get("/loans/{loan_id}")
def get_loan(loan_id: str):
    loan = loan_repository.get(loan_id)

    if loan is None:
        raise HTTPException(
            status_code=404,
            detail="Loan not found",
        )

    return loan_to_dict(loan)
