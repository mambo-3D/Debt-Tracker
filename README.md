[![Tests](https://github.com/mambo-3D/Debt-Tracker/actions/workflows/tests.yml/badge.svg)](https://github.com/mambo-3D/Debt-Tracker/actions/workflows/tests.yml)

# 💰 DENI — Personal Finance Manager

**DENI** is a Python desktop application for managing personal finances, tracking debts, planning budgets and monitoring savings goals.

Built with Python, CustomTkinter and SQLite, DENI focuses on reliable financial calculations, persistent data storage and a clean desktop experience.

## 🚀 Features

### Dashboard
- Financial overview.
- Income and expense summaries.
- Outstanding debt tracking.
- Net cash flow monitoring.

### Transactions
- Record income and expenses.
- Categorize transactions.
- View transaction history.
- Search and filter transactions.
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
- Create savings goals.
- Record contributions.
- Track savings progress.
- Maintain contribution history.
- Identify completed goals.

## 🛠 Technology Stack

| Technology | Purpose |
|---|---|
| Python 3 | Application logic |
| CustomTkinter | Desktop interface |
| SQLite | Persistent database |
| Matplotlib | Charts and visualization |
| unittest | Automated testing |
| Git | Version control |

## 📁 Project Structure

```text
Debt-Tracker/
│
├── assets/
│
├── core/
│   ├── budgets.py
│   ├── debts.py
│   ├── finance.py
│   ├── money.py
│   └── savings.py
│
├── database/
│   ├── connection.py
│   └── schema.sql
│
├── tests/
│   ├── test_budgets.py
│   ├── test_debts.py
│   ├── test_finance.py
│   └── test_savings.py
│
├── ui/
│   ├── budgets.py
│   ├── debts.py
│   └── transactions.py
│
├── config.py
├── main.py
├── requirements.txt
└── README.md
```

## ⚙️ Installation

### 1. Clone the repository

```bash
git clone git@github.com:mambo-3D/Debt-Tracker.git
cd Debt-Tracker
```

### 2. Create a virtual environment

```bash
python3 -m venv .venv
```

### 3. Activate it

Linux:

```bash
source .venv/bin/activate
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Run DENI

```bash
python main.py
```

The SQLite database is initialized automatically when the application starts.

## 🧪 Testing

Run the automated test suite:

```bash
python -m unittest discover -s tests -v
```

Run with resource warnings treated as errors:

```bash
python -W error::ResourceWarning -m unittest discover -s tests -v
```

Current backend test status: **27 tests passing**.

## 🗺 Development Roadmap

- [x] Desktop application foundation
- [x] Transaction management
- [x] SQLite database integration
- [x] Financial calculations
- [x] Budget management
- [x] Debt management and repayment history
- [x] Savings goals backend
- [x] Automated backend tests
- [ ] Savings management interface
- [ ] Dashboard improvements
- [ ] Reports and financial charts
- [ ] CSV/PDF data export
- [ ] Application settings
- [ ] Release preparation

## 🔒 Data and Architecture

- SQLite provides local data persistence.
- Financial amounts are stored as integer minor units.
- Financial logic is separated from the user interface.
- Database transactions protect related financial updates.
- Automated tests verify core financial operations.

## 📌 Project Status

DENI is actively under development.

The core financial backend is implemented and has **27 passing automated tests**. The next development phase focuses on completing the remaining interfaces and improving financial reporting.

---

**Build. Track. Understand. Improve.**
