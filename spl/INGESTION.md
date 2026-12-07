# FinShield — Splunk ingestion, field extraction, and investigation guide

> **Status: NOT TESTED IN A LIVE SPLUNK.** No Splunk instance exists in this
> environment. Everything below is configuration and queries to run in a
> Splunk Enterprise trial on your own machine. Do not claim any of it has
> been executed.

## 1. Index and sourcetypes

- Index: `fin_sec` — see `spl/indexes.conf`.
- Sourcetypes — see `spl/sourcetypes.conf`:
  - `fin:transactions` — banking transactions (JSON, one event per line)
  - `fin:auth` — login events (JSON)
  - `fin:fraud` — fraud alerts raised by FinShield (JSON)

## 2. Ingestion options

**Option A — HEC (live, from the app).** Set in PowerShell before running
Streamlit:

```powershell
$env:SPLUNK_HEC_URL = "https://localhost:8088"
$env:SPLUNK_HEC_TOKEN = "paste-your-token-here"
```

Create the `fin_sec` index first, then enable HEC and create a token with
default index `fin_sec`. In the Streamlit app, open **Splunk Integration**
and press **Test Splunk connection**. Status flips to REAL only after a
successful test in that session. Without a token the app runs in SIMULATED
mode and sends nothing.

**Option B — File upload (offline demo).** Run
`python scripts/generate_sample_data.py`, then upload `data/mixed_week.json`
via Splunk Web **Add Data > Upload**, set sourcetype `fin:transactions`
(or `fin:auth` for the login section), index `fin_sec`. The JSON is one
object per dataset, not one event per line — split it into JSON-lines first
or upload the per-event export from the CLI (`python cli.py analyze
--dataset mixed --format json`).

## 3. Field extraction

Events are JSON, so Splunk extracts fields automatically (`account_id`,
`txn_id`, `amount`, `txn_type`, `merchant`, `channel`, `city`, `country`,
`device_id`, `rule`, `severity`, `risk_score`). The sourcetype definitions
in `spl/sourcetypes.conf` set the timestamp format and add a
`FIELDALIAS-account` for `account_id`.

## 4. Queries, dashboard, alerts

- 12 SPL queries: `spl/queries.spl` (Q01–Q12).
- Dashboard: `spl/dashboards/finshield_dashboard.xml` — import via
  Splunk Web **Dashboards > Create Dashboard > Import from XML** (Simple XML).
- Alerts: `spl/alerts/savedsearches.conf` — 3 saved searches.

## 5. Sample incident investigation (synthetic)

1. Open the dashboard; the highest-risk alert is an account-takeover
   Critical (risk 92) on ACC-1003: password reset, foreign login from
   Lagos, NG, then a $4,200 purchase within one hour.
2. Run Q03 to confirm the reset → foreign login sequence, then Q04 for
   the account's foreign-login history.
3. Run Q09 to total the flagged amount for the account.
4. In FinShield, open the case for ACC-1003, add investigation notes,
   and move it Open → Investigating → Escalated → Resolved.
5. Record the outcome in the case notes; do not claim any real customer
   was affected — every record is synthetic.
