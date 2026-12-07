"""Synthetic banking transaction generator (deterministic, seed 42).

All accounts, people, merchants, cards and locations are invented.
Card numbers are fake TEST numbers. No real banking data.
"""

import random
from datetime import datetime, timedelta

from .models import Account, LoginEvent, Transaction

MERCHANTS = [
    "Amazon", "Walmart", "Target", "Starbucks", "Shell", "Uber", "Netflix",
    "Whole Foods", "CVS Pharmacy", "Delta Air Lines", "Home Depot", "Apple",
]
US_CITIES = ["New York", "Chicago", "Los Angeles", "Houston", "Seattle",
             "Boston", "Austin", "Denver"]
FOREIGN_CITIES = [("Lagos", "NG"), ("Moscow", "RU"), ("Bucharest", "RO"),
                  ("Manila", "PH"), ("Istanbul", "TR")]
DEVICES = ["iPhone-14", "Pixel-8", "Windows-PC", "MacBook-Air", "Android-13"]


def make_accounts():
    names = [
        ("ACC-1001", "Maria Santos", "checking"),
        ("ACC-1002", "James Whitfield", "checking"),
        ("ACC-1003", "Priya Nair", "savings"),
        ("ACC-1004", "Robert Chen", "business"),
        ("ACC-1005", "Aisha Bello", "checking"),
        ("ACC-1006", "Daniel Okafor", "savings"),
        ("ACC-1007", "Sofia Reyes", "checking"),
        ("ACC-1008", "Thomas Becker", "business"),
        ("ACC-1009", "Linda Park", "checking"),
        ("ACC-1010", "Omar Haddad", "savings"),
    ]
    accounts = []
    for i, (aid, name, atype) in enumerate(names):
        city = US_CITIES[i % len(US_CITIES)]
        accounts.append(Account(
            account_id=aid,
            customer_name=name,
            account_type=atype,
            balance=round(2500 + i * 1730.5, 2),
            card_number=f"4111-1111-1111-{1000 + i}",
            usual_countries=["US"],
            usual_cities=[city],
            baseline_mean=round(80 + i * 12, 2),
            baseline_std=round(40 + i * 5, 2),
            email=f"{name.lower().replace(' ', '.')}@example.test",
            phone=f"+1-555-010-{1000 + i}",
        ))
    return accounts


def _normal_txn(rng, accounts, start, idx):
    acc = rng.choice(accounts)
    ts = start + timedelta(minutes=rng.randint(0, 7 * 24 * 60))
    amount = round(max(2.0, rng.gauss(acc.baseline_mean, acc.baseline_std)), 2)
    return Transaction(
        txn_id=f"TXN-{idx:06d}",
        account_id=acc.account_id,
        timestamp=ts,
        amount=amount,
        txn_type=rng.choice(["purchase", "purchase", "purchase", "ach", "atm"]),
        merchant=rng.choice(MERCHANTS),
        channel=rng.choice(["online", "in-store", "mobile", "atm"]),
        city=acc.usual_cities[0],
        country="US",
        device_id=rng.choice(DEVICES),
    )


def _normal_login(rng, accounts, start, idx):
    acc = rng.choice(accounts)
    ts = start + timedelta(minutes=rng.randint(0, 7 * 24 * 60))
    return LoginEvent(
        login_id=f"LOG-{idx:06d}",
        account_id=acc.account_id,
        timestamp=ts,
        city=acc.usual_cities[0],
        country="US",
        device_id=rng.choice(DEVICES),
        success=True,
    )


def generate_normal_week(seed=42, n_txns=500, n_logins=200):
    """Benign week: no injected fraud."""
    rng = random.Random(seed)
    accounts = make_accounts()
    start = datetime(2026, 11, 30, 0, 0, 0)
    txns = [_normal_txn(rng, accounts, start, i) for i in range(n_txns)]
    logins = [_normal_login(rng, accounts, start, i) for i in range(n_logins)]
    txns.sort(key=lambda t: t.timestamp)
    logins.sort(key=lambda l: l.timestamp)
    return accounts, txns, logins


