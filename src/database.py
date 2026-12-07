"""SQLite storage for FinShield."""

import json
import sqlite3
from datetime import datetime
from pathlib import Path

SCHEMA = """
CREATE TABLE IF NOT EXISTS accounts (
    account_id TEXT PRIMARY KEY,
    customer_name TEXT,
    account_type TEXT,
    balance REAL,
    card_number TEXT,
    usual_countries TEXT,
    usual_cities TEXT,
    baseline_mean REAL,
    baseline_std REAL,
    email TEXT,
    phone TEXT
);
CREATE TABLE IF NOT EXISTS transactions (
    txn_id TEXT PRIMARY KEY,
    account_id TEXT,
    timestamp TEXT,
    amount REAL,
    txn_type TEXT,
    merchant TEXT,
    channel TEXT,
    city TEXT,
    country TEXT,
    device_id TEXT,
    status TEXT,
    is_fraud_injected INTEGER
);
CREATE TABLE IF NOT EXISTS logins (
    login_id TEXT PRIMARY KEY,
    account_id TEXT,
    timestamp TEXT,
    city TEXT,
    country TEXT,
    device_id TEXT,
    success INTEGER,
    password_reset INTEGER
);
CREATE TABLE IF NOT EXISTS alerts (
    alert_id TEXT PRIMARY KEY,
    account_id TEXT,
    txn_id TEXT,
    rule TEXT,
    severity TEXT,
    risk_score INTEGER,
    timestamp TEXT,
    description TEXT,
    status TEXT
);
CREATE TABLE IF NOT EXISTS cases (
    case_id TEXT PRIMARY KEY,
    account_id TEXT,
    alert_ids TEXT,
    status TEXT,
    title TEXT,
    created TEXT,
    updated TEXT
);
CREATE TABLE IF NOT EXISTS case_notes (
    note_id INTEGER PRIMARY KEY AUTOINCREMENT,
    case_id TEXT,
    author TEXT,
    note TEXT,
    created TEXT
);
CREATE TABLE IF NOT EXISTS reviews (
    review_id INTEGER PRIMARY KEY AUTOINCREMENT,
    txn_id TEXT,
    account_id TEXT,
    decision TEXT,
    reviewer TEXT,
    note TEXT,
    created TEXT
);
"""


def connect(db_path):
    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row
    conn.executescript(SCHEMA)
    conn.commit()
    return conn


def insert_account(conn, a):
    conn.execute(
        "INSERT OR REPLACE INTO accounts VALUES (?,?,?,?,?,?,?,?,?,?,?)",
        (a.account_id, a.customer_name, a.account_type, a.balance,
         a.card_number, json.dumps(a.usual_countries), json.dumps(a.usual_cities),
         a.baseline_mean, a.baseline_std, a.email, a.phone),
    )


def insert_transaction(conn, t):
    conn.execute(
        "INSERT OR REPLACE INTO transactions VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",
        (t.txn_id, t.account_id, t.timestamp.isoformat(), t.amount, t.txn_type,
         t.merchant, t.channel, t.city, t.country, t.device_id, t.status,
         1 if t.is_fraud_injected else 0),
    )


def insert_login(conn, l):
    conn.execute(
        "INSERT OR REPLACE INTO logins VALUES (?,?,?,?,?,?,?,?)",
        (l.login_id, l.account_id, l.timestamp.isoformat(), l.city, l.country,
         l.device_id, 1 if l.success else 0, 1 if l.password_reset else 0),
    )


def insert_alert(conn, a):
    conn.execute(
        "INSERT OR REPLACE INTO alerts VALUES (?,?,?,?,?,?,?,?,?)",
        (a.alert_id, a.account_id, a.txn_id, a.rule, a.severity, a.risk_score,
         a.timestamp.isoformat(), a.description, a.status),
    )


def insert_case(conn, c):
    conn.execute(
        "INSERT OR REPLACE INTO cases VALUES (?,?,?,?,?,?,?)",
        (c.case_id, c.account_id, json.dumps(c.alert_ids), c.status, c.title,
         (c.created or datetime.now()).isoformat(),
         (c.updated or datetime.now()).isoformat()),
    )


def add_case_note(conn, case_id, author, note):
    conn.execute(
        "INSERT INTO case_notes (case_id, author, note, created) VALUES (?,?,?,?)",
        (case_id, author, note, datetime.now().isoformat()),
    )


def add_review(conn, txn_id, account_id, decision, reviewer, note):
    conn.execute(
        "INSERT INTO reviews (txn_id, account_id, decision, reviewer, note, created) "
        "VALUES (?,?,?,?,?,?)",
        (txn_id, account_id, decision, reviewer, note, datetime.now().isoformat()),
    )


def get_accounts(conn):
    return [dict(r) for r in conn.execute("SELECT * FROM accounts ORDER BY account_id")]


def get_transactions(conn, account_id=None, limit=None):
    sql = "SELECT * FROM transactions"
    params = []
    if account_id:
        sql += " WHERE account_id = ?"
        params.append(account_id)
    sql += " ORDER BY timestamp"
    if limit:
        sql += " LIMIT ?"
        params.append(limit)
    return [dict(r) for r in conn.execute(sql, params)]


def get_logins(conn, account_id=None):
    sql = "SELECT * FROM logins"
    params = []
    if account_id:
        sql += " WHERE account_id = ?"
        params.append(account_id)
    sql += " ORDER BY timestamp"
    return [dict(r) for r in conn.execute(sql, params)]


def get_alerts(conn, status=None, severity=None):
    sql = "SELECT * FROM alerts"
    clauses, params = [], []
    if status:
        clauses.append("status = ?")
        params.append(status)
    if severity:
        clauses.append("severity = ?")
        params.append(severity)
    if clauses:
        sql += " WHERE " + " AND ".join(clauses)
    sql += " ORDER BY risk_score DESC, timestamp"
    return [dict(r) for r in conn.execute(sql, params)]


def get_cases(conn, status=None):
    sql = "SELECT * FROM cases"
    params = []
    if status:
        sql += " WHERE status = ?"
        params.append(status)
    sql += " ORDER BY created"
    return [dict(r) for r in conn.execute(sql, params)]


def get_case_notes(conn, case_id):
    return [dict(r) for r in conn.execute(
        "SELECT * FROM case_notes WHERE case_id = ? ORDER BY created", (case_id,))]


def get_reviews(conn):
    return [dict(r) for r in conn.execute("SELECT * FROM reviews ORDER BY created DESC")]


def update_alert_status(conn, alert_id, status):
    conn.execute("UPDATE alerts SET status = ? WHERE alert_id = ?", (status, alert_id))


def update_case_status(conn, case_id, status):
    conn.execute(
        "UPDATE cases SET status = ?, updated = ? WHERE case_id = ?",
        (status, datetime.now().isoformat(), case_id),
    )


def default_db_path():
    return Path(__file__).resolve().parent.parent / "finshield.db"
