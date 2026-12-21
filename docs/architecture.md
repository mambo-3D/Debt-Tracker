# DENI Architecture

> **Implementation documented:** PySide6 desktop application on `archive/pyside6-experiment`  
> **Repository snapshot:** `9577bd351c1fe054b772fab80a3015eab580a73f`  
> **Status:** This branch is not the repository's default branch. The default `main` branch still contains the earlier CustomTkinter implementation.

This document describes the code present in the referenced commit. It is intended to be updated when the implementation changes.

## 1. System overview

DENI is a local-first Python desktop application. The PySide6 interface presents finance workflows, the `core/` package implements application operations, and `database/` owns SQLite connection and schema initialization.

```mermaid
flowchart TD
    U([User]) --> APP[main_qt.py<br/>Application startup]
    APP --> DBINIT[database.connection<br/>initialize_database]
    APP --> PREF[core.settings<br/>get_setting]
    APP --> WIN[ui_qt.main_window<br/>DeniMainWindow]

    subgraph UI[Presentation · PySide6]
      WIN --> DASH[DashboardPage]
      WIN --> TX[TransactionsPage]
      WIN --> BUD[BudgetsPage]
      WIN --> DEBT[DebtsPage]
      WIN --> SAV[SavingsPage]
      WIN --> REP[ReportsPage]
      WIN --> SET[SettingsPage]
      DASH --> WID[Reusable widgets<br/>SummaryCard · CashflowChart]
      WIN --> STYLE[ui_qt.styles.theme]
    end

    subgraph CORE[Application and finance services]
      FIN[core.finance]
      BCORE[core.budgets]
      DCORE[core.debts]
      SCore[core.savings]
      RCORE[core.reports]
      SETTINGS[core.settings]
      MONEY[core.money]
      BACKUP[core.database_backup]
    end

    TX --> FIN
    DASH --> FIN
    DASH --> DCORE
    BUD --> BCORE
    DEBT --> DCORE
    SAV --> SCore
    REP --> RCORE
    SET --> SETTINGS
    SET --> BACKUP

    FIN --> MONEY
    BCORE --> MONEY
    DCORE --> MONEY
    SCore --> MONEY
    RCORE --> MONEY

    subgraph DATA[Persistence]
      SESSION[database.connection<br/>database_session]
      SQLITE[(SQLite database<br/>schema.sql)]
    end

    DBINIT --> SESSION
    FIN --> SESSION
    BCORE --> SESSION
    DCORE --> SESSION
    SCore --> SESSION
    RCORE --> SESSION
    SETTINGS --> SESSION
    SESSION --> SQLITE
    BACKUP -.-> SQLITE

    classDef presentation fill:#dbeafe,stroke:#2563eb,color:#172554
    classDef service fill:#dcfce7,stroke:#16a34a,color:#14532d
    classDef storage fill:#e0e7ff,stroke:#4f46e5,color:#312e81
    class WIN,DASH,TX,BUD,DEBT,SAV,REP,SET,WID,STYLE presentation
    class FIN,BCORE,DCORE,SCore,RCORE,SETTINGS,MONEY,BACKUP service
    class SESSION,SQLITE,DBINIT storage
```

## 2. Startup lifecycle

1. `main_qt.py` calls `initialize_database()`.
2. Database initialization checks whether a legacy database needs migration, reads `database/schema.sql`, and creates/updates the schema.
3. Startup reads the saved `appearance` preference through `core.settings.get_setting()`.
4. A Qt `QApplication` is created and named using `config.APP_NAME`.
5. `DeniMainWindow` is constructed with the selected appearance, displays the seven application pages, and starts the Qt event loop.

Entry points:
- [main_qt.py](../main_qt.py)
- [ui_qt/main_window.py](../ui_qt/main_window.py)
- [database/connection.py](../database/connection.py)

## 3. Presentation layer — `ui_qt/`

| Module | Responsibility | Main service dependencies |
|---|---|---|
| `main_window.py` | Main window, sidebar navigation, page stack and page refresh | All page classes |
| `pages/dashboard.py` | Financial overview and recent activity | `core.finance`, `core.debts` |
| `pages/transactions.py` | Add, search, filter and delete transactions | `core.finance` |
| `pages/budgets.py` | Monthly category budget interface | `core.budgets` |
| `pages/debts.py` | Debt records and repayment interface | `core.debts` |
| `pages/savings.py` | Savings goals and contributions | `core.savings` |
| `pages/reports.py` | Date-range reports, charts and CSV export | `core.reports` |
| `pages/settings.py` | Preferences, database location and backup action | `core.settings`, `core.database_backup` |
| `widgets/summary_card.py` | Reusable financial metric card | Qt widgets |
| `widgets/cashflow_chart.py` | Cash-flow visualization | `core.finance`, Matplotlib |
| `styles/theme.py` | Qt palette selection and application stylesheet | Qt styling |

