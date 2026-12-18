"""Custom exceptions for the library system."""


class LibraryError(Exception):
    """Base class for all library-related errors."""


class DuplicateRecordError(LibraryError):
    """Raised when adding a record whose ID already exists."""


class RecordNotFoundError(LibraryError):
    """Raised when a book or member ID is unknown."""


class BookUnavailableError(LibraryError):
    """Raised when trying to borrow a book that is already checked out."""


class LoanLimitError(LibraryError):
    """Raised when a member has reached the maximum number of loans."""


class NoActiveLoanError(LibraryError):
    """Raised when returning a book that is not on loan to the member."""


class StorageError(LibraryError):
    """Raised when data files cannot be read, written, or parsed."""
