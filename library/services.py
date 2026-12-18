"""Business logic for the library: the Library class."""

from datetime import date

from library.exceptions import (
    BookUnavailableError,
    DuplicateRecordError,
    LoanLimitError,
    NoActiveLoanError,
    RecordNotFoundError,
)
from library.models import MAX_LOANS, Loan


class Library:
    """Coordinates books, members, and loans."""

    def __init__(self, books=(), members=(), loans=()):
        """Create a library from existing records."""
        self._books = {book.book_id: book for book in books}
        self._members = {member.member_id: member for member in members}
        self._loans = list(loans)

    @property
    def books(self):
        """Return all books sorted by ID."""
        return sorted(self._books.values(), key=lambda b: b.book_id)

    @property
    def members(self):
        """Return all members sorted by ID."""
        return sorted(self._members.values(), key=lambda m: m.member_id)

    @property
    def loans(self):
        """Return a copy of the full loan history."""
        return list(self._loans)

    def add_book(self, book):
        """Add a new book. Raises DuplicateRecordError if the ID exists."""
        if book.book_id in self._books:
            raise DuplicateRecordError(
                f"A book with ID {book.book_id} already exists.")
        self._books[book.book_id] = book

    def add_member(self, member):
        """Add a new member. Raises DuplicateRecordError if the ID exists."""
        if member.member_id in self._members:
            raise DuplicateRecordError(
                f"A member with ID {member.member_id} already exists.")
        self._members[member.member_id] = member

    def find_book(self, book_id):
        """Return the book with the given ID."""
        try:
            return self._books[book_id]
        except KeyError:
            raise RecordNotFoundError(f"No book with ID {book_id}.") from None

    def find_member(self, member_id):
        """Return the member with the given ID."""
        try:
            return self._members[member_id]
        except KeyError:
            raise RecordNotFoundError(
                f"No member with ID {member_id}.") from None

    def search_books(self, keyword):
        """Return books whose title or author contains the keyword."""
        needle = keyword.strip().lower()
        return [
            book for book in self.books
            if needle in book.title.lower() or needle in book.author.lower()
        ]

    def active_loans(self):
        """Return loans that have not been returned yet."""
        return [loan for loan in self._loans if loan.is_active()]

    def borrow_book(self, book_id, member_id, loan_date=None):
        """Lend a book to a member after validating every rule first."""
        book = self.find_book(book_id)
        member = self.find_member(member_id)
        if not book.is_available():
            raise BookUnavailableError(
                f"'{book.title}' is already checked out.")
        if not member.can_borrow():
            raise LoanLimitError(
                f"{member.name} already has {MAX_LOANS} books out.")
        book.check_out()
        member.add_loan(book_id)
        loan = Loan(book_id, member_id, loan_date or date.today())
        self._loans.append(loan)
        return loan

    def return_book(self, book_id, member_id, return_date=None):
        """Record the return of a book borrowed by the member."""
        loan = self._find_active_loan(book_id, member_id)
        loan.mark_returned(return_date or date.today())
        self.find_book(book_id).check_in()
        self.find_member(member_id).remove_loan(book_id)
        return loan

    def _find_active_loan(self, book_id, member_id):
        """Return the open loan for this book and member, or raise."""
        for loan in self._loans:
            if (loan.is_active() and loan.book_id == book_id
                    and loan.member_id == member_id):
                return loan
        raise NoActiveLoanError(
            f"Member {member_id} has no active loan for book {book_id}.")
