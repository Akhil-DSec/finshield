"""FinShield — Financial Cybersecurity and Fraud Monitoring (Streamlit).

Synthetic banking data only. No real accounts, no production banking
integration, no fraud-prevention claim. ML scores are a lab demo.
"""

import os
from pathlib import Path

import pandas as pd
import streamlit as st

from src import database
from src.cases import transition_case, group_alerts_into_cases
from src.detection import run_all_rules
from src.ml import score_transactions
from src.models import Case
from src.splunk_hec import SplunkHECClient
from src.transactions import generate_mixed_week, make_accounts

ROOT = Path(__file__).resolve().parent
DB_PATH = ROOT / "finshield.db"

st.set_page_config(page_title="FinShield — Financial Fraud Monitoring",
                   layout="wide")


def get_conn():
    # Fresh connection on every call. Streamlit may run each rerun on a
    # different thread, and a sqlite3 connection can only be used in the
    # thread that created it — caching it in session_state crashed page
    # switches with sqlite3.ProgrammingError. The previous run's
    # connection is discarded when the module-level `conn` is reassigned
    # and closed by garbage collection. (src/api.py already opens a
    # fresh connection per call.)
    return database.connect(DB_PATH)


def ensure_seeded():
    conn = get_conn()
    if database.get_transactions(conn):
        return
    accounts, txns, logins = generate_mixed_week()
    for a in accounts:
        database.insert_account(conn, a)
    for t in txns:
        database.insert_transaction(conn, t)
    for l in logins:
        database.insert_login(conn, l)
    alerts = run_all_rules(txns, logins, accounts)
    # Blend ML anomaly scores into risk scores (lab demo)
    try:
        ml_scores = score_transactions(txns, txns)
        ml_by_txn = {t.txn_id: s for t, s in zip(txns, ml_scores)}
        for a in alerts:
            if a.txn_id in ml_by_txn:
                from src.risk import SEVERITY_WEIGHTS, ML_WEIGHT
                a.risk_score = int(min(100, SEVERITY_WEIGHTS[a.severity]
                                       + ML_WEIGHT * ml_by_txn[a.txn_id]))
    except Exception:
        pass
    for a in alerts:
        database.insert_alert(conn, a)
    for c in group_alerts_into_cases(alerts):
        database.insert_case(conn, c)
    conn.commit()


ensure_seeded()
conn = get_conn()
txns = database.get_transactions(conn)
alerts = database.get_alerts(conn)
cases = database.get_cases(conn)
accounts = database.get_accounts(conn)

st.title("FinShield — Financial Cybersecurity & Fraud Monitoring")
st.caption("Synthetic banking data only. Lab demonstration — not a production "
           "fraud system and not connected to any real bank.")

page = st.sidebar.selectbox(
    "Navigate",
    ["Dashboard", "Transaction Monitor", "Fraud Case Queue", "Case Detail",
     "Account Activity", "Incident History", "Splunk Integration"])

if page == "Dashboard":
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Transactions", len(txns))
    c2.metric("Alerts", len(alerts))
    c3.metric("Open cases", len([c for c in cases if c["status"] == "Open"]))
    flagged = sum(t["amount"] for t in txns
                  if any(a["txn_id"] == t["txn_id"] for a in alerts))
    c4.metric("Flagged amount", f"${flagged:,.2f}")
    df = pd.DataFrame(txns)
    df["timestamp"] = pd.to_datetime(df["timestamp"])
    st.subheader("Transactions by type")
    st.bar_chart(df.groupby("txn_type")["amount"].sum())
    st.subheader("Alerts by rule")
    if alerts:
        st.bar_chart(pd.DataFrame(alerts)["rule"].value_counts())
    st.subheader("Risk score distribution")
    if alerts:
        st.bar_chart(pd.DataFrame(alerts)["risk_score"])

