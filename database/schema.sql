-- Store all income and expense transactions.
CREATE TABLE IF NOT EXISTS transactions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    transaction_type TEXT NOT NULL
        CHECK (transaction_type IN ('income', 'expense')),
    amount_minor INTEGER NOT NULL CHECK (amount_minor > 0),
    category TEXT NOT NULL,
    description TEXT,
    transaction_date TEXT NOT NULL,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);

-- Store debts and their outstanding balances.
CREATE TABLE IF NOT EXISTS debts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    creditor TEXT,
    original_amount_minor INTEGER NOT NULL
        CHECK (original_amount_minor > 0),
    balance_minor INTEGER NOT NULL
        CHECK (balance_minor >= 0),
    due_date TEXT,
    status TEXT NOT NULL DEFAULT 'active'
        CHECK (status IN ('active', 'paid')),
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);

-- Store individual payments made towards debts.
CREATE TABLE IF NOT EXISTS debt_payments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    debt_id INTEGER NOT NULL,
    amount_minor INTEGER NOT NULL CHECK (amount_minor > 0),
    payment_date TEXT NOT NULL,
    note TEXT,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (debt_id)
        REFERENCES debts(id)
        ON DELETE RESTRICT
);

-- Store savings goals.
CREATE TABLE IF NOT EXISTS savings_goals (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    target_minor INTEGER NOT NULL CHECK (target_minor > 0),
    current_minor INTEGER NOT NULL DEFAULT 0
        CHECK (current_minor >= 0),
    target_date TEXT,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);

-- Store individual contributions towards savings goals.
CREATE TABLE IF NOT EXISTS savings_contributions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,

    goal_id INTEGER NOT NULL,

    amount_minor INTEGER NOT NULL
        CHECK (amount_minor > 0),

    contribution_date TEXT NOT NULL,

    note TEXT,

    created_at TEXT DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (goal_id)
        REFERENCES savings_goals(id)
        ON DELETE RESTRICT
);

-- Improve savings contribution lookups.
CREATE INDEX IF NOT EXISTS idx_savings_contributions_goal
ON savings_contributions(goal_id);

-- Store monthly spending limits.
CREATE TABLE IF NOT EXISTS budgets (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    category TEXT NOT NULL,
    month TEXT NOT NULL,
    limit_minor INTEGER NOT NULL CHECK (limit_minor > 0),
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,

    UNIQUE(category, month)
);

-- Improve transaction date searches.
CREATE INDEX IF NOT EXISTS idx_transactions_date
ON transactions(transaction_date);

-- Improve transaction category searches.
CREATE INDEX IF NOT EXISTS idx_transactions_category
ON transactions(category);

-- Improve debt payment lookups.
CREATE INDEX IF NOT EXISTS idx_debt_payments_debt
ON debt_payments(debt_id);


-- Store application preferences.
CREATE TABLE IF NOT EXISTS app_settings (
    setting_key TEXT PRIMARY KEY,
    setting_value TEXT NOT NULL,
    updated_at TEXT DEFAULT CURRENT_TIMESTAMP
);