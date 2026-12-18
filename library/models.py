"""Domain models: Book, Member, and Loan.

Each model converts itself to and from a CSV row (a dict whose keys match
the CSV header). This keeps file-format details out of the business logic.
"""

from datetime import date

MAX_LOANS = 3
ID_SEPARATOR = ";"


class Book:
    """A book held by the library."""

    def __init__(self, book_id, title, author, year, available=True):
        """Create a book. Raises ValueError for invalid input."""
        if not str(book_id).strip():
            raise ValueError("Book ID cannot be empty.")
        if not str(title).strip():
            raise ValueError("Title cannot be empty.")
        self.book_id = str(book_id).strip()
        self.title = str(title).strip()
        self.author = str(author).strip()
        self.year = int(year)
        self.available = bool(available)

    def is_available(self):
        """Return True if the book can be borrowed."""
        return self.available

    def check_out(self):
        """Mark the book as borrowed."""
        self.available = False

    def check_in(self):
        """Mark the book as back on the shelf."""
        self.available = True

    def to_row(self):
        """Return the book as a CSV row dict."""
        return {
            "book_id": self.book_id,
            "title": self.title,
            "author": self.author,
            "year": str(self.year),
            "available": str(self.available),
        }

    @classmethod
    def from_row(cls, row):
        """Build a Book from a CSV row dict."""
        return cls(
            row["book_id"],
            row["title"],
            row["author"],
            row["year"],
            row["available"] == "True",
        )

    def __str__(self):
        status = "Available" if self.available else "Checked out"
        return (f"[{self.book_id}] {self.title} by {self.author} "
                f"({self.year}) - {status}")


class Member:
    """A library member who can borrow books."""

    def __init__(self, member_id, name, email, borrowed_ids=None):
        """Create a member. Raises ValueError for an empty ID or name."""
        if not str(member_id).strip():
            raise ValueError("Member ID cannot be empty.")
        if not str(name).strip():
            raise ValueError("Name cannot be empty.")
        self.member_id = str(member_id).strip()
        self.name = str(name).strip()
        self.email = str(email).strip()
        self.borrowed_ids = list(borrowed_ids or [])

    def can_borrow(self):
        """Return True if the member is below the loan limit."""
        return len(self.borrowed_ids) < MAX_LOANS

    def add_loan(self, book_id):
        """Record that the member has borrowed a book."""
        self.borrowed_ids.append(book_id)

    def remove_loan(self, book_id):
        """Record that the member has returned a book."""
        self.borrowed_ids.remove(book_id)

    def to_row(self):
        """Return the member as a CSV row dict."""
        return {
            "member_id": self.member_id,
            "name": self.name,
            "email": self.email,
            "borrowed_ids": ID_SEPARATOR.join(self.borrowed_ids),
        }

    @classmethod
    def from_row(cls, row):
        """Build a Member from a CSV row dict."""
        ids = [b for b in row["borrowed_ids"].split(ID_SEPARATOR) if b]
        return cls(row["member_id"], row["name"], row["email"], ids)

    def __str__(self):
        return (f"[{self.member_id}] {self.name} <{self.email}> - "
                f"{len(self.borrowed_ids)}/{MAX_LOANS} books out")


class Loan:
    """A record of one book borrowed by one member."""

    def __init__(self, book_id, member_id, loan_date, return_date=None):
        """Create a loan. Dates are datetime.date objects."""
        self.book_id = book_id
        self.member_id = member_id
        self.loan_date = loan_date
        self.return_date = return_date

    def is_active(self):
        """Return True if the book has not been returned yet."""
        return self.return_date is None

    def mark_returned(self, return_date):
        """Record the return date of the book."""
        self.return_date = return_date

    def days_on_loan(self, today=None):
        """Return how many days the book is or was out."""
        end = self.return_date or today or date.today()
        return (end - self.loan_date).days

    def to_row(self):
        """Return the loan as a CSV row dict."""
        return {
            "book_id": self.book_id,
            "member_id": self.member_id,
            "loan_date": self.loan_date.isoformat(),
            "return_date": (self.return_date.isoformat()
                            if self.return_date else ""),
        }

    @classmethod
    def from_row(cls, row):
        """Build a Loan from a CSV row dict."""
        return_text = row["return_date"]
        return cls(
            row["book_id"],
            row["member_id"],
            date.fromisoformat(row["loan_date"]),
            date.fromisoformat(return_text) if return_text else None,
        )

    def __str__(self):
        state = (f"returned {self.return_date}" if self.return_date
                 else "still out")
        return (f"{self.book_id} -> {self.member_id}, "
                f"since {self.loan_date} ({state})")
