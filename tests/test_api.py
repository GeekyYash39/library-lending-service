
import pytest
from fastapi.testclient import TestClient

from library.main import (
    app,
    book_repository,
    copy_repository,
    loan_repository,
)
from library.seed import seed_library


@pytest.fixture(autouse=True)
def reset_library():
    """Reset the library data before every test."""
    book_repository._books.clear()
    copy_repository._copies.clear()
    loan_repository._loans.clear()

    seed_library(book_repository, copy_repository)


client = TestClient(app)

def test_get_first_page():
    response = client.get("/books?page=1&page_size=10")

    assert response.status_code == 200
    assert len(response.json()) == 10


def test_get_second_page():
    response = client.get("/books?page=2&page_size=10")

    assert response.status_code == 200
    assert len(response.json()) == 10


def test_invalid_page_number():
    response = client.get("/books?page=0")

    assert response.status_code == 422


def test_invalid_page_size():
    response = client.get("/books?page_size=101")

    assert response.status_code == 422


def test_checkout_success():
    response = client.post(
        "/checkout",
        json={
            "isbn": "ISBN001",
            "borrower_name": "Test User",
        },
    )

    assert response.status_code == 200
    assert response.json()["borrower_name"] == "Test User"
    assert response.json()["returned"] is False


def test_checkout_no_available_copy():
    client.post(
        "/checkout",
        json={
            "isbn": "ISBN001",
            "borrower_name": "User One",
        },
    )

    response = client.post(
        "/checkout",
        json={
            "isbn": "ISBN001",
            "borrower_name": "User Two",
        },
    )

    assert response.status_code == 409
    assert "No available copies" in response.json()["detail"]


def test_unknown_loan_returns_404():
    response = client.post("/return/UNKNOWN123")

    assert response.status_code == 404


def test_search_exact_title_first():
    response = client.get(
        "/books/search?q=Python Programming"
    )

    assert response.status_code == 200

    books = response.json()

    assert books[0]["title"] == "Python Programming"


def test_common_word_returns_multiple_books():
    response = client.get("/books/search?q=Python")

    assert response.status_code == 200
    assert len(response.json()) > 1


def test_search_empty_result():
    response = client.get(
        "/books/search?q=UnknownBook"
    )

    assert response.status_code == 200
    assert response.json() == []
