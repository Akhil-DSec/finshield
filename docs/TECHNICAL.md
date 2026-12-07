# FinShield — Technical documentation

## Modules

- `src/models.py` — dataclasses: Account, Transaction, LoginEvent,
  Alert, Case. Card numbers are fake TEST numbers only.
- `src/database.py` — SQLite schema and CRUD helpers (accounts,
  transactions, logins, alerts, cases, case_notes, reviews).
- `src/transactions.py` — deterministic synthetic generator (seed 42).
  `generate_normal_week` (500 txns, 200 logins, no injected fraud),
  `generate_fraud_scenario` (six injected patterns), `generate_mixed_week`
  (normal + fraud on day 4).
- `src/detection.py` — six rules; `run_all_rules()` returns alerts sorted
  by risk score. Rules read only transaction/login fields.
- `src/ml.py` — IsolationForest (100 trees, contamination 0.05).
  Features: log1p(amount), hour of day, wire flag, ATM flag. Scores are
  min-max normalised to 0–100 within the scored set.
- `src/risk.py` — severity weights, ML weight 0.3, cap 100, bands.
- `src/cases.py` — case creation, enforced transitions
  (Open → Investigating → Escalated/Resolved → Closed), grouping of
  alerts into one case per account, review decisions.
- `src/reports.py` — summary dict, console / JSON / Markdown output.
- `src/splunk_hec.py` — stdlib HEC client; SIMULATED by default; REAL
  only after `test_connection()` succeeds in the current process.
- `src/api.py` — FastAPI read-only endpoints.
- `app.py` — Streamlit: 7 pages (Dashboard, Transaction Monitor,
  Fraud Case Queue, Case Detail, Account Activity, Incident History,
  Splunk Integration).
- `cli.py` — `analyze --dataset {normal|fraud|mixed} --format
  {console|json|markdown} [--out file]`.

## Datasets

| Dataset | Transactions | Logins | Injected fraud |
|---|---|---|---|
| normal_week | 500 | 200 | none |
| fraud_scenario | 57 | 3 | 6 patterns |
| mixed_week | 507 | 183 | fraud scenario on day 4 |

## Design decisions

- Detection never reads `is_fraud_injected`; that flag exists only so
  tests and reports can describe the data.
- Velocity and card-testing rules emit one alert per burst, not one per
  transaction, to keep the queue readable.
- ML is deliberately a small, transparent model: four features, no
  accuracy claims, and it can only add up to 30 risk points.
- The HEC client uses only the standard library so Splunk integration
  has no extra dependency and fails safely to SIMULATED mode.
