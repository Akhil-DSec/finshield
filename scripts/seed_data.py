"""Seed the FinShield SQLite database from the mixed-week dataset."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src import database
from src.cases import group_alerts_into_cases
from src.detection import run_all_rules
from src.ml import score_transactions
from src.risk import ML_WEIGHT, SEVERITY_WEIGHTS
from src.transactions import generate_mixed_week

if __name__ == "__main__":
    db_path = database.default_db_path()
    if db_path.exists():
        db_path.unlink()
    conn = database.connect(db_path)
    accounts, txns, logins = generate_mixed_week()
    for a in accounts:
        database.insert_account(conn, a)
    for t in txns:
        database.insert_transaction(conn, t)
    for l in logins:
        database.insert_login(conn, l)
    alerts = run_all_rules(txns, logins, accounts)
    ml_scores = score_transactions(txns, txns)
    ml_by_txn = {t.txn_id: s for t, s in zip(txns, ml_scores)}
    for a in alerts:
        if a.txn_id in ml_by_txn:
            a.risk_score = int(min(100, SEVERITY_WEIGHTS[a.severity]
                                   + ML_WEIGHT * ml_by_txn[a.txn_id]))
    for a in alerts:
        database.insert_alert(conn, a)
    for c in group_alerts_into_cases(alerts):
        database.insert_case(conn, c)
    conn.commit()
    print(f"Seeded {db_path}: {len(txns)} transactions, {len(logins)} logins, "
          f"{len(alerts)} alerts, {len(group_alerts_into_cases(alerts))} cases")
