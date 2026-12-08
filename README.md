# FinShield — Financial Cybersecurity and Fraud Monitoring

A financial cybersecurity monitoring platform built on **synthetic banking
data only**. It ingests invented transactions, logins, wires and ACH records,
runs rule-based fraud detection plus an optional IsolationForest anomaly
model, scores risk 0–100, manages fraud investigation cases, and can forward
events to Splunk via HEC.

> **Scope.** No real bank, no real accounts, no real card numbers
> (all card numbers are fake TEST numbers such as `4111-1111-1111-1000`).
> No production banking integration. No fraud-prevention claim. The ML
> model is a lab demonstration; no accuracy, precision, or recall is
> claimed. Splunk runs in SIMULATED mode until you connect a real Splunk
> trial and pass a connection test.

## Dashboard & Architecture

![FinShield dashboard](docs/screenshots/dashboard.png)

![FinShield architecture](docs/architecture.png)

The dashboard shows the live Streamlit app running against the seeded
mixed-week dataset; the architecture diagram maps the ingestion,
detection, risk-scoring, case-management, and Splunk-forwarding layers.
Additional screenshots (alerts by rule, ML anomaly scores, transaction
monitor) are in `docs/screenshots/`.

## Features

- Synthetic banking transaction ingestion (accounts, cards, merchants,
  wires, ACH, ATM, logins) — deterministic, seed 42
- Six rule-based detections: large amount vs baseline, velocity, card
  testing, large wire to new beneficiary, unusual login location,
  account takeover (reset → foreign login → high-value transaction)
- Optional IsolationForest anomaly scoring (scikit-learn), labelled as a
  lab model
- Risk scoring 0–100 combining rule severity and ML score
- Fraud case management with enforced status transitions and
  investigation notes
- Transaction review workflow: Approve / Flag / Escalate / Close
- Account activity monitoring and incident history
- Streamlit dashboard + read-only FastAPI endpoints
- Splunk HEC client (stdlib only), index `fin_sec`, 12 SPL queries,
  dashboard XML, 3 saved-search alerts

## Quick start

```bash
python -m venv .venv
.venv\Scripts\activate        # Windows
# source .venv/bin/activate   # Linux/macOS
pip install -r requirements.txt
python scripts/seed_data.py
streamlit run app.py
```

See `docs/INSTALLATION.md` for the full guide.

## Run the CLI

```bash
python cli.py analyze --dataset mixed
python cli.py analyze --dataset fraud --format markdown --out reports/fraud_report.md
```

## Tests

```bash
.venv/bin/python -m pytest tests/ -q
```

56 pytest tests across 4 files, all passing. Full results, including
per-dataset CLI output and smoke-test results, are in
`docs/TEST_RESULTS.md`. Fraud scenario: 57 transactions, 11 alerts,
5 cases, all six rules firing. Normal week: 500 transactions, 0 alerts.

## QA, Rule Tuning, and Edge-Case Resolution

Testing caught real defects before release; each was fixed and
re-verified rather than worked around.

| Failure found | Cause | Fix | Verification |
|---|---|---|---|
| First pytest run: 55 passed, 1 failed | A test asserted the fraud scenario had ≥4 logins; the scenario has 3 | Corrected the test assertion to `== 3` (the test was wrong, not the detection code) | Re-run clean: 56 passed |
| `pip install -r requirements.txt` rejected | `requirements.txt` contained a stray `Python` line | Removed the stray line | Clean install, 56 tests passing |
| Splunk HEC test with a dummy token and no Splunk running | Connection refused (`[Errno 111]`); no live Splunk in this environment | Client falls back to SIMULATED mode instead of crashing | `test_connection` returns `ok: False`, mode stays SIMULATED; covered by tests in `tests/test_splunk.py` |

Build history is recorded in `DEVELOPMENT_LOG.md`; ownership and
authorship notes are in `docs/OWNERSHIP.md`.

## Known Limitations & Production Considerations

- **Deterministic burst datasets.** The seeded fraud scenario uses
  concentrated bursts (e.g. card testing, velocity) so rule thresholds
  are verifiable and regressions are caught in CI. A production system
  facing low-and-slow evasion would need rolling baselines, stateful
  entity risk scoring, or UEBA — none of which this lab implements.
- **Rule thresholds are illustrative.** The 3× baseline / $5,000 floor
  and the velocity and card-testing windows are reasonable lab choices,
  not tuned against real fraud data.
- **Splunk integration is configuration, validated offline.** The
  `.conf` files parse, the dashboard XML parses, and the HEC client is
  tested for safe fallback to SIMULATED mode when no Splunk is
  reachable. No search, dashboard, or alert has been executed against a
  live Splunk instance. Live verification against a Splunk Enterprise
  trial is documented in `spl/INGESTION.md` and remains to be done.
- **ML is a lab demo.** IsolationForest on four features. No accuracy,
  precision, recall, or false-positive rate has been measured or is
  claimed.
- **No authentication** in the Streamlit app (demo analyst identity is
  hard-coded as "analyst"). Do not expose it publicly.
- **SQLite only.** PostgreSQL migration is not implemented.

See `docs/LIMITATIONS.md` for the full list.

## Project layout

```
app.py                  Streamlit dashboard
cli.py                  CLI analysis + reports
src/                    models, database, transactions, detection, ml,
                        risk, cases, reports, splunk_hec, api
spl/                    indexes.conf, sourcetypes.conf, queries.spl,
                        dashboards/, alerts/, INGESTION.md
scripts/                generate_sample_data.py, seed_data.py, make_diagrams.py
data/                   normal_week.json, fraud_scenario.json, mixed_week.json
tests/                  pytest suite (56 tests)
docs/                   architecture, install, technical, test results,
                        test cases, limitations, ownership
```

## Splunk

No Splunk is installed in this environment. Configuration, queries,
dashboard and alerts are provided in `spl/` with an ingestion guide
(`spl/INGESTION.md`). Live testing against a Splunk Enterprise trial is
documented as remaining work in `docs/LIMITATIONS.md`.

## Contact

Questions or opportunities: akhil.cyg@gmail.com
