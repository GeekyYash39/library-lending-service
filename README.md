
# Library Lending Service

## Overview

A Python-based Library Lending Service that manages
books, physical copies, and borrowing records.

The application uses dataclasses, in-memory repositories,
and a separate service layer to implement library
checkout and return operations.

## Features

- Book, Copy and Loan data models.
- In-memory storage using Python dictionaries.
- Book and copy availability management.
- Book checkout with a 14-day loan period.
- Book return management.
- Custom exception handling.
- Overdue loan identification.
- Unit testing using pytest.

## Project Structure

library-lending-service/
│
├── library/
│   ├── __init__.py
│   ├── models.py
│   ├── store.py
│   └── library_service.py
│
├── tests/
│   ├── test_library_service.py
│   ├── test_store.py
│   └── test_library_operations.py
│
├── README.md
├── requirements.txt
└── .gitignore

## Technologies Used

- Python 3.12
- Dataclasses
- Pytest
- In-memory dictionaries

## Installation

Clone the repository:

git clone YOUR_GITHUB_REPOSITORY_URL

Navigate to the project:

cd Library_lending_Week_1

Create a virtual environment:

python -m venv venv

Activate on Windows:

venv\Scripts\activate

Install dependencies:

pip install -r requirements.txt

## Running Tests

Run all tests:

python -m pytest -v

## Architecture

The project follows a layered architecture:

1. Models: Defines Book, Copy and Loan.
2. Repositories: Manages in-memory data storage.
3. Service: Implements checkout, return and overdue logic.

## Storage

The application currently uses Python dictionaries.
No external database or API is required.

## Author

Kunwar Y Yashraj Singh