def generate_fraud_scenario(seed=42):
    """Small dataset with six injected fraud patterns (labelled in data only)."""
    rng = random.Random(seed)
    accounts = make_accounts()
    start = datetime(2026, 12, 7, 8, 0, 0)
    txns, logins = [], []
    idx = 0

    def add_txn(acc, minutes, amount, txn_type, merchant, channel, city, country,
                device="Windows-PC", fraud=True):
        nonlocal idx
        idx += 1
        txns.append(Transaction(
            txn_id=f"TXN-F{idx:04d}", account_id=acc.account_id,
            timestamp=start + timedelta(minutes=minutes), amount=amount,
            txn_type=txn_type, merchant=merchant, channel=channel,
            city=city, country=country, device_id=device, is_fraud_injected=fraud))

    def add_login(acc, minutes, city, country, device="Windows-PC", reset=False, success=True):
        logins.append(LoginEvent(
            login_id=f"LOG-F{len(logins) + 1:04d}", account_id=acc.account_id,
            timestamp=start + timedelta(minutes=minutes), city=city, country=country,
            device_id=device, success=success, password_reset=reset))

    a1, a2, a3, a4, a5 = accounts[0], accounts[1], accounts[2], accounts[3], accounts[4]

    # 1. Large amount vs baseline (ACC-1001, baseline mean ~80)
    add_txn(a1, 10, 9850.00, "wire", "Unknown Beneficiary", "online",
            "New York", "US")
    # 2. Velocity: 7 purchases in 8 minutes (ACC-1002)
    for m in range(7):
        add_txn(a2, 30 + m, 45.0 + m, "purchase", "Online Electronics", "online",
                "Chicago", "US")
    # 3. Account takeover: password reset + foreign login + large purchase (ACC-1003)
    add_login(a3, 60, "Seattle", "US", reset=True)
    add_login(a3, 75, "Lagos", "NG", device="Unknown-Device")
    add_txn(a3, 90, 4200.00, "purchase", "Luxury Goods Online", "online",
            "Lagos", "NG", device="Unknown-Device")
    # 4. Unusual login location (ACC-1004)
    add_login(a4, 120, "Moscow", "RU", device="Unknown-Device")
    add_txn(a4, 130, 850.00, "atm", "ATM Withdrawal", "atm", "Moscow", "RU",
            device="Unknown-Device")
    # 5. Card testing: 6 small authorisations in 4 minutes (ACC-1005)
    for m in range(6):
        add_txn(a5, 150 + m, 1.99, "purchase", "Test Merchant", "online",
                "Houston", "US")
    # 6. Large wire to new beneficiary (ACC-1001 again)
    add_txn(a1, 200, 25000.00, "wire", "New Overseas Beneficiary", "online",
            "New York", "US")
    # Benign filler
    for i in range(40):
        txns.append(_normal_txn(rng, accounts, start, 1000 + i))
    txns.sort(key=lambda t: t.timestamp)
    logins.sort(key=lambda l: l.timestamp)
    return accounts, txns, logins


def generate_mixed_week(seed=42):
    """Normal week + the fraud scenario injected on day 4."""
    accounts, txns, logins = generate_normal_week(seed=seed, n_txns=450, n_logins=180)
    _, f_txns, f_logins = generate_fraud_scenario(seed=seed + 1)
    # Shift fraud scenario into day 4 of the normal week
    shift = timedelta(days=3)
    for t in f_txns:
        t.timestamp = t.timestamp + shift
    for l in f_logins:
        l.timestamp = l.timestamp + shift
    all_txns = sorted(txns + f_txns, key=lambda t: t.timestamp)
    all_logins = sorted(logins + f_logins, key=lambda l: l.timestamp)
    # Re-number ids to stay unique
    for i, t in enumerate(all_txns):
        t.txn_id = f"TXN-M{i:06d}"
    for i, l in enumerate(all_logins):
        l.login_id = f"LOG-M{i:06d}"
    return accounts, all_txns, all_logins
