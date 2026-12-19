# DENI v0.1.0

Initial public portfolio release of DENI, a local-first personal finance desktop application.

## Features

- Record and browse income and expense transactions.
- Organize spending with monthly category budgets.
- Track multiple debts and record repayments.
- Create savings goals and record contributions.
- Review financial summaries and reports.
- Configure appearance and date-format preferences.
- Create SQLite database backups.
- Run the application with the `deni` console command after installation.

## Installation

Requires Python 3.11 or newer.

```bash
git clone https://github.com/mambo-3D/Debt-Tracker.git
cd Debt-Tracker
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e .
deni
```

## Demo data

Create a separate disposable database populated with sample records:

```bash
python3 scripts/seed_demo.py
```

The default database is `database/deni_demo.db`. It does not replace the normal user database. To recreate it:

```bash
python3 scripts/seed_demo.py --reset
```

To choose another location:

```bash
python3 scripts/seed_demo.py --db /tmp/deni-demo.db
```

## Verification

The project test suite contains 33 tests, verified locally by the maintainer before this release preparation. Run:

```bash
python -m unittest discover -s tests -v
```

## Notes

- DENI stores data locally in SQLite.
- Demo records are fictional examples, not real financial advice or real account data.
- The separate PySide6 UI migration remains experimental and is not feature-equivalent to the primary CustomTkinter application.
- Distributed under the MIT License.
