"""Tests for the Splunk HEC client (mocked HTTP — no live Splunk)."""

from unittest.mock import MagicMock, patch

from src.models import Alert
from src.splunk_hec import SplunkHECClient
from datetime import datetime


def _alert():
    return Alert(alert_id="ALR-1", account_id="ACC-1001", txn_id="TXN-1",
                 rule="card_testing", severity="Critical", risk_score=85,
                 timestamp=datetime(2026, 12, 7, 8, 0),
                 description="card testing")


def test_default_mode_simulated():
    c = SplunkHECClient()
    assert c.get_status()["mode"] == "SIMULATED"
    assert c.get_status()["index"] == "fin_sec"


def test_test_connection_without_token_stays_simulated():
    c = SplunkHECClient(token=None)
    ok, msg = c.test_connection()
    assert ok is False
    assert c.mode == "SIMULATED"
    assert "SIMULATED" in msg


def test_send_event_without_token_is_noop():
    c = SplunkHECClient(token=None)
    ok, msg = c.send_event({"event_type": "test"})
    assert ok is False
    assert "SIMULATED" in msg


def test_test_connection_success_flips_real():
    c = SplunkHECClient(token="dummy-token")
    mock_resp = MagicMock()
    mock_resp.status = 200
    mock_resp.read.return_value = b'{"text":"Success"}'
    mock_resp.__enter__.return_value = mock_resp
    with patch("urllib.request.urlopen", return_value=mock_resp):
        ok, msg = c.test_connection()
    assert ok is True
    assert c.mode == "REAL"


def test_test_connection_refused_stays_simulated():
    import urllib.error
    c = SplunkHECClient(token="dummy-token")
    with patch("urllib.request.urlopen",
               side_effect=urllib.error.URLError("Connection refused")):
        ok, msg = c.test_connection()
    assert ok is False
    assert c.mode == "SIMULATED"
    assert "refused" in msg.lower() or "failed" in msg.lower()


def test_send_alert_payload_uses_fin_fraud_sourcetype():
    c = SplunkHECClient(token="dummy-token")
    mock_resp = MagicMock()
    mock_resp.status = 200
    mock_resp.read.return_value = b"{}"
    mock_resp.__enter__.return_value = mock_resp
    with patch("urllib.request.urlopen", return_value=mock_resp) as m:
        ok, _ = c.send_alert(_alert())
    assert ok is True
    req = m.call_args[0][0]
    assert req.full_url.endswith("/services/collector/event")
    import json
    payload = json.loads(req.data.decode("utf-8"))
    assert payload["sourcetype"] == "fin:fraud"
    assert payload["index"] == "fin_sec"
    assert payload["event"]["rule"] == "card_testing"
