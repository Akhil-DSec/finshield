# FinShield — Interview preparation

## GitHub description

Financial cybersecurity and fraud monitoring on synthetic banking data:
six rule-based detectors, IsolationForest anomaly scoring, 0–100 risk
scores, fraud case workflow, Streamlit + FastAPI, Splunk HEC integration
with 12 SPL queries. Lab demo — no real bank data, no accuracy claims.

## 2-minute recruiter explanation

"FinShield is a financial fraud-monitoring platform I built in Python
with Streamlit, SQLite, and scikit-learn — entirely on synthetic banking
data. It generates a week of invented transactions, logins, wires, and
ACH records, then runs six rule-based detectors: large amounts against a
per-account baseline, transaction velocity, card testing, large wires to
new beneficiaries, unusual login locations, and account takeover. An
IsolationForest model adds an anomaly score, everything is combined into
a 0–100 risk score, and alerts become investigation cases with notes and
a review workflow. It also ships Splunk integration — an HEC client, 12
SPL queries, a dashboard, and alerts. I wrote 40-plus tests, and the
docs are explicit about what is synthetic and what hasn't been tested
live in Splunk yet."

## 5-minute technical demonstration

1. **Data** — `python scripts/generate_sample_data.py`: three datasets,
   deterministic seed 42, 10 invented accounts, fake TEST card numbers.
2. **CLI** — `python cli.py analyze --dataset fraud`: shows the six
   injected fraud patterns producing alerts across all six rules.
3. **Rules** — open `src/detection.py`: thresholds, the 60-minute
   account-takeover window, one alert per burst.
4. **ML** — `src/ml.py`: IsolationForest on four features, scores
   normalised 0–100, contributes at most 30 risk points.
5. **App** — `streamlit run app.py`: dashboard KPIs, transaction monitor
   sorted by risk, case queue, case detail with timeline and notes,
   review workflow.
6. **Splunk** — `spl/queries.spl` and the HEC client: SIMULATED by
   default, REAL only after a live test; explain what remains to test
   in a trial.

## 30 technical Q&A

**Q1. What problem does FinShield solve?**
A: It demonstrates how a bank-style fraud monitoring pipeline works —
ingestion, detection, risk scoring, case management — on synthetic data,
so the engineering can be shown without any real customer data.

**Q2. Why synthetic data?**
A: Real banking data is regulated and private. Synthetic data lets me
build and test the full pipeline deterministically while being honest
about what the system has actually seen.

**Q3. How is the data generated?**
A: `src/transactions.py` uses Python's `random` with seed 42. Normal
behaviour is Gaussian around a per-account baseline mean; fraud patterns
are injected explicitly in the fraud scenario.

**Q4. What are the six detection rules?**
A: Large amount vs baseline, velocity, card testing, large wire to a new
beneficiary, unusual login location, and account takeover.

**Q5. How does the large-amount rule avoid false positives on rich accounts?**
A: It compares against the account's own baseline mean (3×) and also
requires the amount to exceed a $5,000 floor.

**Q6. Why one alert per velocity burst instead of one per transaction?**
A: A burst of 7 transactions would otherwise create 7 near-identical
alerts. One alert per burst keeps the queue usable; the count is in the
description.

**Q7. What is card testing?**
A: Fraudsters test a stolen card with many tiny authorisations before a
big purchase. The rule flags more than 4 sub-$5 purchases in 5 minutes.

**Q8. How does the account-takeover rule work?**
A: It looks for a password reset, then a login from outside the US,
then a transaction over $1,000 — all within 60 minutes of the reset.

**Q9. What is the risk score formula?**
A: Severity weights (Critical 40, High 30, Medium 20, Low 10) summed
across triggered rules, plus 0.3 × the ML anomaly score, capped at 100.

**Q10. Why does ML contribute at most 30 points?**
A: So an unvalidated lab model can never by itself create a Critical
alert. Rules — which are transparent and tested — dominate the score.

**Q11. What features does the IsolationForest use?**
A: log1p(amount), hour of day, wire flag, ATM flag. Four simple,
explainable features.

