# FinShield — Ownership

This project was built by **Akhil Reddy Bade** (GitHub: Akhil-DSec) as a
portfolio lab project. All code, synthetic data, detection rules, tests,
documentation and Splunk configuration in this repository were written
by the author for learning and demonstration.

## What is original work

- All Python source code (`src/`, `app.py`, `cli.py`, `scripts/`).
- The synthetic data generator and the three datasets.
- All six detection rules, the risk-scoring formula, and the case
  workflow.
- The IsolationForest integration and its scoring normalisation.
- All 12 SPL queries, the dashboard XML, and the saved-search alerts.
- All tests and documentation.

## What is not claimed

- No employment at a bank or financial institution.
- No production fraud system, no real customer data, no real fraud
  investigations.
- No certification (no CFE, no CAMS, no Splunk certification).
- No measured detection accuracy.

## How to verify it is mine

- Run the tests: `pytest tests/ -v`.
- Run the CLI: `python cli.py analyze --dataset fraud`.
- Run the app: `streamlit run app.py`.
- Read the code: detection rules are in `src/detection.py`, the ML
  model in `src/ml.py`, the HEC client in `src/splunk_hec.py`.
