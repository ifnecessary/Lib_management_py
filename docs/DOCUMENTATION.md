# Library Management System: Project Report

## 1. Introduction

### Chosen organization

The organization is a neighbourhood public library with a small collection.
Its staff need to know which books are on the shelf, which members have
borrowed what, and how long books have been out.

### Problem

Tracking loans by hand makes it easy to lend a book twice, to let a member
exceed their limit, or to lose track of overdue items. The program enforces
these rules automatically and keeps records between sessions.

### Purpose and scope

The program supports:

- Managing the book catalogue (list, search, add)
- Registering members
- Borrowing and returning books with validation
- Listing active loans

It does not handle payments, fines, reservations, or multiple branches.

## 2. System Design

### Main classes

| Class     | Responsibility                                              |
|-----------|-------------------------------------------------------------|
| `Book`    | Stores one book and its availability                        |
| `Member`  | Stores one member and the IDs of books they have out        |
| `Loan`    | Records one borrowing: book, member, and dates              |
| `Library` | Holds all records and applies the borrowing rules           |

### Relationships

```
Library 1 ──── * Book
Library 1 ──── * Member
Library 1 ──── * Loan
Loan    * ──── 1 Book      (by book_id)
Loan    * ──── 1 Member    (by member_id)
Member  1 ──── * Book IDs  (borrowed_ids, max 3)
```

`Library` is the only class that changes several records at once. For
example, `borrow_book` updates the book, the member, and the loan list.

### Module layout

| Module                   | Contents                                     |
|--------------------------|----------------------------------------------|
| `library/models.py`      | `Book`, `Member`, `Loan`, `MAX_LOANS`        |
| `library/services.py`    | `Library`                                    |
| `library/storage.py`     | `load_library`, `save_library`               |
| `library/exceptions.py`  | Custom exception hierarchy                   |
| `main.py`                | Menu and user input handling                 |

### Data management

All data lives in three CSV files in `data/`. On startup, `load_library`
reads them into objects. On exit, `save_library` writes the whole state back.
Each model converts itself to and from a dictionary (`to_row` and
`from_row`), so the file format is defined in one place per class.

## 3. Implementation Overview

### Classes and objects

Each class has at least four methods:

- `Book`: `is_available`, `check_out`, `check_in`, `to_row`, `from_row`,
  `__str__`
- `Member`: `can_borrow`, `add_loan`, `remove_loan`, `to_row`, `from_row`,
  `__str__`
- `Loan`: `is_active`, `mark_returned`, `days_on_loan`, `to_row`,
  `from_row`, `__str__`
- `Library`: `add_book`, `add_member`, `find_book`, `find_member`,
  `search_books`, `active_loans`, `borrow_book`, `return_book`

### Control structures

- Loops: the menu loop in `main()`, the list comprehensions in
  `search_books`, and the search in `_find_active_loan`.
- Conditionals: availability and loan-limit checks in `borrow_book`, and
  menu option validation in `main()`.

### Exception handling

Each error case has its own exception class, all derived from `LibraryError`:

| Exception                | Raised when                                 |
|--------------------------|---------------------------------------------|
| `RecordNotFoundError`    | A book or member ID does not exist          |
| `DuplicateRecordError`   | Adding an ID that already exists            |
| `BookUnavailableError`   | Borrowing a book that is already out        |
| `LoanLimitError`         | A member already has 3 books                |
| `NoActiveLoanError`      | Returning a book that is not on loan        |
| `StorageError`           | A CSV file cannot be read, written, or parsed |

The menu catches `LibraryError` and `ValueError` (for example, a non-number
year) and shows the message without crashing. `borrow_book` validates every
rule before changing any data, so a rejected action leaves records unchanged.

### Modularity and readability

- Each file has one job: models, business rules, storage, or interface.
- Models do not know about files, and `Library` does not know about CSV.
  This means the rules can be tested without touching disk.
- Code follows PEP 8 (naming, spacing, line length below 80 characters)
  and every module, class, and public method has a docstring.

## 4. Testing and Demonstration

### Automated tests

The suite in `tests/test_library.py` contains 15 unit tests:

- Book: checking out and in, rejecting an empty title, CSV round trip
- Member: loan limit check, CSV round trip of borrowed IDs
- Library: borrow then return, double borrow rejected, loan limit enforced,
  unknown IDs rejected, returning without a loan rejected, failed borrow
  changes nothing, case-insensitive search
- Storage: save then load round trip, missing folder loads empty library,
  malformed CSV raises `StorageError`

Run them with:

```bash
python -m unittest discover -s tests -t . -v
```

Result: `Ran 15 tests ... OK`

### Demonstration

Input sequence used for a demo run (on a copy of the sample data):

| Input | Action                 | Output                                              |
|-------|------------------------|-----------------------------------------------------|
| `1`   | List books             | Six books, `Clean Code` shown as checked out        |
| `5`   | Borrow                 | `B003` by `M002`: `Loan recorded on 2026-12-18.`    |
| `7`   | Active loans           | Two open loans with days out                        |
| `6`   | Return                 | `B002` by `M001`: `Book returned after 17 days.`    |
| `2`   | Search "Dune"          | `[B003] Dune ... - Checked out`                     |
| `0`   | Save and exit          | `Data saved. Goodbye!`                              |

### Error handling examples

| Scenario                              | Message shown                                                  |
|---------------------------------------|----------------------------------------------------------------|
| Borrow a checked-out book             | `Error: 'Clean Code' is already checked out.`                  |
| Borrow with an unknown member ID      | `Error: No member with ID M999.`                               |
| Fourth loan for one member            | `Error: Alice Johnson already has 3 books out.`                |
| Return a book not on loan             | `Error: Member M002 has no active loan for book B001.`         |
| Year entered as text                  | `Error: invalid literal for int() with base 10: 'abc'`         |
| Unknown menu option                   | `Invalid option. Please try again.`                            |

### How correctness was checked

- Unit tests cover each rule and each error path.
- Failed operations are tested to confirm that no data changed.
- The CSV round-trip tests confirm that saving and loading preserve every field.
- The demo session was run against a copy of the data folder, so the
  sample files were not changed.

## 5. Reflection

### Challenges

- **Keeping rules consistent.** A borrow touches three records. Early on, the
  book could be marked out even when the member had reached the limit. The
  fix was to check every rule first and change data only after all checks
  pass.
- **Storing lists in CSV.** A member's borrowed books are a list, but a CSV
  cell holds one value. Joining IDs with semicolons solved this, but it means
  an ID that contains a semicolon would break the file. The program assumes
  IDs do not contain semicolons.
- **Balancing structure and simplicity.** Five modules is more than a small
  program strictly needs, but separating storage from logic made the tests
  much simpler to write.

### What I would improve

- Store data in SQLite instead of CSV, so updates do not rewrite whole files
  and IDs do not need special separators.
- Add due dates and overdue reports, which the library needs in practice.
- Add a way to edit and delete records.
- Use a proper argument parser or a GUI for a better user experience.

### What I learned

Writing tests before the menu code made it clear which parts of the program
were hard to test (those tied to input and output). Separating those parts
improved the design. I also learned that an error message is part of the
interface: specific messages such as "already checked out" help users far
more than a generic "error occurred".