The pages are presentation components: financial operations are delegated to the core services. The main window owns page construction and navigation. When a page is opened, the main window calls its refresh method where one is provided.

Source: [ui_qt/](../ui_qt/)

## 4. Application services — `core/`

| Module | Responsibility |
|---|---|
| `finance.py` | Transaction creation, retrieval, deletion, summaries and daily cash flow |
| `budgets.py` | Budget validation and create/read/update/delete operations |
| `debts.py` | Debt records, summaries, repayment recording and repayment history |
| `savings.py` | Savings goals, contributions and progress summaries |
| `reports.py` | Cash-flow, expense, debt-progress and savings-progress report calculations |
| `settings.py` | Validated application preferences persisted in SQLite |
| `money.py` | Decimal-based conversion between major currency units and integer minor units |
| `database_backup.py` | Timestamped SQLite online backups and integrity verification |

The finance services use `database_session()` for database work. Financial amounts are represented in integer minor units in storage and converted using `Decimal` at the application boundary.

Source: [core/](../core/)

## 5. Persistence and data safety — `database/`

- `schema.sql` defines the SQLite schema.
- `connection.py` creates connections, enables foreign-key enforcement, exposes a managed session, and initializes the schema.
- `database_session()` commits when the managed operation succeeds, rolls back when an exception occurs, and always closes the connection.
- Legacy database migration uses SQLite's online backup API, avoids overwriting an existing destination, and checks the copied database with `PRAGMA integrity_check`.
- `config.py` determines the active database and backup paths. A source checkout uses the project database directory; installed deployments use the platform's user-data location.

Sources: [database/connection.py](../database/connection.py), [database/schema.sql](../database/schema.sql), [config.py](../config.py)

## 6. Important runtime flows

### Record a transaction

```mermaid
sequenceDiagram
    actor User
    participant Page as TransactionsPage
    participant Service as core.finance
    participant Session as database_session
    participant DB as SQLite

    User->>Page: Submit transaction
    Page->>Service: add_transaction(...)
    Service->>Session: Open managed session
    Session->>DB: Insert transaction
    DB-->>Session: Result
    Session->>DB: Commit
    Service-->>Page: Operation result
    Page->>Service: Refresh transaction list
    Service->>DB: Read matching transactions
    DB-->>Page: Transaction data
    Page-->>User: Updated transaction view
```

### Create a database backup

```mermaid
sequenceDiagram
    actor User
    participant Settings as SettingsPage
    participant Backup as core.database_backup
    participant SQLite as SQLite

    User->>Settings: Select Create backup
    Settings->>Backup: create_database_backup()
    Backup->>SQLite: Online backup to timestamped file
    Backup->>SQLite: PRAGMA integrity_check
    SQLite-->>Backup: Integrity result
    Backup-->>Settings: Backup path or error
    Settings-->>User: Display outcome
```

## 7. Configuration and appearance

`config.py` owns application identity, version, window dimensions, source-checkout detection, and user-data/database/backup paths.

The active PySide6 interface gets its palette and stylesheet from `ui_qt/styles/theme.py`. The saved appearance preference is read during startup. The current main-window construction does not pass an appearance-change callback to `SettingsPage`; the settings page therefore documents the current restart-to-apply behavior.

### Legacy code note

`core/theme_manager.py` imports CustomTkinter and is legacy theme code in this branch. The PySide6 main window imports `ui_qt.styles.theme`, not `core.theme_manager`. Do not treat the legacy module as the active Qt theme pipeline.

## 8. Tests and quality checks

The `tests/` directory contains unit tests for budgets, debts, finance, reports, savings and database migration. The GitHub Actions workflow runs the test suite.

Run locally:

```bash
python -W error::ResourceWarning -m unittest discover -s tests -v
```

Sources: [tests/](../tests/), [.github/workflows/tests.yml](../.github/workflows/tests.yml)

## 9. Known boundaries and follow-up work

- The PySide6 implementation is on `archive/pyside6-experiment`; it has not been promoted to `main`.
- Legacy CustomTkinter modules/dependencies remain and should be removed only after confirming no supported path uses them.
- The saved date-format preference is not yet applied consistently across every Qt page.
- Appearance is loaded at startup; applying changes across the running interface currently requires a restart.
- Backups are created and integrity-checked, but a guided restore workflow is not provided.
- The database is local SQLite storage and is not encrypted by DENI.

## 10. Source snapshot

This architecture was reviewed against commit `9577bd351c1fe054b772fab80a3015eab580a73f`. GitHub links above use relative paths so they remain within the repository when this document is viewed on the branch.
