"""Tests for FinShield rule-based detection."""

from datetime import datetime, timedelta

from src.detection import (rule_account_takeover, rule_card_testing,
                            rule_large_amount, rule_unusual_location,
                            rule_velocity, rule_wire_new_beneficiary,
                            run_all_rules)
from src.models import Account, LoginEvent, Transaction
from src.transactions import (generate_fraud_scenario, generate_mixed_week,
                              generate_normal_week)

T0 = datetime(2026, 12, 7, 8, 0, 0)


def _acc(aid="ACC-1001", mean=100.0, countries=None):
    return Account(account_id=aid, customer_name="Test User",
                   account_type="checking", balance=5000.0,
                   card_number="4111-1111-1111-1000",
                   usual_countries=countries or ["US"],
                   usual_cities=["New York"], baseline_mean=mean,
                   baseline_std=50.0)


def _txn(tid, acc, minutes, amount, ttype="purchase", merchant="Shop",
         city="New York", country="US"):
    return Transaction(txn_id=tid, account_id=acc, timestamp=T0 + timedelta(minutes=minutes),
                       amount=amount, txn_type=ttype, merchant=merchant,
                       channel="online", city=city, country=country,
                       device_id="iPhone-14")


def _login(lid, acc, minutes, city="New York", country="US", reset=False):
    return LoginEvent(login_id=lid, account_id=acc,
                      timestamp=T0 + timedelta(minutes=minutes),
                      city=city, country=country, device_id="iPhone-14",
                      success=True, password_reset=reset)


def test_large_amount_triggers():
    alerts = rule_large_amount([_txn("T1", "ACC-1001", 0, 9000.0)], [_acc()])
    assert len(alerts) == 1 and alerts[0].rule == "large_amount"


def test_large_amount_below_floor_no_alert():
    # 4x baseline but below the $5,000 floor
    alerts = rule_large_amount([_txn("T1", "ACC-1001", 0, 400.0)], [_acc(mean=100.0)])
    assert alerts == []


def test_large_amount_below_multiplier_no_alert():
    alerts = rule_large_amount([_txn("T1", "ACC-1001", 0, 6000.0)], [_acc(mean=5000.0)])
    assert alerts == []


def test_large_amount_boundary_exactly_3x_no_alert():
    # exactly 3x mean is not > 3x, so no alert (also below floor)
    alerts = rule_large_amount([_txn("T1", "ACC-1001", 0, 300.0)], [_acc(mean=100.0)])
    assert alerts == []


def test_velocity_triggers():
    txns = [_txn(f"T{i}", "ACC-1001", i, 20.0) for i in range(7)]
    assert len(rule_velocity(txns)) == 1


def test_velocity_below_threshold_no_alert():
    txns = [_txn(f"T{i}", "ACC-1001", i, 20.0) for i in range(5)]
    assert rule_velocity(txns) == []


def test_velocity_spread_out_no_alert():
    txns = [_txn(f"T{i}", "ACC-1001", i * 30, 20.0) for i in range(7)]
    assert rule_velocity(txns) == []


def test_card_testing_triggers():
    txns = [_txn(f"T{i}", "ACC-1001", i, 1.99) for i in range(6)]
    alerts = rule_card_testing(txns)
    assert len(alerts) == 1 and alerts[0].severity == "Critical"


def test_card_testing_large_amounts_no_alert():
    txns = [_txn(f"T{i}", "ACC-1001", i, 50.0) for i in range(6)]
    assert rule_card_testing(txns) == []


def test_card_testing_below_count_no_alert():
    txns = [_txn(f"T{i}", "ACC-1001", i, 1.99) for i in range(4)]
    assert rule_card_testing(txns) == []


def test_wire_new_beneficiary_triggers():
    t = _txn("T1", "ACC-1001", 0, 25000.0, ttype="wire",
             merchant="New Overseas Beneficiary")
    alerts = rule_wire_new_beneficiary([t])
    assert len(alerts) == 1 and alerts[0].severity == "Critical"


def test_wire_known_beneficiary_no_alert():
    t = _txn("T1", "ACC-1001", 0, 25000.0, ttype="wire", merchant="Acme Payroll")
    assert rule_wire_new_beneficiary([t]) == []


def test_wire_below_amount_no_alert():
    t = _txn("T1", "ACC-1001", 0, 5000.0, ttype="wire",
             merchant="New Overseas Beneficiary")
    assert rule_wire_new_beneficiary([t]) == []


def test_unusual_location_transaction_triggers():
    t = _txn("T1", "ACC-1001", 0, 100.0, city="Lagos", country="NG")
    alerts = rule_unusual_location([t], [], [_acc()])
    assert len(alerts) == 1 and alerts[0].rule == "unusual_location"


def test_unusual_location_usual_country_no_alert():
    t = _txn("T1", "ACC-1001", 0, 100.0, city="Chicago", country="US")
    assert rule_unusual_location([t], [], [_acc()]) == []


def test_unusual_location_login_triggers():
    l = _login("L1", "ACC-1001", 0, city="Moscow", country="RU")
    alerts = rule_unusual_location([], [l], [_acc()])
    assert len(alerts) == 1


def test_account_takeover_triggers():
    acc = "ACC-1001"
    logins = [_login("L1", acc, 0, reset=True),
              _login("L2", acc, 15, city="Lagos", country="NG")]
    txns = [_txn("T1", acc, 30, 4200.0)]
    alerts = rule_account_takeover(txns, logins, [_acc()])
    assert len(alerts) == 1 and alerts[0].severity == "Critical"


def test_account_takeover_no_foreign_login_no_alert():
    logins = [_login("L1", "ACC-1001", 0, reset=True)]
    txns = [_txn("T1", "ACC-1001", 30, 4200.0)]
    assert rule_account_takeover(txns, logins, [_acc()]) == []


def test_account_takeover_no_reset_no_alert():
    logins = [_login("L2", "ACC-1001", 15, city="Lagos", country="NG")]
    txns = [_txn("T1", "ACC-1001", 30, 4200.0)]
    assert rule_account_takeover(txns, logins, [_acc()]) == []


def test_account_takeover_small_txn_no_alert():
    logins = [_login("L1", "ACC-1001", 0, reset=True),
              _login("L2", "ACC-1001", 15, city="Lagos", country="NG")]
    txns = [_txn("T1", "ACC-1001", 30, 50.0)]
    assert rule_account_takeover(txns, logins, [_acc()]) == []


def test_normal_week_zero_alerts():
    from src.transactions import make_accounts
    _, txns, logins = generate_normal_week()
    alerts = run_all_rules(txns, logins, make_accounts())
    assert alerts == []


def test_fraud_scenario_alerts_all_rules():
    from src.transactions import make_accounts
    _, txns, logins = generate_fraud_scenario()
    alerts = run_all_rules(txns, logins, make_accounts())
    rules = {a.rule for a in alerts}
    assert rules == {"large_amount", "velocity", "card_testing",
                     "wire_new_beneficiary", "unusual_location",
                     "account_takeover"}
    assert len(alerts) >= 6


def test_mixed_week_has_alerts():
    from src.transactions import make_accounts
    _, txns, logins = generate_mixed_week()
    alerts = run_all_rules(txns, logins, make_accounts())
    assert len(alerts) >= 6
    assert any(a.severity == "Critical" for a in alerts)
