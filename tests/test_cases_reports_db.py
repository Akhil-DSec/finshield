"""Tests for cases, reviews, reports, and the database layer."""

import json
from pathlib import Path

import pytest

from src import database
from src.cases import (REVIEW_DECISIONS, create_case, group_alerts_into_cases,
                       transition_case)
from src.detection import run_all_rules
from src.models import Alert
from src.reports import console_report, summarise, to_json, to_markdown
from src.transactions import generate_mixed_week, make_accounts


def _alert(aid, acc, rule="velocity", sev="High", score=68):
    from datetime import datetime
    return Alert(alert_id=aid, account_id=acc, txn_id="TXN-1", rule=rule,
                 severity=sev, risk_score=score, timestamp=datetime(2026, 12, 7, 8, 0),
                 description="test")


def test_create_case_defaults_open():
    c = create_case("CASE-001", "ACC-1001", ["ALR-1"], "Test case")
    assert c.status == "Open"
    assert c.alert_ids == ["ALR-1"]


def test_transition_valid_path():
    c = create_case("CASE-001", "ACC-1001", [], "Test")
    transition_case(c, "Investigating")
    transition_case(c, "Escalated")
    transition_case(c, "Resolved")
    transition_case(c, "Closed")
    assert c.status == "Closed"


def test_transition_invalid_raises():
    c = create_case("CASE-001", "ACC-1001", [], "Test")
    with pytest.raises(ValueError):
        transition_case(c, "Escalated")  # Open -> Escalated not allowed


def test_transition_closed_is_terminal():
    c = create_case("CASE-001", "ACC-1001", [], "Test")
    transition_case(c, "Closed")
    with pytest.raises(ValueError):
        transition_case(c, "Investigating")


def test_review_decisions_cover_workflow():
    assert REVIEW_DECISIONS == {"Approve", "Flag", "Escalate", "Close"}


def test_group_alerts_one_case_per_account():
    alerts = [_alert("A1", "ACC-1001"), _alert("A2", "ACC-1001"),
              _alert("A3", "ACC-1002", rule="card_testing", sev="Critical", score=85)]
    cases = group_alerts_into_cases(alerts)
    assert len(cases) == 2
    by_acc = {c.account_id: c for c in cases}
    assert len(by_acc["ACC-1001"].alert_ids) == 2
    assert "Card Testing" in by_acc["ACC-1002"].title


def test_summarise_counts():
    from src.transactions import generate_fraud_scenario
    _, txns, logins = generate_fraud_scenario()
    alerts = run_all_rules(txns, logins, make_accounts())
    s = summarise(alerts, txns, [])
    assert s["transactions"] == len(txns)
    assert s["alerts"] == len(alerts)
    assert s["max_risk_score"] == max(a.risk_score for a in alerts)
    assert s["flagged_amount"] > 0


def test_markdown_report_contains_alerts():
    from src.transactions import generate_fraud_scenario
    _, txns, logins = generate_fraud_scenario()
    alerts = run_all_rules(txns, logins, make_accounts())
    md = to_markdown(summarise(alerts, txns, []), alerts)
    assert "# FinShield Incident Report" in md
    assert "account_takeover" in md


def test_json_report_parses():
    from src.transactions import generate_fraud_scenario
    _, txns, logins = generate_fraud_scenario()
    alerts = run_all_rules(txns, logins, make_accounts())
    data = json.loads(to_json(summarise(alerts, txns, []), alerts))
    assert data["summary"]["alerts"] == len(alerts)
    assert len(data["alerts"]) == len(alerts)


def test_console_report_text():
    s = summarise([], [], [])
    assert "0 transactions" in console_report(s)


def test_database_roundtrip(tmp_path):
    db = tmp_path / "test.db"
    conn = database.connect(db)
    accounts, txns, logins = generate_mixed_week()
    for a in accounts:
        database.insert_account(conn, a)
    for t in txns:
        database.insert_transaction(conn, t)
    for l in logins:
        database.insert_login(conn, l)
    alerts = run_all_rules(txns, logins, accounts)
    for a in alerts:
        database.insert_alert(conn, a)
    cases = group_alerts_into_cases(alerts)
    for c in cases:
        database.insert_case(conn, c)
    database.add_case_note(conn, cases[0].case_id, "analyst", "started review")
    database.add_review(conn, txns[0].txn_id, txns[0].account_id, "Flag",
                        "analyst", "looks odd")
    conn.commit()
    assert len(database.get_transactions(conn)) == len(txns)
    assert len(database.get_alerts(conn)) == len(alerts)
    assert len(database.get_cases(conn)) == len(cases)
    assert len(database.get_case_notes(conn, cases[0].case_id)) == 1
    assert len(database.get_reviews(conn)) == 1
    assert len(database.get_logins(conn, accounts[0].account_id)) >= 0
    database.update_case_status(conn, cases[0].case_id, "Investigating")
    conn.commit()
    assert database.get_cases(conn, status="Investigating")


def test_database_alert_filter_by_severity(tmp_path):
    db = tmp_path / "test.db"
    conn = database.connect(db)
    conn.execute("INSERT INTO alerts VALUES ('A1','ACC-1001','T1','velocity','High',68,'2026-12-07T08:00:00','x','Open')")
    conn.execute("INSERT INTO alerts VALUES ('A2','ACC-1002','T2','card_testing','Critical',85,'2026-12-07T08:00:00','x','Open')")
    conn.commit()
    assert len(database.get_alerts(conn, severity="Critical")) == 1
    assert len(database.get_alerts(conn)) == 2
