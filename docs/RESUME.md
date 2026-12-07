# FinShield — Resume

## Project description

**FinShield — Financial Cybersecurity and Fraud Monitoring** (Python,
Streamlit, FastAPI, SQLite, pandas, scikit-learn, Splunk HEC).
A monitoring platform built entirely on synthetic banking data that
ingests invented transactions, logins, wires and ACH records, detects
fraud patterns with six rule-based detectors plus an IsolationForest
anomaly model, scores risk 0–100, and manages fraud investigation cases
through a review workflow. Splunk integration via HEC (index `fin_sec`)
with 12 SPL queries, a dashboard, and 3 saved-search alerts; Splunk runs
in SIMULATED mode until a live trial connection is tested.

## Resume bullets

1. Built a financial fraud-monitoring platform in Python/Streamlit/SQLite
   that ingests synthetic banking transactions, logins, wires and ACH
   records (deterministic, seed 42; 500 transactions/week) and presents
   a live dashboard, transaction monitor, and fraud case queue.
2. Implemented six rule-based detectors — large-amount vs account
   baseline, transaction velocity, card testing, large wire to a new
   beneficiary, unusual login location, and account takeover
   (password reset → foreign login → high-value transaction within
   60 minutes) — with unit tests for trigger, non-trigger, and boundary
   cases for each rule.
3. Integrated an IsolationForest anomaly model (scikit-learn) as an
   optional lab scorer over four features (log amount, hour, wire/ATM
   flags), blended into a 0–100 risk score where the model contributes
   at most 30 points; documented as a lab demo with no accuracy claim.
4. Built a fraud case-management workflow with enforced status
   transitions (Open → Investigating → Escalated/Resolved → Closed),
   investigation notes, and a transaction review workflow
   (Approve / Flag / Escalate / Close) backed by SQLite.
5. Wrote a stdlib-only Splunk HEC client with SIMULATED default and REAL
   mode only after a successful in-session connection test, plus 12 SPL
   queries, a Simple XML dashboard, and 3 saved-search alerts for the
   `fin_sec` index; documented the untested live-Splunk steps.
6. Delivered a 40+ test pytest suite, a CLI producing console/JSON/
   Markdown incident reports, and read-only FastAPI endpoints
   (`/health`, `/dashboard`, `/alerts`, `/cases`); verified with real
   test runs recorded in `docs/TEST_RESULTS.md`.

## Honest scope

Synthetic banking data only; no real accounts, cards, or customers. No
production banking integration and no fraud-prevention claim. No live
Splunk testing yet. All figures in `docs/TEST_RESULTS.md` come from
actual test and CLI runs.
