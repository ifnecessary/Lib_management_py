"""CSV persistence for the library: loading and saving all records."""

import csv
import os

from library.exceptions import StorageError
from library.models import Book, Loan, Member
from library.services import Library

BOOKS_FILE = "books.csv"
MEMBERS_FILE = "members.csv"
LOANS_FILE = "loans.csv"

BOOK_FIELDS = ["book_id", "title", "author", "year", "available"]
MEMBER_FIELDS = ["member_id", "name", "email", "borrowed_ids"]
LOAN_FIELDS = ["book_id", "member_id", "loan_date", "return_date"]


def _read_rows(path):
    """Return the rows of a CSV file, or an empty list if it is missing."""
    try:
        with open(path, newline="", encoding="utf-8") as handle:
            return list(csv.DictReader(handle))
    except FileNotFoundError:
        return []
    except OSError as exc:
        raise StorageError(f"Cannot read {path}: {exc}") from exc


def _write_rows(path, fieldnames, rows):
    """Write rows to a CSV file, creating its folder if needed."""
    try:
        os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
        with open(path, "w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(rows)
    except OSError as exc:
        raise StorageError(f"Cannot write {path}: {exc}") from exc


def load_library(data_dir):
    """Load all books, members, and loans from data_dir into a Library."""
    book_rows = _read_rows(os.path.join(data_dir, BOOKS_FILE))
    member_rows = _read_rows(os.path.join(data_dir, MEMBERS_FILE))
    loan_rows = _read_rows(os.path.join(data_dir, LOANS_FILE))
    try:
        books = [Book.from_row(row) for row in book_rows]
        members = [Member.from_row(row) for row in member_rows]
        loans = [Loan.from_row(row) for row in loan_rows]
    except (KeyError, ValueError, TypeError) as exc:
        raise StorageError(f"Malformed data in {data_dir}: {exc}") from exc
    return Library(books, members, loans)


def save_library(library, data_dir):
    """Write every record in the library to CSV files in data_dir."""
    _write_rows(os.path.join(data_dir, BOOKS_FILE), BOOK_FIELDS,
                [book.to_row() for book in library.books])
    _write_rows(os.path.join(data_dir, MEMBERS_FILE), MEMBER_FIELDS,
                [member.to_row() for member in library.members])
    _write_rows(os.path.join(data_dir, LOANS_FILE), LOAN_FIELDS,
                [loan.to_row() for loan in library.loans])
