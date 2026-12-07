"""Rule-based fraud detection.

Rules operate on transaction + login records only. The
``is_fraud_injected`` test-data marker is never read here.
"""

from collections import defaultdict
from datetime import timedelta

from .models import Alert

# Rule thresholds
LARGE_AMOUNT_MULTIPLIER = 3.0
LARGE_AMOUNT_FLOOR = 5000.0
VELOCITY_COUNT = 5
VELOCITY_WINDOW_MIN = 10
CARD_TEST_COUNT = 4
CARD_TEST_WINDOW_MIN = 5
CARD_TEST_MAX_AMOUNT = 5.0
WIRE_NEW_BENEFICIARY_AMOUNT = 10000.0
ATO_WINDOW_MIN = 60


def _alert(alert_id, account_id, txn_id, rule, severity, risk_score, ts, desc):
    return Alert(alert_id=alert_id, account_id=account_id, txn_id=txn_id,
                 rule=rule, severity=severity, risk_score=risk_score,
                 timestamp=ts, description=desc)


def rule_large_amount(txns, accounts):
    """Amount > 3x account baseline mean AND > $5,000 floor."""
    by_id = {a.account_id: a for a in accounts}
    out = []
    for t in txns:
        acc = by_id.get(t.account_id)
        if not acc:
            continue
        if t.amount > LARGE_AMOUNT_MULTIPLIER * acc.baseline_mean \
                and t.amount > LARGE_AMOUNT_FLOOR:
            out.append(_alert(
                f"ALR-LA-{t.txn_id}", t.account_id, t.txn_id,
                "large_amount", "High", 72, t.timestamp,
                f"Amount ${t.amount:,.2f} is {t.amount / acc.baseline_mean:.1f}x "
                f"account baseline mean ${acc.baseline_mean:.2f}."))
    return out


def rule_velocity(txns):
    """More than 5 transactions by one account within 10 minutes."""
    by_acc = defaultdict(list)
    for t in txns:
        by_acc[t.account_id].append(t)
    out = []
    for acc_id, lst in by_acc.items():
        lst.sort(key=lambda x: x.timestamp)
        for i, t in enumerate(lst):
            window = [x for x in lst[i:] if x.timestamp - t.timestamp <= timedelta(minutes=VELOCITY_WINDOW_MIN)]
            if len(window) > VELOCITY_COUNT:
                out.append(_alert(
                    f"ALR-VEL-{t.txn_id}", acc_id, t.txn_id,
                    "velocity", "High", 68, t.timestamp,
                    f"{len(window)} transactions within "
                    f"{VELOCITY_WINDOW_MIN} minutes (threshold {VELOCITY_COUNT})."))
                break  # one alert per burst
    return out


def rule_card_testing(txns):
    """More than 4 sub-$5 authorisations by one account within 5 minutes."""
    by_acc = defaultdict(list)
    for t in txns:
        if t.amount <= CARD_TEST_MAX_AMOUNT and t.txn_type == "purchase":
            by_acc[t.account_id].append(t)
    out = []
    for acc_id, lst in by_acc.items():
        lst.sort(key=lambda x: x.timestamp)
        for i, t in enumerate(lst):
            window = [x for x in lst[i:] if x.timestamp - t.timestamp <= timedelta(minutes=CARD_TEST_WINDOW_MIN)]
            if len(window) > CARD_TEST_COUNT:
                out.append(_alert(
                    f"ALR-CT-{t.txn_id}", acc_id, t.txn_id,
                    "card_testing", "Critical", 85, t.timestamp,
                    f"{len(window)} small authorisations (<= ${CARD_TEST_MAX_AMOUNT:.2f}) "
                    f"within {CARD_TEST_WINDOW_MIN} minutes — card-testing pattern."))
                break
    return out


