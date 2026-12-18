# Library Management System

A small command-line program that manages books, members, and loans for a
library. Records are stored in CSV files, so data persists between runs.

## Features

- List, search (by title or author), and add books
- Register members
- Borrow and return books, with validation (availability, loan limit,
  unknown IDs)
- View all active loans with the number of days each book is out
- Data saved to CSV files in `data/`
- Custom exceptions with clear error messages
- Unit tests for models, services, and storage

## Requirements

- Python 3.10 or newer (developed and tested with Python 3.12)
- No third-party packages are needed

## Installation

```bash
git clone https://github.com/<your-user>/library_system.git
cd library_system
```

## Running the program

From the project folder:

```bash
python main.py
```

Choose an option from the menu. Choose `0` to save and exit. Always exit
with `0`: data is only written to disk at that point.

## Running the tests

```bash
python -m unittest discover -s tests -t . -v
```

## Project structure

```
library_system/
├── main.py                  # Menu-driven command-line interface
├── library/                 # Package with the core logic
│   ├── __init__.py          # Package marker and version
│   ├── exceptions.py        # Custom exception classes
│   ├── models.py            # Book, Member, and Loan classes
│   ├── services.py          # Library class: borrowing, returning, searching
│   └── storage.py           # CSV loading and saving
├── data/
│   ├── books.csv            # Sample book records
│   ├── members.csv          # Sample member records
│   └── loans.csv            # Sample loan records
├── tests/
│   └── test_library.py      # Unit tests
├── docs/
│   └── DOCUMENTATION.md     # Design, implementation, and testing report
└── README.md
```

