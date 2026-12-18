"""Unit tests for models, services, and storage."""

import os
import tempfile
import unittest
from datetime import date

from library.exceptions import (
    BookUnavailableError,
    LoanLimitError,
    NoActiveLoanError,
    RecordNotFoundError,
    StorageError,
)
from library.models import MAX_LOANS, Book, Member
from library.services import Library
from library.storage import load_library, save_library


def make_library():
    """Build a small library used by several tests."""
    books = [
        Book("B1", "Dune", "Frank Herbert", 1965),
        Book("B2", "Clean Code", "Robert C. Martin", 2008),
        Book("B3", "The Hobbit", "J.R.R. Tolkien", 1937),
        Book("B4", "Emma", "Jane Austen", 1815),
    ]
    members = [Member("M1", "Alice", "alice@example.com")]
    return Library(books, members)


class TestBook(unittest.TestCase):
    """Tests for the Book model."""

    def test_check_out_and_in(self):
        book = Book("B1", "Dune", "Frank Herbert", 1965)
        self.assertTrue(book.is_available())
        book.check_out()
        self.assertFalse(book.is_available())
        book.check_in()
        self.assertTrue(book.is_available())

    def test_empty_title_rejected(self):
        with self.assertRaises(ValueError):
            Book("B1", "   ", "Author", 2000)

    def test_row_round_trip(self):
        book = Book("B1", "Dune", "Frank Herbert", 1965, available=False)
        restored = Book.from_row(book.to_row())
        self.assertEqual(restored.book_id, "B1")
        self.assertFalse(restored.is_available())


class TestMember(unittest.TestCase):
    """Tests for the Member model."""

    def test_loan_limit_check(self):
        member = Member("M1", "Alice", "a@example.com")
        for i in range(MAX_LOANS):
            self.assertTrue(member.can_borrow())
            member.add_loan(f"B{i}")
        self.assertFalse(member.can_borrow())

    def test_borrowed_ids_round_trip(self):
        member = Member("M1", "Alice", "a@example.com", ["B1", "B2"])
        restored = Member.from_row(member.to_row())
        self.assertEqual(restored.borrowed_ids, ["B1", "B2"])


class TestLibrary(unittest.TestCase):
    """Tests for the Library service."""

    def test_borrow_then_return(self):
        library = make_library()
        library.borrow_book("B1", "M1", date(2026, 1, 1))
        self.assertFalse(library.find_book("B1").is_available())
        self.assertEqual(len(library.active_loans()), 1)

        library.return_book("B1", "M1", date(2026, 1, 15))
        self.assertTrue(library.find_book("B1").is_available())
        self.assertEqual(library.active_loans(), [])
        self.assertEqual(library.loans[0].days_on_loan(), 14)

    def test_cannot_borrow_checked_out_book(self):
        library = make_library()
        library.add_member(Member("M2", "Bob", "b@example.com"))
        library.borrow_book("B1", "M1")
        with self.assertRaises(BookUnavailableError):
            library.borrow_book("B1", "M2")

    def test_loan_limit_enforced(self):
        library = make_library()
        for book_id in ["B1", "B2", "B3"]:
            library.borrow_book(book_id, "M1")
        with self.assertRaises(LoanLimitError):
            library.borrow_book("B4", "M1")

    def test_unknown_ids_raise(self):
        library = make_library()
        with self.assertRaises(RecordNotFoundError):
            library.borrow_book("X9", "M1")
        with self.assertRaises(RecordNotFoundError):
            library.borrow_book("B1", "M9")

    def test_return_without_loan_raises(self):
        library = make_library()
        with self.assertRaises(NoActiveLoanError):
            library.return_book("B1", "M1")

    def test_failed_borrow_changes_nothing(self):
        library = make_library()
        library.borrow_book("B1", "M1")
        with self.assertRaises(BookUnavailableError):
            library.borrow_book("B1", "M1")
        self.assertEqual(library.find_member("M1").borrowed_ids, ["B1"])

    def test_search_is_case_insensitive(self):
        library = make_library()
        results = library.search_books("TOLKIEN")
        self.assertEqual([b.title for b in results], ["The Hobbit"])


class TestStorage(unittest.TestCase):
    """Tests for CSV save and load."""

    def test_save_and_load_round_trip(self):
        library = make_library()
        library.borrow_book("B2", "M1", date(2026, 3, 1))
        with tempfile.TemporaryDirectory() as folder:
            save_library(library, folder)
            restored = load_library(folder)
        self.assertEqual(len(restored.books), 4)
        self.assertEqual(restored.find_member("M1").borrowed_ids, ["B2"])
        self.assertEqual(len(restored.active_loans()), 1)

    def test_missing_folder_loads_empty_library(self):
        with tempfile.TemporaryDirectory() as folder:
            library = load_library(os.path.join(folder, "nothing"))
        self.assertEqual(library.books, [])

    def test_malformed_file_raises_storage_error(self):
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "books.csv")
            with open(path, "w", encoding="utf-8") as handle:
                handle.write("book_id,title\nB1,Dune\n")
            with self.assertRaises(StorageError):
                load_library(folder)


if __name__ == "__main__":
    unittest.main()
