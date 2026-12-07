"""Read-only FastAPI endpoints for FinShield."""

from fastapi import FastAPI

from . import database
from .splunk_hec import SplunkHECClient

app = FastAPI(title="FinShield API", version="1.0.0")
_hec = SplunkHECClient()


@app.get("/health")
def health():
    return {"status": "ok", "splunk": _hec.get_status()["mode"]}


@app.get("/dashboard")
def dashboard():
    conn = database.connect(database.default_db_path())
    txns = database.get_transactions(conn)
    alerts = database.get_alerts(conn)
    cases = database.get_cases(conn)
    return {
        "transactions": len(txns),
        "alerts": len(alerts),
        "cases": len(cases),
        "open_alerts": len([a for a in alerts if a["status"] == "Open"]),
        "flagged_amount": round(sum(
            t["amount"] for t in txns
            if any(a["txn_id"] == t["txn_id"] for a in alerts)), 2),
    }


@app.get("/alerts")
def alerts(severity: str | None = None):
    conn = database.connect(database.default_db_path())
    return database.get_alerts(conn, severity=severity)


@app.get("/cases")
def cases(status: str | None = None):
    conn = database.connect(database.default_db_path())
    return database.get_cases(conn, status=status)
