"""Command-line menu for the library management system.

Run from the project folder with:  python main.py
"""

import sys

from library.exceptions import LibraryError
from library.models import Book, Member
from library.storage import load_library, save_library

DATA_DIR = "data"

MENU = """
==== Library Menu ====
1. List all books
2. Search books
3. Add a book
4. Add a member
5. Borrow a book
6. Return a book
7. Show active loans
0. Save and exit
"""


def prompt(text):
    """Ask the user for input and strip surrounding spaces."""
    return input(text).strip()


def list_books(library):
    """Print every book in the library."""
    for book in library.books:
        print(book)


def search_books(library):
    """Print books whose title or author matches a keyword."""
    matches = library.search_books(prompt("Keyword: "))
    if not matches:
        print("No books matched.")
    for book in matches:
        print(book)


def add_book(library):
    """Ask for book details and add the book."""
    book = Book(prompt("Book ID: "), prompt("Title: "),
                prompt("Author: "), prompt("Year: "))
    library.add_book(book)
    print("Book added.")


def add_member(library):
    """Ask for member details and add the member."""
    member = Member(prompt("Member ID: "), prompt("Name: "),
                    prompt("Email: "))
    library.add_member(member)
    print("Member added.")


def borrow_book(library):
    """Lend a book to a member."""
    loan = library.borrow_book(prompt("Book ID: "), prompt("Member ID: "))
    print(f"Loan recorded on {loan.loan_date}.")


def return_book(library):
    """Record a returned book."""
    loan = library.return_book(prompt("Book ID: "), prompt("Member ID: "))
    print(f"Book returned after {loan.days_on_loan()} days.")


def show_loans(library):
    """Print all loans that are still open."""
    active = library.active_loans()
    if not active:
        print("No active loans.")
    for loan in active:
        print(f"{loan} ({loan.days_on_loan()} days)")


ACTIONS = {
    "1": list_books,
    "2": search_books,
    "3": add_book,
    "4": add_member,
    "5": borrow_book,
    "6": return_book,
    "7": show_loans,
}


def main():
    """Load data, run the menu loop, and save on exit."""
    try:
        library = load_library(DATA_DIR)
    except LibraryError as exc:
        print(f"Could not load data: {exc}")
        return 1

    try:
        while True:
            print(MENU)
            choice = prompt("Choose an option: ")
            if choice == "0":
                save_library(library, DATA_DIR)
                print("Data saved. Goodbye!")
                return 0
            action = ACTIONS.get(choice)
            if action is None:
                print("Invalid option. Please try again.")
                continue
            try:
                action(library)
            except (LibraryError, ValueError) as exc:
                print(f"Error: {exc}")
    except LibraryError as exc:
        print(f"Could not save data: {exc}")
        return 1
    except (KeyboardInterrupt, EOFError):
        print("\nInterrupted. Data was not saved.")
        return 1


if __name__ == "__main__":
    sys.exit(main())
