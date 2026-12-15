[![Tests](https://github.com/mambo-3D/Debt-Tracker/actions/workflows/tests.yml/badge.svg)](https://github.com/mambo-3D/Debt-Tracker/actions/workflows/tests.yml)

# 💰 DENI — Personal Finance Manager

**DENI** is a Python desktop application for recording transactions, managing budgets and debts, tracking savings goals, and reviewing personal cash flow.

The primary application uses **Python, CustomTkinter and SQLite**. Financial calculations are kept in a separate core layer and tested independently from the desktop interface.

## 🚀 Features

### Dashboard
- View a financial overview in one place.
- Review income and expense totals.
- Monitor outstanding debt and net cash flow.
- Open the transaction, budget, debt, savings, reports and settings interfaces.

### Transactions
- Record income and expenses.
- Categorize transactions.
- Browse transaction history.
- Search and filter transaction records.
- Delete transactions.

### Budget Management
- Create monthly budgets by category.
- Track spending against budget limits.
- Monitor budget progress.
- Update and delete budgets.

### Debt Management
- Track multiple debts and creditors.
- Record partial and full repayments.
- Maintain repayment history.
- Monitor outstanding balances.
- Automatically mark fully repaid debts as paid.

### Savings Goals
- Create and manage savings goals.
- Record contributions.
- Track savings progress.
- Review contribution history.
- Identify completed goals.

### Financial Reports
- Generate reports for a selected date range.
- Review monthly income, expenses and net cash flow.
- Analyze expenses by category.
- Review debt repayment progress.
- Review savings progress.
- View financial summaries and charts in the reports interface.

### Settings and Appearance
- Save application preferences in SQLite.
- Choose Dark, Light or System appearance.
- Select a supported date format.
- Apply appearance changes through a centralized theme manager.

### Database Backup
- Create timestamped SQLite database backups.
- Store backups in the application's `backups/` directory by default.
- Use SQLite's backup API to create the database copy.

## 🛠 Technology Stack

| Technology | Purpose |
|---|---|
| Python 3 | Application logic |
| CustomTkinter | Primary desktop interface |
| SQLite | Local persistent storage |
| Matplotlib | Financial charts and visualization |
| unittest | Automated tests |
| Git and GitHub Actions | Version control and CI |

A separate **PySide6 UI migration branch** is also available: [`feature/pyside6-ui`](https://github.com/mambo-3D/Debt-Tracker/tree/feature/pyside6-ui). It currently contains a Qt main window and dashboard migration work; the other navigation pages are not yet implemented in that branch.

## 📁 Project Structure

```text
Debt-Tracker/
├── core/
│   ├── budgets.py
│   ├── database_backup.py
│   ├── debts.py
│   ├── finance.py
│   ├── money.py
│   ├── reports.py
│   ├── savings.py
│   ├── settings.py
│   └── theme_manager.py
├── database/
│   ├── connection.py
│   └── schema.sql
├── tests/
│   ├── test_budgets.py
│   ├── test_debts.py
│   ├── test_finance.py
│   ├── test_reports.py
│   └── test_savings.py
├── ui/
│   ├── budgets.py
│   ├── debts.py
│   ├── reports.py
│   ├── savings.py
│   ├── settings.py
│   ├── transaction_history.py
│   └── transactions.py
├── config.py
├── main.py
├── requirements.txt
└── README.md
```

The `feature/pyside6-ui` branch contains the separate `main_qt.py` entry point and `ui_qt/` components.

## ⚙️ Installation

**Requirements:** Python 3.11 or newer, plus a working desktop environment with Tk support.

### 1. Clone the repository

```bash
git clone https://github.com/mambo-3D/Debt-Tracker.git
cd Debt-Tracker
```

### 2. Create and activate a virtual environment

On Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install DENI in editable mode

```bash
python -m pip install --upgrade pip
python -m pip install -e .
```

This installs the project and its declared dependencies. Editable mode means code changes in this checkout are used without reinstalling the project.

### 4. Launch DENI

Use the installed console command:

```bash
deni
```

You can also launch it directly from the source checkout:

```bash
python3 main.py
```

The SQLite database is initialized automatically when the application starts.

### 5. Try DENI with demo data

Create a separate demo database containing fictional transactions, debts, a savings goal and budgets:

```bash
python3 scripts/seed_demo.py
```

By default this creates `database/deni_demo.db`; it does not overwrite your normal database. To recreate the demo database:

```bash
python3 scripts/seed_demo.py --reset
```

To use another disposable database path:

```bash
python3 scripts/seed_demo.py --db /tmp/deni-demo.db
```

The seeder never changes the normal database configuration. To launch DENI against the demo database, the application's configured database path must be pointed at the demo file.

### Development and tests

Run the test suite from the repository root:

```bash
python -m unittest discover -s tests -v
```


## 🧪 Testing

Run the automated test suite:

```bash
python -m unittest discover -s tests -v
```

Run with resource warnings treated as errors:

```bash
python -W error::ResourceWarning -m unittest discover -s tests -v
```

**Current test status: 33 tests passing.**

GitHub Actions runs the test suite on pushes and pull requests.

## 📦 Packaging and License

- Project metadata and dependencies are declared in `pyproject.toml`.
- Python 3.11 or newer is required.
- `pip install -e .` installs DENI in editable mode and registers the `deni` command.
- This project is distributed under the MIT License; see `LICENSE`.

## 🔒 Data and Architecture

- SQLite provides local data persistence.
- Financial amounts are stored as integer minor units to avoid floating-point money calculations.
- Financial logic is separated from the user interface.
- Database sessions manage database connections and transactions.
- Automated tests cover financial calculations, budgets, debts, reports and savings.
- Database backups use SQLite's built-in backup mechanism.

## 🧭 Project Status

DENI's primary CustomTkinter application includes transaction management, budgets, debts, savings, reports, settings and database backup functionality.

The PySide6 branch is an ongoing UI migration experiment and is not yet feature-equivalent to the primary application.

---

**Build. Track. Understand. Improve.**