elif page == "Transaction Monitor":
    df = pd.DataFrame(txns)
    risk = {a["txn_id"]: a["risk_score"] for a in alerts}
    df["risk_score"] = df["txn_id"].map(risk).fillna(0).astype(int)
    df["flagged"] = df["txn_id"].isin(risk)
    st.subheader("Transactions (highest risk first)")
    st.dataframe(df.sort_values("risk_score", ascending=False),
                 use_container_width=True)
    sel = st.selectbox("Review a transaction",
                       df.sort_values("risk_score", ascending=False)["txn_id"])
    decision = st.selectbox("Decision", ["Approve", "Flag", "Escalate", "Close"])
    note = st.text_input("Review note", "")
    if st.button("Submit review"):
        row = next(t for t in txns if t["txn_id"] == sel)
        database.add_review(conn, sel, row["account_id"], decision,
                            "analyst", note)
        conn.commit()
        st.success(f"Recorded {decision} for {sel}.")

elif page == "Fraud Case Queue":
    status = st.selectbox("Filter by status",
                          ["All"] + sorted({c["status"] for c in cases}))
    shown = cases if status == "All" else [c for c in cases if c["status"] == status]
    st.dataframe(pd.DataFrame(shown), use_container_width=True)

elif page == "Case Detail":
    if not cases:
        st.info("No cases yet.")
    else:
        cid = st.selectbox("Case", [c["case_id"] for c in cases])
        case = next(c for c in cases if c["case_id"] == cid)
        st.subheader(case["title"])
        st.write(f"Account: {case['account_id']} | Status: {case['status']}")
        alert_ids = __import__("json").loads(case["alert_ids"])
        st.write("Alerts:", ", ".join(alert_ids))
        case_txns = [t for t in txns if t["account_id"] == case["account_id"]]
        st.subheader("Account transaction timeline")
        st.dataframe(pd.DataFrame(case_txns).sort_values("timestamp"),
                     use_container_width=True)
        st.subheader("Investigation notes")
        for n in database.get_case_notes(conn, cid):
            st.write(f"- {n['created'][:19]} — {n['author']}: {n['note']}")
        new_note = st.text_input("Add a note", "")
        if st.button("Save note") and new_note:
            database.add_case_note(conn, cid, "analyst", new_note)
            conn.commit()
            st.success("Note saved.")
        new_status = st.selectbox("Move case to",
                                  ["Investigating", "Escalated", "Resolved", "Closed"])
        if st.button("Update status"):
            try:
                obj = Case(case_id=case["case_id"], account_id=case["account_id"],
                           alert_ids=alert_ids, status=case["status"],
                           title=case["title"])
                transition_case(obj, new_status)
                database.update_case_status(conn, cid, new_status)
                conn.commit()
                st.success(f"Case moved to {new_status}.")
            except ValueError as e:
                st.error(str(e))

elif page == "Account Activity":
    acc = st.selectbox("Account", [a["account_id"] for a in accounts])
    info = next(a for a in accounts if a["account_id"] == acc)
    st.write(f"Customer: {info['customer_name']} | Type: {info['account_type']} "
             f"| Balance: ${info['balance']:,.2f} | Card: {info['card_number']} (TEST)")
    st.dataframe(pd.DataFrame([t for t in txns if t["account_id"] == acc]),
                 use_container_width=True)
    st.subheader("Logins")
    st.dataframe(pd.DataFrame(database.get_logins(conn, acc)),
                 use_container_width=True)

elif page == "Incident History":
    st.subheader("Alerts")
    st.dataframe(pd.DataFrame(alerts), use_container_width=True)
    st.subheader("Reviews")
    st.dataframe(pd.DataFrame(database.get_reviews(conn)),
                 use_container_width=True)

elif page == "Splunk Integration":
    client = SplunkHECClient(
        url=os.environ.get("SPLUNK_HEC_URL", "https://localhost:8088"),
        token=os.environ.get("SPLUNK_HEC_TOKEN"),
        verify_ssl=os.environ.get("SPLUNK_VERIFY_SSL", "false").lower() == "true")
    st.subheader("Splunk HEC status")
    st.write(client.get_status())
    if st.button("Test Splunk connection"):
        ok, msg = client.test_connection()
        st.success(msg) if ok else st.error(msg)
    st.caption("SPL queries, dashboard XML, alerts and ingestion docs live in "
               "spl/. No Splunk is installed here; live testing is remaining work.")
