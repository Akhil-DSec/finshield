# FinShield — Architecture

![Architecture](architecture.png)

## Components

| Layer | Technology | Responsibility |
|---|---|---|
| Data generation | Python, `random` (seed 42) | Synthetic accounts, transactions, logins; three datasets |
| Detection | Pure Python rules | 6 rules over transactions + logins; never reads the `is_fraud_injected` test marker |
| ML (optional) | scikit-learn IsolationForest | Anomaly scores 0–100; lab model only |
| Risk | `src/risk.py` | 0–100 score: severity weights + 0.3 × ML score, capped at 100 |
| Storage | SQLite | accounts, transactions, logins, alerts, cases, notes, reviews |
| UI | Streamlit | Dashboard, transaction monitor, case queue/detail, account activity, incident history, Splunk page |
| API | FastAPI (read-only) | `/health`, `/dashboard`, `/alerts`, `/cases` |
| CLI | `cli.py` | Analyse a dataset; console / JSON / Markdown reports |
| Splunk | HEC client (stdlib `urllib`) | Sends events to index `fin_sec`; SIMULATED until a live test passes |

## Data flow

```
synthetic generator → transactions + logins
        → detection rules (6) → alerts (risk-scored)
        → case grouping (one case per account)
        → SQLite → Streamlit / FastAPI / CLI
        → Splunk HEC (optional, REAL only after test)
```

## Detection rules

1. **large_amount** — amount > 3× account baseline mean AND > $5,000.
2. **velocity** — more than 5 transactions by one account in 10 minutes.
3. **card_testing** — more than 4 sub-$5 purchases by one account in 5 minutes.
4. **wire_new_beneficiary** — wire ≥ $10,000 to a merchant containing
   "new" or "unknown".
5. **unusual_location** — transaction or login from a country outside the
   account's usual countries.
6. **account_takeover** — password reset, then a foreign login, then a
   transaction > $1,000, all within 60 minutes.

## Risk scoring

Severity weights: Critical 40, High 30, Medium 20, Low 10. The ML anomaly
score contributes at most 30 points (0.3 × score). Total is capped at 100.
Bands: ≥80 Critical, ≥60 High, ≥40 Medium, otherwise Low.

## Splunk

- Index `fin_sec`; sourcetypes `fin:transactions`, `fin:auth`, `fin:fraud`.
- 12 SPL queries in `spl/queries.spl`, 1 dashboard XML, 3 saved-search
  alerts. See `spl/INGESTION.md`. None of this has been executed in a
  live Splunk — that is documented remaining work.
