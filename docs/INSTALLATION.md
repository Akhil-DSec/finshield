# FinShield — Installation

## Requirements

- Python 3.12 (tested with 3.12.3)
- pip
- No Splunk required to run the app (Splunk integration is optional and
  defaults to SIMULATED mode)

## Steps

```bash
git clone https://github.com/Akhil-DSec/finshield.git
cd finshield
python -m venv .venv
.venv\Scripts\activate        # Windows PowerShell
# source .venv/bin/activate   # Linux/macOS
pip install -r requirements.txt
python scripts/generate_sample_data.py   # optional: writes data/*.json
python scripts/seed_data.py              # creates finshield.db
streamlit run app.py
```

Open the URL Streamlit prints (usually http://localhost:8501).

## Optional: FastAPI

```bash
uvicorn src.api:app --reload --port 8000
```

Endpoints: `GET /health`, `/dashboard`, `/alerts`, `/cases` (read-only).

## Optional: Splunk HEC

1. Install a Splunk Enterprise trial on your own machine.
2. Create index `fin_sec` and enable HEC (see `spl/INGESTION.md`).
3. Set environment variables in the same terminal before running Streamlit:

```powershell
$env:SPLUNK_HEC_URL = "https://localhost:8088"
$env:SPLUNK_HEC_TOKEN = "paste-your-token-here"
```

4. In the app, open **Splunk Integration** and press **Test Splunk
   connection**. Status flips to REAL only after a successful test.
   Never paste the token into chat or commit it.

## Troubleshooting

- `ModuleNotFoundError`: the virtual environment is not activated, or
  `pip install -r requirements.txt` was not run.
- Streamlit port in use: `streamlit run app.py --server.port 8502`.
- Empty dashboard: delete `finshield.db` and re-run
  `python scripts/seed_data.py`.
- Splunk test fails with "Connection refused": Splunk is not running or
  the HEC port is wrong (default 8088). The app stays in SIMULATED mode
  and does not crash — this is by design.
