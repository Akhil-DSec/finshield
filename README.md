# FinShield — Financial Cybersecurity and Fraud Monitoring

A financial cybersecurity monitoring platform built on **synthetic banking
data only**. It ingests invented transactions, logins, wires and ACH records,
runs rule-based fraud detection plus an optional IsolationForest anomaly
model, scores risk 0–100, manages fraud investigation cases, and can forward
events to Splunk via HEC.

> **Honest scope.** No real bank, no real accounts, no real card numbers
> (all card numbers are fake TEST numbers such as `4111-1111-1111-1000`).
> No production banking integration. No fraud-prevention claim. The ML
> model is a lab demonstration; no accuracy, precision, or recall is
> claimed. Splunk runs in SIMULATED mode until you connect a real Splunk
> trial and pass a connection test.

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
pytest tests/ -v
```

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
tests/                  pytest suite (40+ tests)
docs/                   architecture, install, technical, test results,
                        interview prep, resume, LinkedIn
```

## Splunk

No Splunk is installed in this environment. Configuration, queries,
dashboard and alerts are provided in `spl/` with an ingestion guide
(`spl/INGESTION.md`). Live testing against a Splunk Enterprise trial is
documented as remaining work in `docs/LIMITATIONS.md`.

## Contact

Questions or opportunities: akhil.cyg@gmail.com
