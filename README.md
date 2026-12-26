# Library Lending Service

A Python-based Library Lending Service developed as part of the SkillMe internship. The project manages books, copies, and borrowing operations through an in-memory data store and exposes the functionality through a REST API built using FastAPI.

## Features

- Add and manage book records.
- Manage book copies and their availability.
- Checkout books and generate loan records.
- Return borrowed books.
- Track loan details and due dates.
- Identify overdue loans.
- Search books using relevance-based ranking.
- Paginate book listings.
- Handle API errors using appropriate HTTP status codes.
- Automated unit and API testing using Pytest.

## Technologies Used

- Python 3.12
- FastAPI
- Uvicorn
- Pydantic
- Pytest
- HTTPX
- Git and GitHub

## Project Structure

```text
Library_lending_Week_1/
│
├── library/
│   ├── __init__.py
│   ├── main.py
│   ├── models.py
│   ├── store.py
│   ├── library_service.py
│   └── seed.py
│
├── tests/
│   ├── test_library.py
│   └── test_api.py
│
├── requirements.txt
├── README.md
└── .gitignore
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/GeekyYash39/library-lending-service.git
cd library-lending-service
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

### 3. Activate the virtual environment

Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

## Run the Application

Start the FastAPI development server:

```bash
uvicorn library.main:app --reload
```

The API will be available at:

`http://127.0.0.1:8000`

### Interactive API Documentation

Open the following URL in your browser:

`http://127.0.0.1:8000/docs`

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/books` | Retrieve books with pagination |
| GET | `/books/search?q=python` | Search books |
| POST | `/checkout` | Checkout a book |
| POST | `/return/{loan_id}` | Return a book |
| GET | `/loans/{loan_id}` | Retrieve loan details |

## API Usage Examples

### 1. Get Books with Pagination

```http
GET /books?page=1&page_size=10
```

Returns the first 10 books.

### 2. Search Books

```http
GET /books/search?q=python
```

Searches books by title and author using relevance-based ranking.

Search ranking:
- Exact title match: +10 points
- Title contains query: +5 points
- Author contains query: +3 points

Results are sorted by descending relevance score, with a maximum of 10 results.

### 3. Checkout a Book

```http
POST /checkout
```

Request body:

```json
{
  "isbn": "ISBN001",
  "borrower_name": "Test User"
}
```

Creates a loan with a due date 14 days from checkout.

### 4. Return a Book

```http
POST /return/{loan_id}
```

Returns the borrowed book and makes its copy available again.

### 5. Get Loan Details

```http
GET /loans/{loan_id}
```

Retrieves the details of a particular loan.

## Error Handling

The API uses appropriate HTTP status codes:

| Status Code | Meaning |
|---|---|
| 200 | Successful request |
| 404 | Book or loan not found |
| 409 | No available copies |
| 422 | Invalid request parameters |

## Testing

Run all project tests using:

```bash
python -m pytest -v
```

Run only API tests:

```bash
python -m pytest tests/test_api.py -v
```

The API test suite currently contains 10 passing tests covering checkout, book retrieval, search, error handling, and pagination.

## Sample Data

The application automatically loads 20 sample books and their copies when the application starts.

## Future Enhancements

- Database integration using SQLite or PostgreSQL.
- User authentication and authorization.
- Admin dashboard for library management.
- Advanced search and filtering.
- Deployment to a cloud platform.

## Author

**Kunwar Y Yashraj Singh**

GitHub: https://github.com/GeekyYash39