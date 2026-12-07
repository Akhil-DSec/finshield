# FinShield — Test cases

Test suite: `tests/` — run with `pytest tests/ -v`.

## test_detection.py (23 tests)

| Test | What it checks |
|---|---|
| large_amount triggers | $9,000 vs $100 baseline mean alerts |
| large_amount below floor | 4× baseline but <$5,000 → no alert |
| large_amount below multiplier | $6,000 vs $5,000 mean → no alert |
| large_amount boundary 3× | exactly 3× mean → no alert |
| velocity triggers | 7 txns in 7 min → 1 alert |
| velocity below threshold | 5 txns → no alert |
| velocity spread out | 7 txns 30 min apart → no alert |
| card_testing triggers | 6 × $1.99 in 6 min → Critical |
| card_testing large amounts | 6 × $50 → no alert |
| card_testing below count | 4 × $1.99 → no alert |
| wire_new_beneficiary triggers | $25,000 wire to "New Overseas Beneficiary" → Critical |
| wire known beneficiary | $25,000 to "Acme Payroll" → no alert |
| wire below amount | $5,000 to new beneficiary → no alert |
| unusual_location txn | Lagos, NG txn → alert |
| unusual_location usual country | Chicago, US txn → no alert |
| unusual_location login | Moscow login → alert |
| account_takeover triggers | reset → foreign login → $4,200 txn in 60 min → Critical |
| ATO no foreign login | reset only → no alert |
| ATO no reset | foreign login only → no alert |
| ATO small txn | $50 txn after reset+foreign login → no alert |
| normal week zero alerts | 500 txns, 200 logins → 0 alerts |
| fraud scenario all rules | all 6 rules fire, ≥6 alerts |
| mixed week has alerts | ≥6 alerts incl. Critical |

## test_transactions_ml_risk.py (15 tests)

- 10 accounts, fake TEST card numbers, unique account IDs
- Normal week deterministic across runs; 500 txns / 200 logins; no fraud markers
- Fraud scenario has injected markers; mixed week larger than normal
- Risk scoring: 0 with no rules, 40 for one Critical, 70 for Critical+High,
  capped at 100, ML contribution 0.3×score, ML clamped
- Risk bands at 80/60/40 boundaries
- ML: scores in 0–100, deterministic, fraud-scenario median score higher
  than normal-week median (trained on normal data)

## test_cases_reports_db.py (12 tests)

- Case defaults to Open; valid transition path to Closed; invalid
  transition raises; Closed is terminal
- Review decisions are exactly Approve/Flag/Escalate/Close
- One case per account when grouping alerts
- Summary counts, Markdown contains rule names, JSON parses, console
  report text
- SQLite round-trip: accounts, txns, logins, alerts, cases, notes,
  reviews; severity filter

## test_splunk.py (6 tests)

- Default mode SIMULATED; no token → test fails, stays SIMULATED;
  send without token is a no-op
- Mocked HTTP 200 → test succeeds, mode flips to REAL
- Mocked connection refused → stays SIMULATED
- send_alert posts to `/services/collector/event` with sourcetype
  `fin:fraud` and index `fin_sec`

## Manual checks (not automated)

- Streamlit smoke test: app serves HTTP 200 (see TEST_RESULTS.md).
- Splunk: NOT tested live — see spl/INGESTION.md.
