"""Splunk HTTP Event Collector (HEC) client — stdlib only.

Mode is SIMULATED until a connection test succeeds in the current process.
No Splunk is installed in this environment; live testing is documented as
remaining work in docs/SPLUNK_SETUP.md (referenced in LIMITATIONS.md).
"""

import json
import ssl
import urllib.error
import urllib.request

DEFAULT_URL = "https://localhost:8088"
INDEX = "fin_sec"


class SplunkHECClient:
    def __init__(self, url=DEFAULT_URL, token=None, verify_ssl=False):
        self.url = (url or DEFAULT_URL).rstrip("/")
        self.token = token
        self.verify_ssl = verify_ssl
        self.mode = "SIMULATED"  # flips to REAL only after a successful test

    def _context(self):
        if self.verify_ssl:
            return None
        ctx = ssl.create_default_context()
        ctx.check_hostname = False
        ctx.verify_mode = ssl.CERT_NONE
        return ctx

    def _post(self, path, payload):
        req = urllib.request.Request(
            self.url + path,
            data=json.dumps(payload).encode("utf-8"),
            headers={"Authorization": f"Splunk {self.token}",
                     "Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=10, context=self._context()) as resp:
            return resp.status, resp.read().decode("utf-8", "replace")

    def test_connection(self):
        """Check HEC health; on success send a test event and set REAL."""
        if not self.token:
            return False, "No SPLUNK_HEC_TOKEN configured; running in SIMULATED mode."
        try:
            status, _ = self._post("/services/collector/health", {})
            if status != 200:
                return False, f"HEC health check returned HTTP {status}."
        except urllib.error.URLError as e:
            return False, f"Connection failed: {e.reason}."
        except Exception as e:  # noqa: BLE001 - surface the error honestly
            return False, f"Connection failed: {e}."
        ok, msg = self.send_event({"event_type": "hec_test", "source": "finshield"},
                                  sourcetype="fin:fraud")
        if ok:
            self.mode = "REAL"
            return True, "Connected to Splunk HEC; test event sent. Mode: REAL."
        return False, f"Health check passed but test event failed: {msg}"

    def send_event(self, event, sourcetype="fin:transactions"):
        """Send one event. Returns (ok, message). Simulated no-op without a token."""
        if not self.token:
            return False, "SIMULATED: no HEC token configured; event not sent."
        payload = {"index": INDEX, "sourcetype": sourcetype, "event": event}
        try:
            status, _ = self._post("/services/collector/event", payload)
            return (status in (200, 201),
                    f"HEC returned HTTP {status}." if status not in (200, 201) else "Event sent.")
        except Exception as e:  # noqa: BLE001
            return False, f"Send failed: {e}."

    def send_alert(self, alert):
        return self.send_event({
            "event_type": "fraud_alert",
            "alert_id": alert.alert_id,
            "account_id": alert.account_id,
            "txn_id": alert.txn_id,
            "rule": alert.rule,
            "severity": alert.severity,
            "risk_score": alert.risk_score,
            "description": alert.description,
        }, sourcetype="fin:fraud")

    def get_status(self):
        return {"mode": self.mode, "url": self.url,
                "token_configured": bool(self.token), "index": INDEX}
