# FinShield — Future improvements

See `docs/LIMITATIONS.md` for the full list. Prioritised next steps:

1. **Live Splunk test** — install a Splunk Enterprise trial, create the
   `fin_sec` index, enable HEC, run the 12 SPL queries, import the
   dashboard, enable the 3 alerts, and capture real screenshots.
2. **Authentication** — add login + roles (analyst, investigator, admin)
   to the Streamlit app; stop hard-coding "analyst".
3. **Adaptive baselines** — rolling 30-day per-account mean/std instead
   of seeded fixed baselines.
4. **More rules** — device fingerprint changes, IP velocity, merchant
   category anomalies, ACH debit returns.
5. **PostgreSQL** — optional backend with migrations.
6. **PDF case export** — one-click case report for handoff.
7. **Streamlit tests** — `streamlit.testing` coverage for the main pages.