def rule_wire_new_beneficiary(txns):
    """Wire >= $10,000 to a beneficiary string marked as new/unknown."""
    out = []
    for t in txns:
        if t.txn_type == "wire" and t.amount >= WIRE_NEW_BENEFICIARY_AMOUNT \
                and ("new" in t.merchant.lower() or "unknown" in t.merchant.lower()):
            out.append(_alert(
                f"ALR-WIRE-{t.txn_id}", t.account_id, t.txn_id,
                "wire_new_beneficiary", "Critical", 88, t.timestamp,
                f"Wire of ${t.amount:,.2f} to new/unknown beneficiary "
                f"'{t.merchant}'."))
    return out


def rule_unusual_location(txns, logins, accounts):
    """Transaction or login from a country outside the account's usual countries."""
    by_id = {a.account_id: a for a in accounts}
    out, seen = [], set()
    for t in txns:
        acc = by_id.get(t.account_id)
        if acc and t.country not in acc.usual_countries and t.account_id not in seen:
            seen.add(t.account_id)
            out.append(_alert(
                f"ALR-LOC-{t.txn_id}", t.account_id, t.txn_id,
                "unusual_location", "Medium", 55, t.timestamp,
                f"Transaction from {t.city}, {t.country}; usual country is "
                f"{', '.join(acc.usual_countries)}."))
    for l in logins:
        acc = by_id.get(l.account_id)
        if acc and l.country not in acc.usual_countries \
                and (l.account_id, "login") not in seen:
            seen.add((l.account_id, "login"))
            out.append(_alert(
                f"ALR-LOC-{l.login_id}", l.account_id, "",
                "unusual_location", "Medium", 55, l.timestamp,
                f"Login from {l.city}, {l.country}; usual country is "
                f"{', '.join(acc.usual_countries)}."))
    return out


def rule_account_takeover(txns, logins, accounts):
    """Password reset + login from a new location + high-value txn within 60 min."""
    by_acc = defaultdict(list)
    for l in logins:
        by_acc[l.account_id].append(l)
    out = []
    for acc_id, lst in by_acc.items():
        lst.sort(key=lambda x: x.timestamp)
        for i, l in enumerate(lst):
            if not l.password_reset:
                continue
            window_logins = [x for x in lst[i:]
                             if x.timestamp - l.timestamp <= timedelta(minutes=ATO_WINDOW_MIN)]
            foreign = [x for x in window_logins if x.country != "US"]
            if not foreign:
                continue
            acc_txns = [t for t in txns if t.account_id == acc_id]
            hits = [t for t in acc_txns
                    if foreign[0].timestamp <= t.timestamp
                    and t.timestamp - foreign[0].timestamp <= timedelta(minutes=ATO_WINDOW_MIN)
                    and t.amount > 1000.0]
            if hits:
                out.append(_alert(
                    f"ALR-ATO-{l.login_id}", acc_id, hits[0].txn_id,
                    "account_takeover", "Critical", 92, hits[0].timestamp,
                    f"Password reset, then login from {foreign[0].city}, "
                    f"{foreign[0].country}, then ${hits[0].amount:,.2f} transaction "
                    f"within {ATO_WINDOW_MIN} minutes."))
                break
    return out


RULES = {
    "large_amount": rule_large_amount,
    "velocity": rule_velocity,
    "card_testing": rule_card_testing,
    "wire_new_beneficiary": rule_wire_new_beneficiary,
    "unusual_location": rule_unusual_location,
    "account_takeover": rule_account_takeover,
}


def run_all_rules(txns, logins, accounts):
    """Run every rule; returns a deduplicated list of alerts."""
    alerts = []
    alerts += rule_large_amount(txns, accounts)
    alerts += rule_velocity(txns)
    alerts += rule_card_testing(txns)
    alerts += rule_wire_new_beneficiary(txns)
    alerts += rule_unusual_location(txns, logins, accounts)
    alerts += rule_account_takeover(txns, logins, accounts)
    alerts.sort(key=lambda a: (-a.risk_score, a.timestamp))
    return alerts
