# FinShield — Development log

## 2026-12-07 — Initial build

- Created project skeleton under `Cybersecurity-Industry-Portfolio/finshield/`.
- Implemented `src/models.py`, `src/database.py`, `src/transactions.py`
  (deterministic synthetic generator, seed 42; 10 accounts, 3 datasets).
- Implemented `src/detection.py` — six rules: large_amount, velocity,
  card_testing, wire_new_beneficiary, unusual_location, account_takeover.
- Implemented `src/ml.py` — IsolationForest (100 trees, contamination
  0.05), 4 features, 0–100 normalised scores.
- Implemented `src/risk.py` — severity weights + 0.3×ML, capped at 100.
- Implemented `src/cases.py` — case creation, enforced transitions,
  alert grouping; `src/reports.py` — console/JSON/Markdown.
- Implemented `src/splunk_hec.py` — stdlib HEC client, SIMULATED
  default, REAL only after a successful in-session test.
- Implemented `src/api.py` — read-only FastAPI endpoints.
- Built `app.py` (Streamlit, 7 pages) and `cli.py` (analyse + reports).
- Wrote Splunk artefacts: `spl/indexes.conf`, `spl/sourcetypes.conf`,
  12 SPL queries, dashboard XML, 3 saved-search alerts, INGESTION.md.
- Wrote scripts: `generate_sample_data.py`, `seed_data.py`,
  `make_diagrams.py`.
- Wrote 56 pytest tests across 4 files; all passing (see TEST_RESULTS.md).
- Fixed: requirements.txt initially contained a stray `Python` line
  that pip rejected; removed it.
- Docs: README, INSTALLATION, ARCHITECTURE, TECHNICAL, TEST_CASES,
  TEST_RESULTS, LIMITATIONS, FUTURE, OWNERSHIP, INTERVIEW_PREP (30 Q&A),
  RESUME (6 bullets), LINKEDIN.
