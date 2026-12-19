[![Tests](https://github.com/mambo-3D/Debt-Tracker/actions/workflows/tests.yml/badge.svg)](https://github.com/mambo-3D/Debt-Tracker/actions/workflows/tests.yml)

# DENI — Personal Finance Manager

DENI is a Python desktop application for recording transactions, managing budgets and debts, tracking savings goals, and reviewing personal cash flow.

The **primary desktop interface on the `archive/pyside6-experiment` branch is built with PySide6**. Financial operations are implemented in a separate Python core and persisted in SQLite.

> **Branch note:** The PySide6 application is currently developed on `archive/pyside6-experiment`. The repository's default `main` branch still contains the earlier CustomTkinter application. This branch has not yet been promoted to `main`.

## Features

- **Dashboard:** income, expenses, net cash flow, debt overview, and cash-flow visualization.
- **Transactions:** record, search, filter, review, and delete income and expense entries.
- **Budgets:** create, update, and delete monthly category budgets; monitor spending and remaining limits.
- **Debts:** track creditors and balances, record repayments, and review repayment history.
- **Savings:** manage goals, record contributions, and monitor progress.
- **Reports:** review cash flow, category spending, debt progress, and savings progress over a selected date range.
- **Settings:** save appearance and date-format preferences; inspect the database location and create backups.
- **Database backups:** create timestamped SQLite backups using SQLite's online backup API and verify the resulting database with `PRAGMA integrity_check`.

## Technology

| Technology | Purpose |
|---|---|
| Python 3.11+ | Application and business logic |
| PySide6 | Primary desktop interface |
| SQLite | Local data persistence |
| Matplotlib | Financial charts |
| unittest | Automated tests |
| GitHub Actions | Continuous integration |

CustomTkinter remains in the dependency list because legacy theme code is still present in the repository. It is not the primary interface on this branch; removing the remaining legacy code and dependency is part of the cleanup work.

## Architecture

- `ui_qt/` contains the PySide6 window, pages, widgets, and shared Qt theme.
- `core/` contains financial operations, settings, money conversion, reports, and backup logic.
- `database/` contains SQLite connection management and the schema.
- `tests/` contains automated tests for core behavior and database migration.

Financial amounts are stored as integer minor units to avoid binary floating-point arithmetic. Monetary input is converted through `Decimal`. Database operations use managed sessions with commit/rollback handling.

## Installation

Requirements: Python 3.11 or newer and a working desktop environment.

Clone the PySide6 branch:

```bash
git clone --branch archive/pyside6-experiment https://github.com/mambo-3D/Debt-Tracker.git
cd Debt-Tracker
```

Create and activate a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install DENI:

```bash
python -m pip install --upgrade pip
python -m pip install -e .
```

Launch the application:

```bash
deni
```

You can also run it from the source checkout:

```bash
python main.py
```

The application initializes its SQLite database on startup. Installed builds store persistent application data in the platform's user-data directory; source checkouts use the repository's `database/` directory.

## Development and tests

Run the full test suite:

```bash
python -W error::ResourceWarning -m unittest discover -s tests -v
```

GitHub Actions runs the test suite on pushes and pull requests using Python 3.11, 3.12, and 3.13.

## Known limitations and remaining work

- The PySide6 branch is not yet the repository's default branch.
- Legacy CustomTkinter code and its dependency have not yet been fully removed.
- The saved date-format preference is not yet applied consistently across every Qt page.
- Appearance changes are saved, but the current interface asks the user to restart DENI to apply the theme throughout the application.
- Backups are created and integrity-checked; a guided restore workflow is not yet provided.
- The database is local SQLite storage and is not encrypted by DENI. Protect the operating-system account and backup files accordingly.

## License

DENI is distributed under the MIT License. See [LICENSE](LICENSE).

---

**Build. Track. Understand. Improve.**