**Q12. What accuracy does the ML model achieve?**
A: None is claimed. It is a lab demo; no precision/recall was measured
because there is no labelled real-world ground truth. The tests only
check that it runs, is deterministic, and scores fraud-scenario
transactions higher than normal ones on median.

**Q13. How are cases created?**
A: Alerts are grouped by account — one case per account — titled with
the highest-risk rule. See `src/cases.py`.

**Q14. What are the valid case transitions?**
A: Open → Investigating → Escalated/Resolved → Closed. Closed is
terminal; invalid moves raise ValueError and are tested.

**Q15. What is the transaction review workflow?**
A: An analyst picks a transaction and records Approve, Flag, Escalate,
or Close with a note; reviews are stored in SQLite with a timestamp.

**Q16. What does the Streamlit app show?**
A: Dashboard KPIs, a transaction monitor sorted by risk, a case queue
with status filters, case detail with timeline and notes, account
activity, incident history, and a Splunk status page.

**Q17. What do the FastAPI endpoints do?**
A: Read-only: `/health`, `/dashboard`, `/alerts`, `/cases`. They read
from the same SQLite database as the app.

**Q18. How does the Splunk HEC client work?**
A: `src/splunk_hec.py` uses only the standard library (`urllib`). It
posts JSON events to `/services/collector/event` with index `fin_sec`
and sourcetype `fin:transactions` / `fin:auth` / `fin:fraud`.

**Q19. What does SIMULATED vs REAL mean?**
A: SIMULATED is the default: no token, nothing is sent. REAL is set
only after `test_connection()` succeeds in the current process — a
health check plus a test event.

**Q20. What happens if Splunk is down?**
A: `test_connection()` returns a clear error (e.g. connection refused),
the mode stays SIMULATED, and the app keeps working. That failure path
is tested with a mocked refused connection.

**Q21. What SPL queries did you write?**
A: Twelve, in `spl/queries.spl`: high-risk transactions, velocity,
account-takeover sequence, foreign logins, card testing, large wires,
top transactions, alerts over time, flagged amount per account, failed
logins, after-hours high-value transactions, and cross-rule correlation.

**Q22. How would you test the Splunk integration for real?**
A: Install a Splunk Enterprise trial, create the `fin_sec` index,
enable HEC, create a token, set the env vars, press Test in the app,
then run the queries, import the dashboard XML, and enable the saved
searches. Documented in `spl/INGESTION.md`.

**Q23. Why SQLite instead of PostgreSQL?**
A: SQLite is enough for a single-user lab demo and keeps setup to one
file. PostgreSQL is listed as future work with migrations.

**Q24. How do you know the normal week is clean?**
A: There is a test: `generate_normal_week()` produces 500 transactions
and 200 logins and `run_all_rules()` returns zero alerts.

**Q25. How do you know the fraud scenario works?**
A: A test asserts all six rules fire on it, and the CLI run records the
real alert counts in `docs/TEST_RESULTS.md`.

**Q26. What would you add next?**
A: Live Splunk testing, authentication in the Streamlit app, adaptive
per-account baselines, device-fingerprint rules, and a PostgreSQL
option.

**Q27. What is the biggest limitation?**
A: Nothing here has seen real fraud. Thresholds are illustrative, the
ML model is unvalidated, and Splunk has not been tested live. The docs
say so explicitly.

**Q28. How is this different from your SOC/XDR lab?**
A: That lab detects endpoint/network attacks with MITRE ATT&CK mapping.
FinShield detects financial fraud patterns — velocity, card testing,
wires, account takeover — with risk scoring and a fraud case workflow.

**Q29. Could this prevent real fraud?**
A: No — and I don't claim that. It is a demonstration of detection,
scoring, and case management on synthetic data.

**Q30. How can a recruiter verify this is your work?**
A: Run `pytest tests/ -v`, run `python cli.py analyze --dataset fraud`,
run the Streamlit app, and read `src/detection.py` and `src/ml.py`.
The ownership statement is in `docs/OWNERSHIP.md`.
