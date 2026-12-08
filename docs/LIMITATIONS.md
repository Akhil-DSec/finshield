# FinShield — Limitations and future work

## Known limitations

- **Synthetic data only.** Every account, transaction, login, card and
  merchant is invented. No real banking data, no production integration,
  no fraud-prevention claim.
- **ML is a lab demo.** IsolationForest on four features. No accuracy,
  precision, recall, or false-positive rate has been measured or is
  claimed. It is not a production fraud model.
- **Rule thresholds are illustrative.** The 3× baseline / $5,000 floor,
  velocity and card-testing windows are reasonable lab choices, not
  tuned against real fraud data.
- **No live Splunk testing.** Splunk HEC, SPL queries, dashboard XML and
  alerts are configuration only. No Splunk instance exists in this
  environment; no search, dashboard, or alert has been executed, and no
  Splunk screenshot exists. See `spl/INGESTION.md` for what to test in a
  trial.
- **Dashboard screenshots exist.** Real screenshots of the live dashboard
  and Transaction Monitor are in `docs/screenshots/` (dashboard.png,
  transactions.png), captured from the running app with a headless browser.
- **Authentication is not implemented** in the Streamlit app (demo
  analyst identity is hard-coded as "analyst"). Do not expose it
  publicly.
- **SQLite only.** PostgreSQL migration is not implemented.
- **Case management in the dashboard is session-backed for notes**;
  durable case state lives in SQLite via the CLI/seed path.
- **No PII handling.** The synthetic data contains invented names and
  emails at `example.test`; nothing here is suitable for real customer
  data and no real PII was used.

## Future improvements

- Add login authentication and role-based access to the Streamlit app.
- Add a PostgreSQL option and Alembic migrations.
- Add per-account adaptive baselines (rolling 30-day mean/std) instead
  of fixed seeded baselines.
- Add device-fingerprint and IP-velocity rules.
- Add unit tests for the Streamlit page logic via `streamlit.testing`.
- Test the Splunk integration end-to-end in a Splunk Enterprise trial
  and capture real screenshots of searches, dashboard, and alerts.
- Add an export of cases to PDF.
- Add a scheduled job that re-scores open cases as new transactions arrive.
