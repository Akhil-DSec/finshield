# FinShield — LinkedIn

## Headline (for the project entry)

FinShield — Financial Cybersecurity & Fraud Monitoring | Python, Streamlit,
SQLite, scikit-learn, Splunk HEC

## About this project

FinShield is a fraud-monitoring lab I built on synthetic banking data. It
ingests invented transactions, logins, wires and ACH records, detects six
fraud patterns with rule-based detectors plus an IsolationForest anomaly
model, scores every alert 0–100, and manages investigations through a
case queue with notes and a review workflow. It also ships Splunk
integration: an HEC client, 12 SPL queries, a dashboard, and alerts for
a `fin_sec` index.

Everything is synthetic — no real bank, no real accounts, no production
integration — and the ML model is a lab demo with no accuracy claim. The
point of the project is to show the engineering: deterministic data
generation, tested detection rules, risk scoring, case workflow, and
honest documentation of what was and was not tested live.

## What I built

- 6 rule-based fraud detectors with trigger/non-trigger/boundary tests
- IsolationForest anomaly scoring blended into a 0–100 risk score
- Fraud case management with enforced status transitions + notes
- Transaction review workflow (Approve / Flag / Escalate / Close)
- Streamlit dashboard + read-only FastAPI endpoints + CLI reports
- Splunk HEC client (SIMULATED until a live test passes), 12 SPL
  queries, dashboard XML, 3 saved-search alerts
- 40+ pytest tests, all passing (see docs/TEST_RESULTS.md)

## Post idea

Built FinShield — a financial fraud-monitoring lab on synthetic banking
data. Six detection rules, an IsolationForest anomaly model, risk
scoring, and a full case workflow, plus Splunk HEC integration. No real
bank data, no accuracy claims — just tested code and honest docs.
Repo: https://github.com/Akhil-DSec/finshield
